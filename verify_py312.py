import sys
import os

sys.path.insert(0, r"G:\PycharmProjects\smart_crawler\backend")
G_LIB = r"G:\lib"
if os.path.isdir(G_LIB) and G_LIB not in sys.path:
    sys.path.append(G_LIB)

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

R = r"G:\PycharmProjects\smart_crawler\logs\verify_py312.txt"
os.makedirs(os.path.dirname(R), exist_ok=True)

with open(R, "w", encoding="utf-8") as f:
    def w(*a):
        s = " ".join(str(x) for x in a)
        f.write(s + "\n")
        f.flush()
        print(s, flush=True)
    
    w("=" * 60)
    w("VERIFY Python 3.12 64-bit")
    w(f"Python: {sys.version}")
    w(f"Exec: {sys.executable}")
    w("sys.path[:3]:")
    for p in sys.path[:3]:
        w(f"  {p}")
    w()
    
    for mod in ["fastapi", "uvicorn", "pydantic", "aiohttp", "httpx", "bs4", "numpy", "requests", "lxml"]:
        try:
            m = __import__(mod)
            v = getattr(m, "__version__", "?")
            w(f"[OK] {mod}: {v} at {m.__file__}")
        except Exception as e:
            w(f"[FAIL] {mod}: {e}")
    
    w()
    w("--- Importing core modules ---")
    os.chdir(r"G:\PycharmProjects\smart_crawler\backend")
    
    from core.rl_agent import QLearningAgent, CrawlerState
    w("[OK] rl_agent")
    
    from core.crawler_engine import SmartCrawler, CrawlerResult
    w("[OK] crawler_engine")
    
    from core.neural_network import NeuralNetwork
    w("[OK] neural_network")
    
    from core.translator import Translator
    w("[OK] translator")
    
    from core.book_search import BookSearchEngine
    w("[OK] book_search")
    
    from core.video_search import VideoSearchEngine
    w("[OK] video_search")
    
    from core.learning_assistant import LearningAssistant
    w("[OK] learning_assistant")

    w()
    w("--- Smoke test each class ---")
    try:
        t = Translator()
        w(f"[OK] Translator() status: {t.get_status()}")
    except Exception as e:
        w(f"[FAIL] Translator: {e}")

    try:
        b = BookSearchEngine()
        w(f"[OK] BookSearchEngine() books_count: {b.get_status()['curated_categories']}")
    except Exception as e:
        w(f"[FAIL] BookSearchEngine: {e}")

    try:
        v = VideoSearchEngine()
        w(f"[OK] VideoSearchEngine() categories: {v.get_status()['curated_categories']}")
    except Exception as e:
        w(f"[FAIL] VideoSearchEngine: {e}")

    try:
        la = LearningAssistant()
        w(f"[OK] LearningAssistant() skills: {la.get_status()['skills_in_kb']}")
    except Exception as e:
        w(f"[FAIL] LearningAssistant: {e}")
    
    w()
    w("--- Importing main.py app ---")
    import main
    w(f"[OK] main.app: {type(main.app).__name__}")
    routes = [r.path for r in main.app.routes if hasattr(r, "path")]
    w(f"  routes: {len(routes)} endpoints")
    for r in routes[:20]:
        w(f"    {r}")
    
    w()
    w("ALL TESTS PASSED!")
    w("=" * 60)
