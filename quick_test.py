import sys, os
sys.path.insert(0, r"G:\PycharmProjects\smart_crawler\backend")
sys.path.append(r"G:\lib")

with open(r"G:\PycharmProjects\smart_crawler\quick_result.txt", "w", encoding="utf-8") as f:
    def w(*msgs):
        msg = " ".join(str(m) for m in msgs)
        f.write(msg + "\n")
        f.flush()
        print(msg)
    
    w("Python:", sys.executable)
    w("sys.path[:5]:")
    for p in sys.path[:5]:
        w("  ", p)
    w("sys.path[-1]:", sys.path[-1])
    
    w("\n--- Patching pydantic ---")
    try:
        import pydantic
        w("pydantic version:", pydantic.VERSION)
        w("pydantic file:", pydantic.__file__)
        
        from typing import Set, Union, Any, Optional
        if not hasattr(pydantic, "IncEx"):
            pydantic.IncEx = Optional[Union[Set[Any], Set[Union[int, str]]]]
            w("patched pydantic.IncEx")
        else:
            w("pydantic.IncEx exists")
        if not hasattr(pydantic.main, "IncEx"):
            pydantic.main.IncEx = pydantic.IncEx
            w("patched pydantic.main.IncEx")
    except Exception as e:
        import traceback
        w("Pydantic error:", e)
        w(traceback.format_exc())
    
    w("\n--- Importing fastapi ---")
    try:
        import fastapi
        w("fastapi version:", fastapi.__version__)
        w("fastapi file:", fastapi.__file__)
        from fastapi import FastAPI
        app = FastAPI(title="test")
        w("FastAPI() OK, routes:", len(app.routes))
    except Exception as e:
        import traceback
        w("FastAPI error:", e)
        w(traceback.format_exc())
    
    w("\n--- Importing main ---")
    try:
        import main
        w("main.app:", type(main.app).__name__)
        w("routes:", len([r for r in main.app.routes if hasattr(r, "path")]))
    except Exception as e:
        import traceback
        w("main error:", e)
        w(traceback.format_exc())
