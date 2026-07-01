import sys
sys.path.append(r"G:\lib")
import traceback

with open(r"G:\PycharmProjects\smart_crawler\debug_result.txt", "w", encoding="utf-8") as f:
    def w(*a):
        s = " ".join(str(x) for x in a)
        f.write(s + "\n")
        f.flush()
        print(s)
    
    w("Python:", sys.executable)
    import pydantic
    w("pydantic:", pydantic.VERSION, pydantic.__file__)
    
    from typing import Optional
    from pydantic import BaseModel, AnyUrl, EmailStr
    
    w("\n尝试复现: class Contact with extra='allow'")
    try:
        class Contact(BaseModel):
            name: Optional[str] = None
            url: Optional[AnyUrl] = None
            email: Optional[EmailStr] = None
            class Config:
                extra = "allow"
        w("  OK")
        c = Contact(name="test")
        w("  instance:", c)
    except Exception as e:
        w("  FAIL:", e)
        w(traceback.format_exc())
    
    w("\n直接导入 fastapi.openapi.models:")
    try:
        import fastapi
        w("fastapi:", fastapi.__version__, fastapi.__file__)
        from fastapi.openapi import models
        w("  OK")
        w("  Contact:", models.Contact)
    except Exception as e:
        w("  FAIL:", e)
        w(traceback.format_exc())
    
    w("\n尝试 FastAPI() 实例化:")
    try:
        from fastapi import FastAPI
        app = FastAPI()
        w("  OK, routes count:", len(app.routes))
    except Exception as e:
        w("  FAIL:", e)
        w(traceback.format_exc())
