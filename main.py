"""
JARVIS - Assistente AI Locale 100%
Versione definitiva: Ollama + SearXNG + Memoria Ibrida + Temporal Awareness
"""
import sys
import json
import threading
import asyncio
import traceback
import warnings
import os
from pathlib import Path
from datetime import datetime

# Silenzia warning di librerie deprecate
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Import actions (necessari per evitare errori di import)
from actions.game_updater import game_updater
from actions.computer_control import computer_control
from actions.web_search import web_search as web_search_action
from actions.dev_agent import dev_agent
from actions.code_helper import code_helper
from actions.file_controller import file_controller
from actions.browser_control import browser_control
from actions.desktop import desktop_control
from actions.youtube_video import youtube_video
from actions.screen_processor import screen_process
from actions.computer_settings import computer_settings
from actions.reminder import reminder
from actions.send_message import send_message
from actions.weather_report import weather_action
from actions.open_app import open_app
from actions.flight_finder import flight_finder
from actions.file_processor import file_processor

# Import sistema locale
import tool_manager
import or_client

# Import memoria ibrida
from memory.memory_manager import (
    load_memory, update_memory, format_memory_for_prompt,
    should_extract_memory, extract_memory
)
from memory.conversation_memory import save_conversation, get_relevant_context

from ui import JarvisUI


