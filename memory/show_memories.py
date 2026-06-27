# memory/show_memories.py
# Script standalone per visualizzare tutte le memorie di JARVIS

import sys
from pathlib import Path

# 🔧 FIX: Aggiungi la root del progetto (C:\JARVIS) al path di Python
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Ora possiamo importare correttamente dai moduli del progetto
from memory.memory_manager import load_memory
from memory.conversation_memory import get_stats, get_recent_conversations


def print_section(title: str):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def main():
    print_section("🧠 MEMORIE DI JARVIS")
    
    # 1. Memoria a Lungo Termine (Fatti Personali)
    print_section("📊 MEMORIA A LUNGO TERMINE (Fatti Personali)")
    memory = load_memory()
    
    categories_names = {
        "identity": "👤 Identità",
        "preferences": "❤️ Preferenze",
        "projects": "🚀 Progetti",
        "relationships": "👥 Relazioni",
        "wishes": "✨ Desideri",
        "notes": "📝 Note"
    }
    
    total_items = 0
    for cat, display_name in categories_names.items():
        items = memory.get(cat, {})
        if items:
            print(f"\n{display_name}:")
            for key, entry in items.items():
                value = entry.get("value") if isinstance(entry, dict) else entry
                updated = entry.get("updated", "") if isinstance(entry, dict) else ""
                if value:
                    print(f"  • {key}: {value}")
                    if updated:
                        print(f"    (aggiornato: {updated})")
                    total_items += 1
    
    if total_items == 0:
        print("\n  ℹ️  Nessuna memoria a lungo termine salvata")
    else:
        print(f"\n  📊 Totale: {total_items} elementi")
    
    # 2. Memoria a Breve Termine (Conversazioni Recenti)
    print_section("💬 MEMORIA A BREVE TERMINE (Conversazioni Recenti)")
    
    stats = {"total_conversations": 0}
    try:
        stats = get_stats()
        print(f"\n  📈 Statistiche:")
        print(f"    • Conversazioni salvate: {stats.get('total_conversations', 0)}")
        print(f"    • Limite massimo: {stats.get('max_conversations', 'N/A')}")
        print(f"    • Spazio usato: {stats.get('storage_size_mb', 0):.2f} MB")
        
        print(f"\n  📝 Ultime 10 conversazioni:")
        recent = get_recent_conversations(limit=10)
        
        if not recent:
            print("    ℹ️  Nessuna conversazione salvata")
        else:
            for i, conv in enumerate(recent, 1):
                timestamp = conv.get("timestamp", "")[:16]
                user_text = conv.get("user_text", "")[:60]
                jarvis_text = conv.get("jarvis_text", "")[:60]
                print(f"\n    [{i}] {timestamp}")
                print(f"        Tu: {user_text}...")
                print(f"        JARVIS: {jarvis_text}...")
    except Exception as e:
        print(f"\n  ⚠️  Errore lettura memoria conversazionale: {e}")
    
    # 3. Riepilogo
    print_section("📋 RIEPILOGO")
    print(f"\n  ✅ Memoria a lungo termine: {total_items} fatti personali")
    print(f"  ✅ Memoria a breve termine: {stats.get('total_conversations', 0)} conversazioni")
    print(f"\n  💡 Comandi vocali/testuali disponibili:")
    print(f"    • 'Cosa ricordi di me?' → Elenca tutte le memorie")
    print(f"    • 'Dimentica il mio nome' → Cancella un fatto specifico")
    print(f"    • 'Dimentica le mie preferenze' → Cancella una categoria")
    
    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    main()