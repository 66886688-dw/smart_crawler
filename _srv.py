import sys, os, time, subprocess, urllib.request, json

PY = r"G:\Programs\Python\Python312\pythonw.exe"
PYC = r"G:\Programs\Python\Python312\python.exe"
CWD = r"G:\PycharmProjects\smart_crawler\backend"
LOG = r"G:\PycharmProjects\smart_crawler\logs\server.log"
RESULT = r"G:\PycharmProjects\smart_crawler\startup_result.txt"

os.makedirs(os.path.dirname(LOG), exist_ok=True)
os.makedirs(os.path.dirname(RESULT), exist_ok=True)

# Kill existing port 8000 users first
try:
    subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | "
         "Select-Object -ExpandProperty OwningProcess | ForEach-Object { "
         "Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }"],
        timeout=8, capture_output=True
    )
except Exception:
    pass

time.sleep(1)

# Start server
with open(RESULT, "w", encoding="utf-8") as out:
    out.write(f"Begin startup at {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    out.flush()
    try:
        with open(LOG, "a", encoding="utf-8") as lf:
            lf.write(f"\n=== START {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n")
            lf.flush()
            DETACHED = 0x00000008
            NEWGRP = 0x00000200
            p = subprocess.Popen(
                [PYC, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"],
                cwd=CWD, stdout=lf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                creationflags=DETACHED | NEWGRP, close_fds=True
            )
        out.write(f"Started PID: {p.pid}\n")
        out.flush()
    except Exception as e:
        out.write(f"Launch error: {e}\n")
        import traceback
        out.write(traceback.format_exc() + "\n")
        out.flush()
        sys.exit(1)
    
    # Poll up to 25 times, 2s each = 50s max
    ok = False
    for i in range(1, 26):
        time.sleep(2)
        try:
            r = urllib.request.urlopen("http://127.0.0.1:8000/api/system/status", timeout=5)
            d = json.loads(r.read())
            out.write(f"=== ONLINE after {i*2}s ===\n")
            out.write(f"HTTP: {r.status}\n")
            out.write(f"API success: {d.get('success')}\n")
            mods = d.get("modules", {})
            out.write(f"Modules: {len(mods)} total\n")
            for k, v in mods.items():
                is_ok = (v is True) or (isinstance(v, dict) and v.get("available"))
                out.write(f"  {'OK' if is_ok else 'XX'} - {k}\n")
            out.write("\n--- Access URLs ---\n")
            out.write("  Home:      http://127.0.0.1:8000/\n")
            out.write("  Frontend:  http://127.0.0.1:8000/static/index.html\n")
            out.write("  API Docs:  http://127.0.0.1:8000/docs\n")
            out.write("\nServer is running in background.\n")
            out.flush()
            ok = True
            break
        except Exception as e2:
            out.write(f"  Wait {i*2}s: {e2}\n")
            out.flush()
            # check if process still alive:
            if p.poll() is not None:
                out.write(f"  !! Process died rc={p.returncode} !!\n")
                out.flush()
                break
    
    if not ok:
        out.write("\n=== FAILED TO START ===\n")
        try:
            with open(LOG, "r", encoding="utf-8", errors="ignore") as lf:
                lines = lf.readlines()
                out.write("--- Last 40 log lines ---\n")
                for ln in lines[-40:]:
                    out.write("LOG: " + ln.rstrip() + "\n")
        except Exception as e3:
            out.write(f"Could not read log: {e3}\n")
        out.flush()
        sys.exit(1)

sys.exit(0)
