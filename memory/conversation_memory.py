# memory/conversation_memory.py
# Memoria a Breve Termine basata su ChromaDB
# Gestisce le ultime conversazioni per fornire contesto semantico a JARVIS

import chromadb
from chromadb.config import Settings
from datetime import datetime, timedelta
import hashlib
from pathlib import Path
from typing import List, Dict, Optional
import threading

# Configurazione persistente
MEMORY_DIR = Path(__file__).parent / "chroma_data"
MEMORY_DIR.mkdir(exist_ok=True)

# Configurazioni
MAX_CONVERSATIONS = 50           # Numero massimo di conversazioni salvate
MAX_RELEVANT_CONTEXT = 4         # Quante conversazioni pertinenti recuperare
MIN_TEXT_LENGTH = 3              # Lunghezza minima per salvare una conversazione

# Lock per operazioni thread-safe (l'UI e il cervello girano su thread diversi)
_lock = threading.Lock()

# Inizializzazione del client ChromaDB (una sola volta all'avvio)
try:
    _client = chromadb.PersistentClient(
        path=str(MEMORY_DIR),
        settings=Settings(
            anonymized_telemetry=False,
            allow_reset=True
        )
    )
    
    # Collezione dedicata alle conversazioni
    _collection = _client.get_or_create_collection(
        name="conversations",
        metadata={
            "description": "Recent conversations for contextual memory",
            "hnsw:space": "cosine"  # Similarità semantica
        }
    )
    print(f"[ConvMemory] 🟢 ChromaDB inizializzato in {MEMORY_DIR}")
    print(f"[ConvMemory] 📊 Conversazioni salvate: {_collection.count()}")
    
except Exception as e:
    print(f"[ConvMemory] ❌ Errore inizializzazione ChromaDB: {e}")
    _client = None
    _collection = None


def _generate_id(user_text: str, timestamp: str) -> str:
    """Genera un ID univoco per la conversazione"""
    content = f"{user_text}_{timestamp}"
    return hashlib.md5(content.encode()).hexdigest()


def save_conversation(user_text: str, jarvis_text: str) -> bool:
    """
    Salva una conversazione nella memoria a breve termine.
    
    Args:
        user_text: Il testo dell'utente
        jarvis_text: La risposta di JARVIS
    
    Returns:
        True se salvata con successo, False altrimenti
    """
    if _collection is None:
        print("[ConvMemory] ⚠️ Collezione non disponibile")
        return False
    
    # Validazione input
    user_text = (user_text or "").strip()
    jarvis_text = (jarvis_text or "").strip()
    
    if len(user_text) < MIN_TEXT_LENGTH:
        return False
    
    # Ignora comandi di sistema o messaggi troppo brevi
    ignore_patterns = ["ciao", "grazie", "ok", "sì", "no", "bene"]
    if user_text.lower() in ignore_patterns and len(jarvis_text) < 20:
        return False
    
    timestamp = datetime.now().isoformat()
    doc_id = _generate_id(user_text, timestamp)
    
    # Documento formattato per la ricerca semantica
    document = f"Utente: {user_text}\nJARVIS: {jarvis_text}"
    
    metadata = {
        "timestamp": timestamp,
        "user_text": user_text[:500],    # Troncato per metadata
        "jarvis_text": jarvis_text[:500],
        "type": "conversation"
    }
    
    try:
        with _lock:
            # Aggiungi la nuova conversazione
            _collection.add(
                documents=[document],
                metadatas=[metadata],
                ids=[doc_id]
            )
            
            # Pulizia: mantieni solo le ultime MAX_CONVERSATIONS
            _cleanup_old_conversations()
            
        print(f"[ConvMemory] 💾 Salvata: '{user_text[:50]}...'")
        return True
        
    except Exception as e:
        print(f"[ConvMemory] ❌ Errore salvataggio: {e}")
        return False


def _cleanup_old_conversations():
    """Rimuove le conversazioni più vecchie quando si supera il limite"""
    try:
        all_docs = _collection.get()
        total = len(all_docs["ids"])
        
        if total <= MAX_CONVERSATIONS:
            return
        
        # Ordina per timestamp (più vecchi prima)
        entries = list(zip(
            all_docs["ids"],
            all_docs["metadatas"]
        ))
        entries.sort(key=lambda x: x[1].get("timestamp", ""))
        
        # Rimuovi i più vecchi
        to_remove = total - MAX_CONVERSATIONS
        old_ids = [e[0] for e in entries[:to_remove]]
        
        if old_ids:
            _collection.delete(ids=old_ids)
            print(f"[ConvMemory] 🗑️ Rimosse {len(old_ids)} conversazioni vecchie")
            
    except Exception as e:
        print(f"[ConvMemory] ⚠️ Errore cleanup: {e}")


