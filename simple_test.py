import sys
sys.path.insert(0, r"G:\lib")
sys.path.insert(0, r"G:\PycharmProjects\smart_crawler\backend")

output = []

def log(msg):
    output.append(str(msg))
    print(msg, flush=True)

try:
    log("Testing imports...")
    
    import fastapi
    log(f"fastapi: {fastapi.__version__}")
    
    import uvicorn
    log(f"uvicorn: {uvicorn.__version__}")
    
    from fastapi import FastAPI
    app = FastAPI()
    
    @app.get("/")
    def home():
        return {"status": "ok", "message": "智能爬虫与学习系统运行中"}
    
    log("Starting server on http://localhost:8000")
    log("Press Ctrl+C to stop")
    
    with open(r"G:\PycharmProjects\smart_crawler\test_output.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(output))
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
    
except Exception as e:
    import traceback
    log(f"ERROR: {e}")
    log(traceback.format_exc())
    with open(r"G:\PycharmProjects\smart_crawler\test_output.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(output))
