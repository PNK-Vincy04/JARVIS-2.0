"""
JARVIS - Local Ollama Client
Supporto completo per chat, tool calling, JSON mode e vision.
"""
import json
import sys
import base64
import logging
import requests
from pathlib import Path
from typing import Optional, List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("local_client")

OLLAMA_URL = "http://localhost:11434"
REQUEST_TIMEOUT = 120

TEXT_MODELS = ["qwen2.5:7b", "llama3.1:8b", "gemma2:9b"]
VISION_MODELS = ["moondream:1.8b", "llava:7b", "llava-phi3:3.8b"]


class OpenRouterClient:
    def __init__(self) -> None:
        self._check_ollama_status()

    def _check_ollama_status(self):
        try:
            resp = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
            if resp.status_code == 200:
                logger.info("✅ Ollama è in esecuzione.")
            else:
                logger.warning("⚠️ Ollama risposto con stato anomalo.")
        except requests.exceptions.ConnectionError:
            logger.error("❌ Impossibile connettersi a Ollama.")

    def _call_ollama(self, model: str, messages: List[Dict], format_json: bool = False,
                     images: Optional[List[str]] = None, tools: Optional[List[Dict]] = None) -> Optional[Dict]:
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.7, "num_ctx": 8192}
        }
        if format_json:
            payload["format"] = "json"
        if tools:
            payload["tools"] = tools
        if images and messages and messages[-1].get("role") == "user":
            messages[-1]["images"] = images

        try:
            resp = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=REQUEST_TIMEOUT)
            if resp.status_code == 200:
                data = resp.json()
                msg = data.get("message", {})
                return {
                    "content": msg.get("content", "").strip(),
                    "tool_calls": msg.get("tool_calls", [])
                }
            logger.warning(f"Ollama HTTP {resp.status_code} per {model}")
            return None
        except requests.exceptions.Timeout:
            logger.warning(f"Timeout richiesta a {model}")
            return None
        except Exception as e:
            logger.error(f"Errore chiamata Ollama ({model}): {e}")
            return None

    def _call_with_fallback(self, pool: List[str], messages: List[Dict], format_json: bool = False,
                           images: Optional[List[str]] = None, tools: Optional[List[Dict]] = None) -> Dict:
        for model in pool:
            logger.info(f"🧠 Tentativo con: {model}")
            result = self._call_ollama(model, messages, format_json, images, tools)
            if result:
                logger.info(f"✅ Successo con {model}")
                return result
            logger.warning(f"⚠️ {model} non ha risposto, provo il successivo...")
        return {"content": "[LocalClient] Tutti i modelli hanno fallito.", "tool_calls": []}

    def chat(self, prompt: str, system: str = "You are JARVIS.", model: Optional[str] = None,
             max_tokens: int = 4096, temperature: float = 0.7) -> str:
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ]
        pool = [model] if model else TEXT_MODELS
        return self._call_with_fallback(pool, messages).get("content", "")

    def chat_with_tools(self, prompt: str, tools: list, system: str = "Sei JARVIS.") -> dict:
        """Invia un prompt con la lista dei tool disponibili a Ollama."""
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ]
        return self._call_with_fallback(TEXT_MODELS, messages, tools=tools)

    def chat_json(self, prompt: str, system: str = "Return ONLY valid JSON.",
                  model: Optional[str] = None, max_tokens: int = 4096) -> dict:
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ]
        result = self._call_with_fallback(TEXT_MODELS, messages, format_json=True)
        raw = result.get("content", "").strip()
        if raw.startswith("```"):
            parts = raw.split("```")
            raw = parts[1] if len(parts) > 1 else raw
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip().rstrip("`").strip()
        try:
            return json.loads(raw)
        except json.JSONDecodeError as e:
            logger.error(f"JSON parse failed: {e}")
            return {}

    def vision(self, prompt: str, image_b64: str, mime: str = "image/png",
               system: str = "Analyze the image.", model: Optional[str] = None,
               max_tokens: int = 1024) -> str:
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ]
        pool = [model] if model else VISION_MODELS
        return self._call_with_fallback(pool, messages, images=[image_b64]).get("content", "")

    def available_models(self) -> dict:
        return {
            "text_models": TEXT_MODELS,
            "vision_models": VISION_MODELS,
            "total_text": len(TEXT_MODELS),
            "total_vision": len(VISION_MODELS),
        }


client = OpenRouterClient()