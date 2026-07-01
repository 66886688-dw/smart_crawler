import sys, os, subprocess

PY = sys.executable
R = {}
for pkg in ["gtts", "deep-translator"]:
    try:
        __import__(pkg.replace('-','_'))
        R[pkg] = "ALREADY_INSTALLED"
    except Exception:
        r = subprocess.run([PY, "-m", "pip", "install", "--quiet", pkg],
                          capture_output=True, text=True)
        R[pkg] = "INSTALLED" if r.returncode == 0 else f"FAIL: {r.stderr[:200]}"

TEST = {}
for pkg in ["gtts", "deep_translator"]:
    try:
        m = __import__(pkg)
        TEST[pkg] = f"OK at {m.__file__}"
    except Exception as e:
        TEST[pkg] = f"FAIL: {e}"

RESULTS_DIR = r"G:\PycharmProjects\smart_crawler"
os.makedirs(RESULTS_DIR, exist_ok=True)
out = f"Install results: {R}\nImport test: {TEST}\n"
with open(os.path.join(RESULTS_DIR, "gtts_install_result.txt"), "w") as f:
    f.write(out)
print(out)
