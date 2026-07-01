import urllib.request, json, sys, time
try:
    r = urllib.request.urlopen("http://localhost:8000/api/system/status", timeout=10)
    d = json.loads(r.read())
    print("STATUS_CODE:", r.status)
    print("SUCCESS:", d.get("success"))
    mods = d.get("modules", {})
    print("MODULE_COUNT:", len(mods))
    for k, v in mods.items():
        ok = "OK" if (v is True or (isinstance(v, dict) and v.get("available"))) else "FAIL"
        print(f"MODULE: {ok} - {k}")
    sys.exit(0)
except Exception as e:
    print(f"NOT_RUNNING: {e}")
    # Try starting
    import subprocess, os
    PY = r"G:\Programs\Python\Python312\python.exe"
    CWD = r"G:\PycharmProjects\smart_crawler\backend"
    LOG = r"G:\PycharmProjects\smart_crawler\logs\server.log"
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    DETACHED = 0x00000008
    NEWGRP = 0x00000200
    with open(LOG, "a", encoding="utf-8") as lf:
        lf.write(f"\n=== START {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n")
        lf.flush()
        p = subprocess.Popen(
            [PY, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"],
            cwd=CWD, stdout=lf, stderr=subprocess.STDOUT,
            creationflags=DETACHED | NEWGRP, close_fds=True
        )
    print(f"LAUNCHED_PID: {p.pid}")
    for i in range(1, 11):
        time.sleep(2)
        try:
            r = urllib.request.urlopen("http://localhost:8000/api/system/status", timeout=5)
            d = json.loads(r.read())
            print(f"RUNNING_AFTER_{i*2}s: {d.get('success')}")
            mods = d.get("modules", {})
            for k, v in mods.items():
                ok = "OK" if (v is True or (isinstance(v, dict) and v.get("available"))) else "FAIL"
                print(f"MODULE: {ok} - {k}")
            sys.exit(0)
        except Exception as e2:
            print(f"WAIT_{i*2}s: {e2}")
    print(f"FAILED_AFTER_20s")
    try:
        with open(LOG, "r", encoding="utf-8", errors="ignore") as lf:
            lines = lf.readlines()
            for ln in lines[-30:]:
                print("LOG:", ln.rstrip())
    except Exception as e3:
        print(f"LOG_READ_ERR: {e3}")
    sys.exit(1)
