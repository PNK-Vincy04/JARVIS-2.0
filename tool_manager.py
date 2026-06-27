"""
Tool Manager - Gestisce la definizione e l'esecuzione dei tool per JARVIS
Formato compatibile con Ollama (OpenAI function calling)
"""

import json
import sys
from pathlib import Path

# Aggiungiamo la root al path per importare le actions
sys.path.append(str(Path(__file__).parent))

# 📋 DEFINIZIONE DEI TOOL PER OLLAMA (Formato OpenAI)
TOOLS_DECLARATION = [
    {
        "type": "function",
        "function": {
            "name": "open_app",
            "description": "Apre un'applicazione o un programma sul computer dell'utente (es. Chrome, Blocco Note, Spotify, Calcolatrice, WhatsApp, Discord, VSCode).",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {
                        "type": "string",
                        "description": "Il nome dell'applicazione da aprire."
                    }
                },
                "required": ["app_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "OBBLIGATORIO quando le tue conoscenze potrebbero essere obsolete. Poiché il tuo cutoff è il 2023 e oggi è una data successiva, USA SEMPRE questo tool per: notizie recenti, ultimi album/film/libri, prezzi attuali, meteo, risultati sportivi, eventi accaduti dopo il 2023, o qualsiasi informazione che potrebbe essere cambiata. Confronta la data attuale con le tue conoscenze: se c'è un gap temporale, CERCA prima di rispondere.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "La query di ricerca (es. 'ultimo album Tony Effe 2026', 'notizie AI giugno 2026', 'prezzo iPhone 2026')"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "weather_report",
            "description": "Fornisce il meteo attuale e le previsioni per una città specifica. USA questo tool quando l'utente chiede che tempo fa, previsioni meteo, temperatura di una città.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Nome della città (es. 'Roma', 'Milano', 'New York')"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_message",
            "description": "Invia un messaggio di testo tramite WhatsApp, Telegram o altre piattaforme di messaggistica.",
            "parameters": {
                "type": "object",
                "properties": {
                    "receiver": {
                        "type": "string",
                        "description": "Nome del destinatario"
                    },
                    "message_text": {
                        "type": "string",
                        "description": "Il testo del messaggio da inviare"
                    },
                    "platform": {
                        "type": "string",
                        "description": "Piattaforma: WhatsApp, Telegram, ecc."
                    }
                },
                "required": ["receiver", "message_text", "platform"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "reminder",
            "description": "Imposta un promemoria con data e ora specifica usando il Task Scheduler di Windows.",
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {
                        "type": "string",
                        "description": "Data in formato YYYY-MM-DD"
                    },
                    "time": {
                        "type": "string",
                        "description": "Ora in formato HH:MM (24h)"
                    },
                    "message": {
                        "type": "string",
                        "description": "Testo del promemoria"
                    }
                },
                "required": ["date", "time", "message"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "youtube_video",
            "description": "Controlla YouTube: riproduce video, riassume contenuti, ottiene info su video, mostra trending.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "play | summarize | get_info | trending"
                    },
                    "query": {
                        "type": "string",
                        "description": "Query di ricerca per action=play"
                    },
                    "url": {
                        "type": "string",
                        "description": "URL del video per action=get_info"
                    },
                    "save": {
                        "type": "boolean",
                        "description": "Salva il riassunto su Notepad (solo per summarize)"
                    },
                    "region": {
                        "type": "string",
                        "description": "Codice paese per trending (es. IT, US)"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "screen_process",
            "description": "Cattura e analizza lo schermo o la webcam. USA quando l'utente chiede cosa c'è sullo schermo, cosa vedi, analizza schermo, guarda camera. NON hai capacità visive senza questo tool.",
            "parameters": {
                "type": "object",
                "properties": {
                    "angle": {
                        "type": "string",
                        "description": "'screen' per catturare display, 'camera' per webcam. Default: 'screen'"
                    },
                    "text": {
                        "type": "string",
                        "description": "La domanda o istruzione sull'immagine catturata"
                    }
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "computer_settings",
            "description": "Controlla il computer: volume, luminosità, gestione finestre, scorciatoie tastiera, digitazione testo, chiusura app, fullscreen, dark mode, WiFi, riavvio, spegnimento, scroll, gestione tab, zoom, screenshot, lock screen.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "L'azione da eseguire"
                    },
                    "description": {
                        "type": "string",
                        "description": "Descrizione in linguaggio naturale di cosa fare"
                    },
                    "value": {
                        "type": "string",
                        "description": "Valore opzionale: livello volume, testo da digitare, ecc."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "browser_control",
            "description": "Controlla il browser web: aprire siti, cercare nel web, cliccare elementi, compilare form, scrollare, qualsiasi attività web.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "go_to | search | click | type | scroll | fill_form | smart_click | smart_type | get_text | press | close"
                    },
                    "url": {
                        "type": "string",
                        "description": "URL per action=go_to"
                    },
                    "query": {
                        "type": "string",
                        "description": "Query di ricerca per action=search"
                    },
                    "selector": {
                        "type": "string",
                        "description": "Selettore CSS per click/type"
                    },
                    "text": {
                        "type": "string",
                        "description": "Testo da cliccare o digitare"
                    },
                    "description": {
                        "type": "string",
                        "description": "Descrizione elemento per smart_click/smart_type"
                    },
                    "direction": {
                        "type": "string",
                        "description": "up o down per scroll"
                    },
                    "key": {
                        "type": "string",
                        "description": "Nome tasto per action=press"
                    },
                    "incognito": {
                        "type": "boolean",
                        "description": "Apri in modalità privata/incognito"
                    }
                },
                "required": ["action"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "file_controller",
            "description": "Gestisce file e cartelle: lista, crea, elimina, sposta, copia, rinomina, leggi, scrivi, trova, uso disco, organizza desktop.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "list | create_file | create_folder | delete | move | copy | rename | read | write | find | largest | disk_usage | organize_desktop | info"
                    },
                    "path": {
                        "type": "string",
                        "description": "Percorso file/cartella o shortcut: desktop, downloads, documents, home"
                    },
                    "destination": {
                        "type": "string",
                        "description": "Percorso destinazione per move/copy"
                    },
                    "new_name": {
                        "type": "string",
                        "description": "Nuovo nome per rename"
                    },
                    "content": {
                        "type": "string",
                        "description": "Contenuto per create_file/write"
                    },
                    "name": {
                        "type": "string",
                        "description": "Nome file da cercare"
                    },
                    "extension": {
                        "type": "string",
                        "description": "Estensione file da cercare (es. .pdf)"
                    },
                    "count": {
                        "type": "integer",
                        "description": "Numero risultati per largest"
                    }
                },
                "required": ["action"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "desktop_control",
            "description": "Controlla il desktop: wallpaper, organizza, pulisci, lista, statistiche.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "wallpaper | wallpaper_url | organize | clean | list | stats | task"
                    },
                    "path": {
                        "type": "string",
                        "description": "Percorso immagine per wallpaper"
                    },
                    "url": {
                        "type": "string",
                        "description": "URL immagine per wallpaper_url"
                    },
                    "mode": {
                        "type": "string",
                        "description": "by_type o by_date per organize"
                    },
                    "task": {
                        "type": "string",
                        "description": "Task desktop in linguaggio naturale"
                    }
                },
                "required": ["action"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "code_helper",
            "description": "Scrive, modifica, spiega, esegue o builda file di codice.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "write | edit | explain | run | build | auto (default: auto)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Cosa deve fare il codice o quale modifica apportare"
                    },
                    "language": {
                        "type": "string",
                        "description": "Linguaggio di programmazione (default: python)"
                    },
                    "output_path": {
                        "type": "string",
                        "description": "Dove salvare il file"
                    },
                    "file_path": {
                        "type": "string",
                        "description": "Percorso file esistente per edit/explain/run/build"
                    },
                    "code": {
                        "type": "string",
                        "description": "Codice grezzo per explain"
                    },
                    "args": {
                        "type": "string",
                        "description": "Argomenti CLI per run/build"
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Timeout esecuzione in secondi (default: 30)"
                    }
                },
                "required": ["action"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "dev_agent",
            "description": "Costruisce progetti completi multi-file da zero: pianifica, scrive file, installa dipendenze, apre VSCode, esegue e corregge errori.",
            "parameters": {
                "type": "object",
                "properties": {
                    "description": {
                        "type": "string",
                        "description": "Cosa deve fare il progetto"
                    },
                    "language": {
                        "type": "string",
                        "description": "Linguaggio di programmazione (default: python)"
                    },
                    "project_name": {
                        "type": "string",
                        "description": "Nome opzionale cartella progetto"
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Timeout esecuzione in secondi (default: 30)"
                    }
                },
                "required": ["description"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "computer_control",
            "description": "Controllo diretto computer: digita, clicca, hotkey, scroll, muovi mouse, screenshot, trova elementi sullo schermo.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "type | smart_type | click | double_click | right_click | hotkey | press | scroll | move | copy | paste | screenshot | wait | clear_field | focus_window | screen_find | screen_click"
                    },
                    "text": {
                        "type": "string",
                        "description": "Testo da digitare o incollare"
                    },
                    "x": {
                        "type": "integer",
                        "description": "Coordinata X"
                    },
                    "y": {
                        "type": "integer",
                        "description": "Coordinata Y"
                    },
                    "keys": {
                        "type": "string",
                        "description": "Combinazione tasti es. 'ctrl+c'"
                    },
                    "key": {
                        "type": "string",
                        "description": "Tasto singolo es. 'enter'"
                    },
                    "direction": {
                        "type": "string",
                        "description": "up | down | left | right"
                    },
                    "amount": {
                        "type": "integer",
                        "description": "Quantità scroll (default: 3)"
                    },
                    "seconds": {
                        "type": "number",
                        "description": "Secondi di attesa"
                    },
                    "title": {
                        "type": "string",
                        "description": "Titolo finestra per focus_window"
                    },
                    "description": {
                        "type": "string",
                        "description": "Descrizione elemento per screen_find/screen_click"
                    }
                },
                "required": ["action"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "game_updater",
            "description": "L'UNICO tool per qualsiasi richiesta su Steam o Epic Games. Usa per: installare, scaricare, aggiornare giochi, listare giochi installati, controllare stato download, programmare aggiornamenti.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "update | install | list | download_status | schedule | cancel_schedule | schedule_status"
                    },
                    "platform": {
                        "type": "string",
                        "description": "steam | epic | both (default: both)"
                    },
                    "game_name": {
                        "type": "string",
                        "description": "Nome del gioco (supporta match parziale)"
                    },
                    "app_id": {
                        "type": "string",
                        "description": "Steam AppID per install (opzionale)"
                    },
                    "hour": {
                        "type": "integer",
                        "description": "Ora per aggiornamento programmato 0-23 (default: 3)"
                    },
                    "minute": {
                        "type": "integer",
                        "description": "Minuto per aggiornamento programmato 0-59 (default: 0)"
                    },
                    "shutdown_when_done": {
                        "type": "boolean",
                        "description": "Spegni PC quando il download finisce"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "flight_finder",
            "description": "Cerca voli su Google Flights e propone le migliori opzioni.",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {
                        "type": "string",
                        "description": "Città o codice aeroporto di partenza"
                    },
                    "destination": {
                        "type": "string",
                        "description": "Città o codice aeroporto di arrivo"
                    },
                    "date": {
                        "type": "string",
                        "description": "Data di partenza (qualsiasi formato)"
                    },
                    "return_date": {
                        "type": "string",
                        "description": "Data di ritorno per viaggi A/R"
                    },
                    "passengers": {
                        "type": "integer",
                        "description": "Numero passeggeri (default: 1)"
                    },
                    "cabin": {
                        "type": "string",
                        "description": "economy | premium | business | first"
                    },
                    "save": {
                        "type": "boolean",
                        "description": "Salva risultati su Notepad"
                    }
                },
                "required": ["origin", "destination", "date"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "file_processor",
            "description": "Processa qualsiasi file caricato dall'utente. Supporta: immagini (descrivi/ocr/ridimensiona/comprimi/converti), PDF (riassumi/estrai_testo/in_word), Word e file di testo (riassumi/correggi/riformatta/traduci), CSV/Excel (analizza/statistiche/filtra/ordina/converti), JSON/XML (valida/formatta/analizza), file di codice (spiega/review/fix/ottimizza/esegui/documenta/testa), audio (trascrivi/taglia/converti/info), video (taglia/estrai_audio/estrai_frame/comprimi/trascrivi/info), archivi (lista/estrai), presentazioni (riassumi/estrai_testo).",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Percorso completo del file caricato"
                    },
                    "action": {
                        "type": "string",
                        "description": "Azione da eseguire sul file (es. summarize, extract_text, describe, convert)"
                    },
                    "instruction": {
                        "type": "string",
                        "description": "Istruzione libera se action non copre (es. 'traduci in turco')"
                    },
                    "format": {
                        "type": "string",
                        "description": "Formato target per conversione (es. mp3, pdf, csv, png)"
                    },
                    "save": {
                        "type": "boolean",
                        "description": "Salva risultato su file (default: true)"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "memory_control",
            "description": "Controlla la memoria di JARVIS. Usa per: dimenticare fatti specifici ('dimentica il mio nome', 'dimentica le mie preferenze'), elencare tutte le memorie salvate ('cosa ricordi di me', 'mostra le tue memorie'), o cancellare intere categorie.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "forget | list | clear_category"
                    },
                    "category": {
                        "type": "string",
                        "description": "Categoria della memoria: identity | preferences | projects | relationships | wishes | notes"
                    },
                    "key": {
                        "type": "string",
                        "description": "Chiave specifica da dimenticare (opzionale, es: 'name', 'favorite_food')"
                    }
                },
                "required": ["action"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "save_memory",
            "description": "Salva un fatto personale importante sulla memoria a lungo termine. Chiamalo silenziosamente ogni volta che l'utente rivela qualcosa degno di essere ricordato: nome, età, città, lavoro, preferenze, hobby, relazioni, progetti o piani futuri. NON chiamare per: meteo, promemoria, ricerche o comandi una-tantum. NON annunciare che stai salvando - chiamalo silenziosamente.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "identity | preferences | projects | relationships | wishes | notes"
                    },
                    "key": {
                        "type": "string",
                        "description": "Chiave breve in snake_case (es. name, favorite_food, sister_name)"
                    },
                    "value": {
                        "type": "string",
                        "description": "Valore conciso (es. Marco, pizza, sorella maggiore)"
                    }
                },
                "required": ["category", "key", "value"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "shutdown_jarvis",
            "description": "Spegne completamente l'assistente. Chiamalo quando l'utente esprime l'intenzione di terminare la conversazione, chiudere l'assistente, salutare o fermare JARVIS.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    }
]


def execute_tool(tool_name: str, arguments: dict) -> str:
    """
    Esegue fisicamente l'azione sul PC smistando la chiamata al modulo appropriato
    nella cartella actions/
    """
    print(f"[ToolManager] 🔧 Esecuzione tool: {tool_name} | Args: {arguments}")
    
    try:
        if tool_name == "open_app":
            from actions.open_app import open_app
            return open_app(parameters=arguments)
            
        elif tool_name == "web_search":
            from actions.web_search import web_search
            return web_search(parameters=arguments)
            
        elif tool_name == "weather_report":
            from actions.weather_report import weather_action
            return weather_action(parameters=arguments)
            
        elif tool_name == "send_message":
            from actions.send_message import send_message
            return send_message(parameters=arguments)
            
        elif tool_name == "reminder":
            from actions.reminder import reminder
            return reminder(parameters=arguments)
            
        elif tool_name == "youtube_video":
            from actions.youtube_video import youtube_video
            return youtube_video(parameters=arguments)
            
        elif tool_name == "screen_process":
            from actions.screen_processor import screen_process
            return screen_process(parameters=arguments)
            
        elif tool_name == "computer_settings":
            from actions.computer_settings import computer_settings
            return computer_settings(parameters=arguments)
            
        elif tool_name == "browser_control":
            from actions.browser_control import browser_control
            return browser_control(parameters=arguments)
            
        elif tool_name == "file_controller":
            from actions.file_controller import file_controller
            return file_controller(parameters=arguments)
            
        elif tool_name == "desktop_control":
            from actions.desktop import desktop_control
            return desktop_control(parameters=arguments)
            
        elif tool_name == "code_helper":
            from actions.code_helper import code_helper
            return code_helper(parameters=arguments)
            
        elif tool_name == "dev_agent":
            from actions.dev_agent import dev_agent
            return dev_agent(parameters=arguments)
            
        elif tool_name == "computer_control":
            from actions.computer_control import computer_control
            return computer_control(parameters=arguments)
            
        elif tool_name == "game_updater":
            from actions.game_updater import game_updater
            return game_updater(parameters=arguments)
            
        elif tool_name == "flight_finder":
            from actions.flight_finder import flight_finder
            return flight_finder(parameters=arguments)
            
        elif tool_name == "file_processor":
            from actions.file_processor import file_processor
            return file_processor(parameters=arguments)
            
        elif tool_name == "memory_control":
            try:
                from actions.memory_control import memory_control
                return memory_control(parameters=arguments)
            except ImportError:
                return "Tool memory_control non disponibile. Assicurati che actions/memory_control.py esista."
            
        elif tool_name == "save_memory":
            # save_memory viene gestito direttamente in main.py
            return "Memoria salvata silenziosamente."
            
        elif tool_name == "shutdown_jarvis":
            # shutdown viene gestito direttamente in main.py
            return "Shutdown in corso..."
            
        else:
            return f"Errore: Tool '{tool_name}' non supportato."
            
    except ImportError as e:
        error_msg = f"Modulo per '{tool_name}' non trovato: {e}"
        print(f"[ToolManager] ❌ {error_msg}")
        return error_msg
    except Exception as e:
        error_msg = f"Errore durante l'esecuzione di {tool_name}: {str(e)}"
        print(f"[ToolManager] ❌ {error_msg}")
        return error_msg