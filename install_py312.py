import subprocess, sys, os

PY = r"G:\Programs\Python\Python312\python.exe"
LOG = r"G:\PycharmProjects\smart_crawler\logs\py312_install.txt"
os.makedirs(os.path.dirname(LOG), exist_ok=True)

packages = [
    "fastapi",
    "uvicorn[standard]",
    "pydantic>=2.0",
    "aiohttp",
    "httpx",
    "beautifulsoup4",
    "lxml",
    "numpy",
    "python-multipart",
    "requests",
]

with open(LOG, "w", encoding="utf-8") as f:
    for pkg in packages:
        cmd = [PY, "-m", "pip", "install", "--quiet", pkg]
        print(f"安装 {pkg} ...", end=" ", flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        ok = r.returncode == 0
        print("✓" if ok else "✗")
        f.write(f"{'✓' if ok else '✗'} {pkg}\n")
        if not ok:
            if r.stderr:
                for ln in r.stderr.strip().splitlines()[-10:]:
                    f.write(f"    ERR: {ln}\n")

print(f"\n日志: {LOG}")
