import sys
import os
import subprocess
import traceback

PYTHON = r"G:\Programs\Python\Python312\python.exe"
MAIN_PY = r"G:\PycharmProjects\smart_crawler\backend\main.py"
LOG_DIR = r"G:\PycharmProjects\smart_crawler\logs"
OUT_LOG = os.path.join(LOG_DIR, "launcher_stdout.log")
ERR_LOG = os.path.join(LOG_DIR, "launcher_stderr.log")

os.makedirs(LOG_DIR, exist_ok=True)

sys.stdout = open(OUT_LOG, "w", encoding="utf-8")
sys.stderr = open(ERR_LOG, "w", encoding="utf-8")

def flush():
    sys.stdout.flush()
    sys.stderr.flush()

print(f"Launcher starting...")
print(f"Python: {PYTHON}")
print(f"Main: {MAIN_PY}")
flush()

try:
    os.chdir(r"G:\PycharmProjects\smart_crawler\backend")
    result = subprocess.run(
        [PYTHON, MAIN_PY],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30
    )
    print(f"Exit code: {result.returncode}")
    if result.stdout:
        print(f"\nSTDOUT:\n{result.stdout}")
    if result.stderr:
        print(f"\nSTDERR:\n{result.stderr}")
    flush()
except subprocess.TimeoutExpired:
    print("Timeout (30s) - server likely running OK in background")
    flush()
except Exception as e:
    print(f"Launcher exception: {e}")
    print(traceback.format_exc())
    flush()
