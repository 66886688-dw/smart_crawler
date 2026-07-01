import subprocess, sys, os

PY = r"G:\Programs\Python\Python312\python.exe"
LOG = r"G:\PycharmProjects\smart_crawler\logs\install_gtts.txt"
os.makedirs(os.path.dirname(LOG), exist_ok=True)

with open(LOG, "w", encoding="utf-8") as f:
    for pkg in ["gtts", "deep-translator", "pygame"]:
        f.write(f"Installing {pkg}...\n")
        r = subprocess.run([PY, "-m", "pip", "install", pkg, "--no-input"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
        status = "OK" if r.returncode == 0 else "FAIL"
        f.write(f"  {status} (code={r.returncode})\n")
        if r.stdout:
            for ln in r.stdout.strip().splitlines()[-8:]:
                f.write(f"  OUT: {ln}\n")
        if r.stderr:
            for ln in r.stderr.strip().splitlines()[-8:]:
                f.write(f"  ERR: {ln}\n")
        f.write("\n")
    
    for pkg in ["gtts", "deep_translator"]:
        try:
            m = __import__(pkg)
            f.write(f"Import test: {pkg} OK at {m.__file__}\n")
        except Exception as e:
            f.write(f"Import test: {pkg} FAIL: {e}\n")
print(f"Done, log: {LOG}")
