import urllib.request, sys, time, os
try:
    r = urllib.request.urlopen("http://localhost:8000/api/system/status", timeout=8)
    import json
    d = json.loads(r.read())
    print("SERVER RUNNING! Status code:", r.status)
    print("Success:", d.get("success"))
    mods = d.get("modules", {})
    print("Modules loaded:")
    for k, v in mods.items():
        ok = "OK" if (v is True or (isinstance(v, dict) and v.get("available"))) else "FAIL"
        print(f"  {ok:4} - {k}")
    sys.exit(0)
except Exception as e:
    print(f"Server NOT running: {e}")
    # Try to start it
    PY = r"G:\Programs\Python\Python312\python.exe"
    CWD = r"G:\PycharmProjects\smart_crawler\backend"
    LOG = r"G:\PycharmProjects\smart_crawler\logs\server.log"
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    print(f"Starting server... (log: {LOG})")
    DETACHED_PROCESS = 0x00000008
    CREATE_NEW_PROCESS_GROUP = 0x00000200
    import subprocess
    with open(LOG, "a", encoding="utf-8") as logf:
        logf.write(f"\n===== Start {time.strftime('%Y-%m-%d %H:%M:%S')} =====\n")
        logf.flush()
        p = subprocess.Popen(
            [PY, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"],
            cwd=CWD, stdout=logf, stderr=subprocess.STDOUT,
            creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
            close_fds=True
        )
    print(f"Server PID: {p.pid} - Waiting 10s for startup...")
    time.sleep(10)
    try:
        r = urllib.request.urlopen("http://localhost:8000/api/system/status", timeout=8)
        d = json.loads(r.read())
        print(f"SUCCESS! Server now live at http://localhost:8000")
        print(f"Modules: {list(d.get('modules',{}).keys())}")
    except Exception as e2:
        print(f"Failed after 10s: {e2}")
        try:
            with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
                print("Last 25 log lines:")
                for line in lines[-25:]:
                    print(" ", line.rstrip())
        except Exception as e3:
            print(f"Read log fail: {e3}")
