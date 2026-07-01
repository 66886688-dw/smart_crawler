import urllib.request, json, sys, time, subprocess, os

PY = r"G:\Programs\Python\Python312\python.exe"
CWD = r"G:\PycharmProjects\smart_crawler\backend"
LOG = r"G:\PycharmProjects\smart_crawler\logs\server.log"
RESULT = r"G:\PycharmProjects\smart_crawler\startup_result.txt"

os.makedirs(os.path.dirname(LOG), exist_ok=True)

with open(RESULT, "w", encoding="utf-8") as out:
    
    # Step 1: Check if already running
    try:
        r = urllib.request.urlopen("http://localhost:8000/api/system/status", timeout=5)
        d = json.loads(r.read())
        out.write("STATUS: ALREADY_RUNNING\n")
        out.write(f"HTTP_STATUS: {r.status}\n")
        out.write(f"SUCCESS: {d.get('success')}\n")
        mods = d.get("modules", {})
        out.write(f"MODULE_TOTAL: {len(mods)}\n")
        for k, v in mods.items():
            ok = "OK" if (v is True or (isinstance(v, dict) and v.get("available"))) else "FAIL"
            out.write(f"MODULE: {ok} - {k}\n")
        out.write("\n访问地址:\n")
        out.write("  http://localhost:8000/\n")
        out.write("  http://localhost:8000/static/index.html\n")
        out.write("  http://localhost:8000/docs\n")
        out.write("\n项目已正常运行，服务器在后台持续运行中。\n")
        out.flush()
        sys.exit(0)
    except Exception as e:
        out.write(f"NOT_RUNNING: {e}\n")
        out.flush()
    
    # Step 2: Start server
    out.write("启动服务器中...\n")
    out.flush()
    DETACHED = 0x00000008
    NEWGRP = 0x00000200
    try:
        with open(LOG, "a", encoding="utf-8") as lf:
            lf.write(f"\n=== START {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n")
            lf.flush()
            p = subprocess.Popen(
                [PY, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"],
                cwd=CWD, stdout=lf, stderr=subprocess.STDOUT,
                creationflags=DETACHED | NEWGRP, close_fds=True
            )
        out.write(f"PID: {p.pid}\n")
        out.flush()
    except Exception as e:
        out.write(f"LAUNCH_ERR: {e}\n")
        out.flush()
        sys.exit(1)
    
    # Step 3: Poll for readiness (max 30s)
    for i in range(1, 16):
        time.sleep(2)
        try:
            r = urllib.request.urlopen("http://localhost:8000/api/system/status", timeout=5)
            d = json.loads(r.read())
            out.write(f"LAUNCH_SUCCESS: after {i*2}s\n")
            out.write(f"HTTP_STATUS: {r.status}\n")
            out.write(f"SUCCESS: {d.get('success')}\n")
            mods = d.get("modules", {})
            out.write(f"MODULE_TOTAL: {len(mods)}\n")
            for k, v in mods.items():
                ok = "OK" if (v is True or (isinstance(v, dict) and v.get("available"))) else "FAIL"
                out.write(f"MODULE: {ok} - {k}\n")
            out.write("\n访问地址:\n")
            out.write("  http://localhost:8000/\n")
            out.write("  http://localhost:8000/static/index.html\n")
            out.write("  http://localhost:8000/docs\n")
            out.write("\n项目启动完成，服务器在后台持续运行中。\n")
            out.flush()
            sys.exit(0)
        except Exception as e2:
            out.write(f"POLL_{i*2}s: {e2}\n")
            out.flush()
    
    out.write("LAUNCH_FAILED: timeout after 30s\n")
    try:
        with open(LOG, "r", encoding="utf-8", errors="ignore") as lf:
            lines = lf.readlines()
            out.write("--- LAST 30 LOG LINES ---\n")
            for ln in lines[-30:]:
                out.write("LOG: " + ln)
    except Exception as e3:
        out.write(f"LOG_READ_ERR: {e3}\n")
    out.flush()
    sys.exit(1)
