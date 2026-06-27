"""
Web Search - Multi-fonte tramite SearXNG (100% Locale)
Interroga SearXNG su http://localhost:8080 e restituisce un report aggregato.
"""
import requests

SEARXNG_URL = "http://localhost:8080"
REQUEST_TIMEOUT = 15


def _query_searxng(query: str, categories: str = "general", max_results: int = 8) -> list:
    """Interroga SearXNG e restituisce i risultati strutturati."""
    params = {
        "q": query,
        "format": "json",
        "categories": categories,
        "language": "it-IT",
        "pageno": 1
    }
    try:
        resp = requests.get(f"{SEARXNG_URL}/search", params=params, timeout=REQUEST_TIMEOUT)
        if resp.status_code == 200:
            data = resp.json()
            return data.get("results", [])[:max_results]
        print(f"[WebSearch] ⚠️ SearXNG HTTP {resp.status_code}")
        return []
    except requests.exceptions.ConnectionError:
        print("[WebSearch] ❌ SearXNG non raggiungibile su http://localhost:8080")
        print("[WebSearch] 💡 Verifica Docker con: docker ps")
        return []
    except Exception as e:
        print(f"[WebSearch] ❌ Errore SearXNG: {e}")
        return []


def web_search(parameters: dict = None, response=None, player=None, session_memory=None) -> str:
    """Esegue ricerca multi-fonte tramite SearXNG (Google+Bing+News+Wikipedia)."""
    params = parameters or {}
    main_query = params.get("query", "").strip()

    if not main_query:
        return "Per favore, dimmi cosa cercare, signore."

    if player:
        try:
            player.write_log(f"[Search] {main_query}")
        except Exception:
            pass

    print(f"[WebSearch] 🕵️ Ricerca SearXNG per: {main_query!r}")

    # 3 ricerche parallele su categorie diverse
    general_results = _query_searxng(main_query, categories="general", max_results=6)
    news_results = _query_searxng(main_query, categories="news", max_results=4)
    wiki_results = _query_searxng(main_query, categories="science,it", max_results=2)

    seen_urls = set()
    all_results = []

    def _add_results(results, source_type):
        for r in results:
            url = r.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                r["source_type"] = source_type
                all_results.append(r)

    _add_results(general_results, "Web")
    _add_results(news_results, "News")
    _add_results(wiki_results, "Enciclopedia")

    if not all_results:
        return f"Non ho trovato fonti verificabili per: {main_query}"

    lines = [
        f"📋 REPORT DI RICERCA MULTI-FONTE per: {main_query}",
        f"SearXNG ha aggregato {len(all_results)} fonti. Incrocia i dati per verificare la veridicità.\n"
    ]

    for source_type in ["News", "Enciclopedia", "Web"]:
        typed = [r for r in all_results if r.get("source_type") == source_type]
        if typed:
            lines.append(f"\n═══ {source_type.upper()} ═══")
            for i, r in enumerate(typed, 1):
                lines.append(f"[{source_type} {i}] {r.get('title', 'Senza titolo')}")
                lines.append(f"Contenuto: {r.get('content', '')}")
                lines.append(f"URL: {r.get('url', '')}")
                lines.append("-" * 30)

    result_text = "\n".join(lines).strip()
    print(f"[WebSearch] ✅ Report generato con {len(all_results)} fonti")
    return result_text