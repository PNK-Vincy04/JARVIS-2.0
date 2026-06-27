# memory/clean_memories.py
# Script per cancellare selettivamente le memorie di JARVIS

import sys
from pathlib import Path

# 🔧 FIX: Aggiungi la root del progetto (C:\JARVIS) al path di Python
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Ora possiamo importare correttamente dai moduli del progetto
from memory.memory_manager import load_memory, update_memory, forget
from memory.conversation_memory import clear_all as clear_conversations


def print_menu():
    print("\n" + "=" * 60)
    print("  🧹 PULIZIA MEMORIE DI JARVIS")
    print("=" * 60)
    print("\n  Cosa vuoi cancellare?")
    print("    1. Tutte le conversazioni recenti (memoria breve termine)")
    print("    2. Tutti i fatti personali (memoria lungo termine)")
    print("    3. Una categoria specifica (identity, preferences, ecc.)")
    print("    4. Un fatto specifico (es: 'name', 'favorite_food')")
    print("    5. TUTTO (reset completo)")
    print("    0. Annulla")
    print("\n" + "=" * 60)


def main():
    print_menu()
    choice = input("\n  Scelta (0-5): ").strip()
    
    if choice == "0":
        print("\n  ✅ Operazione annullata\n")
        return
    
    elif choice == "1":
        print("\n  🗑️  Cancellazione conversazioni recenti...")
        clear_conversations()
        print("  ✅ Conversazioni cancellate!\n")
    
    elif choice == "2":
        print("\n  🗑️  Cancellazione tutti i fatti personali...")
        update_memory({
            "identity": {},
            "preferences": {},
            "projects": {},
            "relationships": {},
            "wishes": {},
            "notes": {}
        })
        print("  ✅ Fatti personali cancellati!\n")
    
    elif choice == "3":
        category = input("\n  Categoria (identity/preferences/projects/relationships/wishes/notes): ").strip().lower()
        valid_categories = ["identity", "preferences", "projects", "relationships", "wishes", "notes"]
        
        if category not in valid_categories:
            print(f"\n  ❌ Categoria non valida. Scegli tra: {', '.join(valid_categories)}\n")
            return
        
        print(f"\n  🗑️  Cancellazione categoria '{category}'...")
        memory = load_memory()
        memory[category] = {}
        update_memory({category: {}})
        print(f"  ✅ Categoria '{category}' cancellata!\n")
    
    elif choice == "4":
        category = input("\n  Categoria (identity/preferences/projects/relationships/wishes/notes): ").strip().lower()
        key = input("  Chiave da dimenticare (es: 'name', 'favorite_food'): ").strip()
        
        if not category or not key:
            print("\n  ❌ Categoria o chiave mancanti\n")
            return
        
        print(f"\n  🗑️  Dimenticando '{key}' dalla categoria '{category}'...")
        result = forget(key, category)
        print(f"  {result}\n")
    
    elif choice == "5":
        confirm = input("\n  ⚠️  Sei sicuro di voler cancellare TUTTO? (scrivi 'SI' per confermare): ").strip().upper()
        if confirm == "SI":
            print("\n  🗑️  Reset completo...")
            clear_conversations()
            update_memory({
                "identity": {},
                "preferences": {},
                "projects": {},
                "relationships": {},
                "wishes": {},
                "notes": {}
            })
            print("  ✅ Reset completo effettuato!\n")
        else:
            print("\n  ✅ Operazione annullata\n")
    
    else:
        print("\n  ❌ Scelta non valida\n")


if __name__ == "__main__":
    main()