def get_relevant_context(query: str, n_results: int = MAX_RELEVANT_CONTEXT) -> str:
    """
    Recupera le conversazioni più pertinenti alla query corrente.
    
    Args:
        query: La domanda/testo corrente dell'utente
        n_results: Numero di conversazioni da recuperare
    
    Returns:
        Stringa formattata con le conversazioni pertinenti, o vuota se nessuna
    """
    if _collection is None or not query or len(query.strip()) < MIN_TEXT_LENGTH:
        return ""
    
    try:
        with _lock:
            # Verifica che ci siano conversazioni salvate
            if _collection.count() == 0:
                return ""
            
            # Ricerca semantica
            results = _collection.query(
                query_texts=[query],
                n_results=min(n_results, _collection.count()),
                include=["documents", "metadatas", "distances"]
            )
        
        if not results["documents"] or not results["documents"][0]:
            return ""
        
        # Filtra risultati troppo distanti (poco pertinenti)
        # Distanza cosine: 0 = identico, 2 = opposto. Soglia ragionevole: 1.2
        RELEVANCE_THRESHOLD = 1.2
        
        relevant_convs = []
        for i, doc in enumerate(results["documents"][0]):
            distance = results["distances"][0][i] if results.get("distances") else 0
            metadata = results["metadatas"][0][i] if results.get("metadatas") else {}
            
            if distance <= RELEVANCE_THRESHOLD:
                timestamp = metadata.get("timestamp", "")
                time_str = _format_timestamp(timestamp)
                relevant_convs.append(f"[{time_str}] {doc}")
        
        if not relevant_convs:
            return ""
        
        # Formatta il contesto per il prompt
        header = "=== CONVERSAZIONI RECENTI PERTINENTI ==="
        separator = "\n" + "-" * 40 + "\n"
        context = header + "\n" + separator.join(relevant_convs)
        
        print(f"[ConvMemory] 🔍 Trovate {len(relevant_convs)} conversazioni pertinenti")
        return context
        
    except Exception as e:
        print(f"[ConvMemory] ⚠️ Errore recupero contesto: {e}")
        return ""


def get_recent_conversations(limit: int = 5) -> List[Dict]:
    """
    Recupera le conversazioni più recenti (per debug/visualizzazione).
    
    Returns:
        Lista di dizionari con le conversazioni recenti
    """
    if _collection is None:
        return []
    
    try:
        with _lock:
            all_docs = _collection.get()
            
        if not all_docs["ids"]:
            return []
        
        # Ordina per timestamp (più recenti prima)
        entries = list(zip(
            all_docs["ids"],
            all_docs["documents"],
            all_docs["metadatas"]
        ))
        entries.sort(key=lambda x: x[2].get("timestamp", ""), reverse=True)
        
        result = []
        for doc_id, doc, meta in entries[:limit]:
            result.append({
                "id": doc_id,
                "content": doc,
                "timestamp": meta.get("timestamp", ""),
                "user_text": meta.get("user_text", ""),
                "jarvis_text": meta.get("jarvis_text", "")
            })
        
        return result
        
    except Exception as e:
        print(f"[ConvMemory] ⚠️ Errore recupero recenti: {e}")
        return []


def _format_timestamp(iso_timestamp: str) -> str:
    """Formatta un timestamp ISO in modo leggibile"""
    try:
        dt = datetime.fromisoformat(iso_timestamp)
        now = datetime.now()
        diff = now - dt
        
        if diff < timedelta(minutes=1):
            return "poco fa"
        elif diff < timedelta(hours=1):
            mins = int(diff.total_seconds() / 60)
            return f"{mins} min fa"
        elif diff < timedelta(days=1):
            hours = int(diff.total_seconds() / 3600)
            return f"{hours} ore fa"
        elif diff < timedelta(days=7):
            days = diff.days
            return f"{days} giorni fa"
        else:
            return dt.strftime("%d/%m/%Y %H:%M")
    except:
        return "data sconosciuta"


def get_stats() -> Dict:
    """Restituisce statistiche sulla memoria conversazionale"""
    if _collection is None:
        return {"error": "Collection non disponibile"}
    
    try:
        count = _collection.count()
        size_mb = sum(
            f.stat().st_size 
            for f in MEMORY_DIR.rglob("*") 
            if f.is_file()
        ) / (1024 * 1024)
        
        return {
            "total_conversations": count,
            "max_conversations": MAX_CONVERSATIONS,
            "storage_path": str(MEMORY_DIR),
            "storage_size_mb": round(size_mb, 2)
        }
    except Exception as e:
        return {"error": str(e)}


def clear_all():
    """Cancella TUTTE le conversazioni (reset completo)"""
    global _collection  # <-- Spostato qui in cima!
    
    if _collection is None:
        return
    
    try:
        with _lock:
            _client.delete_collection("conversations")
            # Ricrea la collezione vuota
            _collection = _client.get_or_create_collection(
                name="conversations",
                metadata={"description": "Recent conversations for contextual memory"}
            )
        print("[ConvMemory] 🗑️ Tutte le conversazioni cancellate")
    except Exception as e:
        print(f"[ConvMemory] ❌ Errore cancellazione: {e}")


def remove_conversation(doc_id: str) -> bool:
    """Rimuove una conversazione specifica per ID"""
    if _collection is None:
        return False
    
    try:
        with _lock:
            _collection.delete(ids=[doc_id])
        print(f"[ConvMemory] 🗑️ Rimossa conversazione {doc_id[:8]}...")
        return True
    except Exception as e:
        print(f"[ConvMemory] ❌ Errore rimozione: {e}")
        return False


