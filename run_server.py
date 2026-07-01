import sys
import os
import subprocess

PYTHON = r"G:\Programs\Python\Python312\python.exe"
MAIN_PY = r"G:\PycharmProjects\smart_crawler\backend\main.py"
LOG_DIR = r"G:\PycharmProjects\smart_crawler\logs"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "server_output.log")

os.chdir(r"G:\PycharmProjects\smart_crawler\backend")

sys.stdout.flush()
sys.stderr.flush()
with open(LOG_FILE, "w", encoding="utf-8") as log:
    log.write(f"Starting at {os.popen('date /t & time /t').read()}\n")
    log.write(f"Python: {PYTHON}\n")
    log.write(f"Main: {MAIN_PY}\n\n")
    log.flush()
    
    process = subprocess.Popen(
        [PYTHON, MAIN_PY],
        stdout=log,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=r"G:\PycharmProjects\smart_crawler\backend",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"}
    )
    
    log.write(f"\nProcess PID: {process.pid}\n")
    log.flush()
    print(f"[LAUNCHER] Started server PID={process.pid}")
    print(f"[LAUNCHER] Log: {LOG_FILE}")
    print(f"[LAUNCHER] Waiting 15 seconds to check if server stays up...")
    
    import time
    for i in range(15):
        if process.poll() is not None:
            break
        time.sleep(1)
    
    if process.poll() is None:
        print(f"[LAUNCHER] Server is running! PID={process.pid}")
        print(f"[LAUNCHER] Open http://localhost:8000/static/index.html")
        log.write("\nServer is running after 15s check.\n")
    else:
        print(f"[LAUNCHER] Server exited with code {process.returncode}")
        log.write(f"\nServer exited with code {process.returncode}\n")
    
    log.flush()