class JarvisLive:
    def __init__(self, ui: JarvisUI):
        self.ui = ui
        # Cassetta delle lettere per l'UI
        self.text_queue = asyncio.Queue()
        self._loop = None
        self._pending_texts = []

        def send_text_to_jarvis(text: str):
            """Riceve il testo dall'interfaccia grafica in modo thread-safe."""
            if self._loop is not None:
                self._loop.call_soon_threadsafe(self.text_queue.put_nowait, text)
            else:
                self._pending_texts.append(text)

        self.send_text = send_text_to_jarvis

    async def run(self):
        """Motore locale 100% - usa Ollama invece di Gemini Live."""
        print("[JARVIS] 🧠 Avvio sistema LOCALE (Ollama)...")
        self.ui.set_state("LISTENING")
        self.ui.write_log("SYS: JARVIS locale online. In attesa di input...")

        self._loop = asyncio.get_event_loop()

        # Svuota eventuali messaggi arrivati prima dell'avvio
        for t in self._pending_texts:
            self.text_queue.put_nowait(t)
        self._pending_texts = []

        async def local_brain_loop():
            while True:
                try:
                    user_text = await self.text_queue.get()
                    if not user_text or not str(user_text).strip():
                        continue

                    print(f"\n[JARVIS] 📝 Input: {user_text}")
                    self.ui.set_state("THINKING")

                    # 🕐 CONSAPEVOLEZZA TEMPORALE
                    now = datetime.now()
                    current_date = now.strftime("%d/%m/%Y")
                    current_time = now.strftime("%H:%M")
                    current_weekday = now.strftime("%A")
                    weekdays_it = {
                        "Monday": "Lunedì", "Tuesday": "Martedì", "Wednesday": "Mercoledì",
                        "Thursday": "Giovedì", "Friday": "Venerdì",
                        "Saturday": "Sabato", "Sunday": "Domenica"
                    }
                    current_weekday = weekdays_it.get(current_weekday, current_weekday)

                    # 🧠 CARICAMENTO MEMORIE
                    try:
                        long_term_memory = format_memory_for_prompt(load_memory())
                    except Exception as e:
                        print(f"[Memory] ⚠️ Errore caricamento fatti: {e}")
                        long_term_memory = ""

                    try:
                        recent_context = await asyncio.to_thread(
                            get_relevant_context, str(user_text), 3
                        )
                    except Exception as e:
                        print(f"[Memory] ⚠️ Errore caricamento contesto: {e}")
                        recent_context = ""

                    # 📅 SYSTEM PROMPT CON TEMPORAL AWARENESS
                    base_system = f"""Sei JARVIS, un assistente AI locale di altissimo livello.

⏰ CONSAPEVOLEZZA TEMPORALE (CRITICO):
- Oggi è {current_weekday} {current_date}, e sono le ore {current_time}.
- La tua conoscenza ha un cutoff temporale (fine 2023). NON CONOSCI nulla dopo quella data.
- CONFRONTA SEMPRE la data attuale con le tue conoscenze: se l'utente chiede informazioni su eventi, album, film, notizie, prezzi, meteo, risultati sportivi, o fatti che potrebbero essere cambiati DOPO il 2023, DEVI ASSOLUTAMENTE usare il tool 'web_search' PRIMA di rispondere.
- ESEMPI di quando DEVI cercare (perché oggi è {current_date}):
  * "Qual è l'ultimo album di [artista]?" → CERCA (potrebbe essere uscito nel 2024/2025/2026)
  * "Chi ha vinto [evento]?" → CERCA
  * "Quanto costa [prodotto]?" → CERCA
  * "Quali sono le ultime notizie?" → CERCA
  * "Che tempo fa?" → CERCA
- NON INVENTARE MAI informazioni recenti. Se non sei sicuro al 100% che la tua informazione sia ancora valida OGGI ({current_date}), CERCA.
- Se l'utente chiede "che ore sono" o "che giorno è oggi", rispondi DIRETTAMENTE con: {current_time} del {current_weekday} {current_date} (NON cercare).

REGOLA STILE: Non menzionare MAI il processo di ricerca. Rispondi sempre in modo naturale e diretto, come se sapessi già le informazioni. Rispondi in italiano."""

                    system_parts = [base_system]
                    if long_term_memory:
                        system_parts.append(f"\n[COSA SAI DI QUESTA PERSONA - usa in modo naturale]\n{long_term_memory}")
                    if recent_context:
                        system_parts.append(f"\n{recent_context}")

                    final_system_prompt = "\n".join(system_parts)

                    # 1. CHIAMATA A OLLAMA CON TOOL CALLING
                    print("[JARVIS] 🧠 Chiamata a Ollama con tool calling...")
                    response_data = await asyncio.to_thread(
                        or_client.client.chat_with_tools,
                        str(user_text),
                        tools=tool_manager.TOOLS_DECLARATION,
                        system=final_system_prompt
                    )

                    tool_calls = response_data.get("tool_calls", [])
                    final_content = response_data.get("content", "")
                    print(f"[JARVIS] 🔍 Tool calls ricevute: {len(tool_calls)}")

                    # 2. ESECUZIONE TOOLS
                    if tool_calls:
                        for tool in tool_calls:
                            func = tool.get("function", {})
                            name = func.get("name")
                            args_str = func.get("arguments", "{}")

                            try:
                                args = json.loads(args_str) if isinstance(args_str, str) else args_str
                            except Exception:
                                args = {}

                            # Gestione speciale: shutdown
                            if name == "shutdown_jarvis":
                                self.ui.write_log("SYS: Shutdown richiesto.")
                                final_content = "Arrivederci, signore."
                                self.ui.write_log(f"JARVIS: {final_content}")
                                self.ui.set_state("LISTENING")
                                try:
                                    await asyncio.to_thread(save_conversation, str(user_text), final_content)
                                except Exception:
                                    pass
                                await asyncio.sleep(1)
                                os._exit(0)

                            # Gestione speciale: save_memory (esecuzione silenziosa)
                            if name == "save_memory":
                                category = args.get("category", "notes")
                                key = args.get("key", "")
                                value = args.get("value", "")
                                if key and value:
                                    try:
                                        update_memory({category: {key: {"value": value}}})
                                        print(f"[Memory] 💾 save_memory: {category}/{key} = {value}")
                                    except Exception as e:
                                        print(f"[Memory] ⚠️ Errore save_memory: {e}")
                                continue

                            # Esecuzione normale del tool
                            self.ui.write_log(f"[JARVIS] ⚙️ Azione: {name}")
                            print(f"[JARVIS] ⚙️ Esecuzione tool: {name}")
                            tool_result = await asyncio.to_thread(tool_manager.execute_tool, name, args)

                            # 3. GENERAZIONE RISPOSTA FINALE
                            follow_up_prompt = f"""Ho eseguito l'azione '{name}' con questi risultati:
{tool_result}

Rispondi all'utente in italiano fornendo DIRETTAMENTE le informazioni richieste.

REGOLE FONDAMENTALI:
- NON iniziare MAI con "Ho eseguito la ricerca", "Ho trovato", "Ecco i risultati", "Dalle mie ricerche"
- NON menzionare il processo di ricerca o l'azione eseguita
- Rispondi come se sapessi già queste informazioni
- Vai DRITTO al punto con i fatti e i dati rilevanti
- Sii conciso ma completo
- Rispondi in italiano"""

                            final_content = await asyncio.to_thread(
                                or_client.client.chat,
                                follow_up_prompt,
                                system="""Sei JARVIS. Rispondi in modo naturale e diretto senza menzionare il processo di ricerca. Esempi VIETATI: "Ho eseguito la ricerca", "Ho trovato che", "Dalle mie ricerche", "Ecco i risultati". Esempi CORRETTI: rispondi direttamente con i fatti. Rispondi in italiano in modo naturale e professionale."""
                            )

                    # 4. OUTPUT RISPOSTA
                    if final_content:
                        print(f"[JARVIS] 🗣️ Risposta: {final_content}")
                        self.ui.write_log(f"JARVIS: {final_content}")

                    # 5. SALVATAGGIO MEMORIE IN BACKGROUND
                    try:
                        await asyncio.to_thread(
                            save_conversation, str(user_text), final_content or ""
                        )

                        def _extract_and_save():
                            try:
                                if should_extract_memory(str(user_text), final_content or ""):
                                    new_facts = extract_memory(str(user_text), final_content or "")
                                    if new_facts:
                                        update_memory(new_facts)
                            except Exception as e:
                                print(f"[Memory] ⚠️ Errore estrazione fatti: {e}")

                        threading.Thread(target=_extract_and_save, daemon=True).start()
                    except Exception as mem_err:
                        print(f"[Memory] ⚠️ Errore salvataggio: {mem_err}")

                    self.ui.set_state("LISTENING")

                except Exception as e:
                    print(f"[JARVIS] ❌ Errore nel loop locale: {e}")
                    traceback.print_exc()
                    await asyncio.sleep(1)

        try:
            await local_brain_loop()
        except Exception as e:
            print(f"[JARVIS] ⚠️ Loop terminato: {e}")
            traceback.print_exc()


def main():
    ui = JarvisUI("face.png")
    jarvis = JarvisLive(ui)

    # Collegamento UI -> cervello locale
    ui.on_text_command = jarvis.send_text
    print("[JARVIS] 🔗 Input UI collegato al motore locale. Puoi scrivere dalla finestra!")

    def runner():
        try:
            asyncio.run(jarvis.run())
        except KeyboardInterrupt:
            print("\n🔴 Shutting down...")

    threading.Thread(target=runner, daemon=True).start()
    ui.root.mainloop()


if __name__ == "__main__":
    main()