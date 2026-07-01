import subprocess, time, os, sys, signal, ctypes

PY = r"G:\Programs\Python\Python312\python.exe"
CWD = r"G:\PycharmProjects\smart_crawler\backend"
PORT = 8000
LOG = r"G:\PycharmProjects\smart_crawler\logs\server_stdout.log"

os.makedirs(os.path.dirname(LOG), exist_ok=True)

# Kill existing process on port
try:
    kill = subprocess.run(
        ["powershell", "-Command", 
         f"Get-NetTCPConnection -LocalPort {PORT} -ErrorAction SilentlyContinue | "
         "Select-Object -ExpandProperty OwningProcess | ForEach-Object { "
         "try { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue } catch {} }"],
        capture_output=True, timeout=5
    )
    print(f"[*] Cleaned port {PORT} (exit {kill.returncode})")
except Exception as e:
    print(f"[!] Port cleanup: {e}")

time.sleep(1)

print(f"[*] Starting server: {PY}")
print(f"[*] Working dir: {CWD}")

logf = open(LOG, "a", encoding="utf-8")
logf.write("\n" + "="*60 + "\n" + f"Server start at {time.strftime('%Y-%m-%d %H:%M:%S')}\n" + "="*60 + "\n")
logf.flush()

proc = subprocess.Popen(
    [PY, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", str(PORT), "--log-level", "info"],
    cwd=CWD,
    stdout=logf,
    stderr=subprocess.STDOUT,
    creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
)

print(f"[*] Server PID: {proc.pid}")
print(f"[*] Waiting for startup...")

for i in range(20):
    time.sleep(1.5)
    try:
        import urllib.request
        r = urllib.request.urlopen(f"http://localhost:{PORT}/api/system/status", timeout=5)
        import json
        d = json.loads(r.read())
        if d.get("success"):
            print(f"\n[✓] SERVER IS RUNNING! http://localhost:{PORT}")
            print(f"[✓] System status: modules loaded = {len(d.get('modules', {}))}")
            mods = d.get('modules', {})
            for name, val in mods.items():
                ok = "✓" if (val is True or (isinstance(val, dict) and val.get('available'))) else "✗"
                print(f"    {ok} {name}")
            print()
            print(f"  主页:       http://localhost:{PORT}/")
            print(f"  前端页面:   http://localhost:{PORT}/static/index.html")
            print(f"  API文档:    http://localhost:{PORT}/docs")
            print(f"  日志文件:   {LOG}")
            print()
            print(f"[i] 保持本窗口打开可让服务器持续运行。")
            print(f"[i] 关闭本窗口或按Ctrl+C可停止服务器。")
            try:
                proc.wait()
            except KeyboardInterrupt:
                print(f"\n[*] Shutting down...")
                try:
                    proc.terminate()
                    proc.wait(timeout=5)
                except Exception:
                    proc.kill()
                print(f"[✓] Server stopped.")
            sys.exit(0)
    except Exception as e:
        print(f"    ...waiting ({i+1}/20) - {e}")
        if proc.poll() is not None:
            print(f"[✗] Process exited prematurely! Return code: {proc.returncode}")
            logf.close()
            print(f"  Last log lines:")
            try:
                with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
                    lines = f.readlines()
                    for line in lines[-30:]:
                        print("  " + line.rstrip())
            except Exception as e2:
                print(f"  [Read log error] {e2}")
            sys.exit(1)

print(f"[✗] Server failed to respond after 30s.")
logf.close()
