import sys
import os
import subprocess
import site

LOG_FILE = r"G:\PycharmProjects\smart_crawler\bootstrap_log.txt"
TARGET = r"G:\lib"

log_lines = []
def log(msg=""):
    log_lines.append(msg)
    print(msg, flush=True)

def save_log():
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines))

def pip_install(*packages):
    cmd = [
        sys.executable, "-m", "pip", "install",
        "--target", TARGET,
        "--cache-dir", r"G:\pip_cache",
        "--quiet", "--upgrade", *packages
    ]
    log(f"  pip install {' '.join(packages)} ...")
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        ok = result.returncode == 0
        log(f"  result: {'OK' if ok else 'FAIL'} (code {result.returncode})")
        if not ok:
            if result.stderr:
                for line in result.stderr.strip().splitlines()[-10:]:
                    log(f"    ERR: {line}")
        return ok
    except Exception as e:
        log(f"  EXCEPTION: {e}")
        return False

def main():
    log("=" * 70)
    log("  BOOTSTRAP - 智能爬虫与学习系统环境初始化")
    log("=" * 70)
    log(f"Python: {sys.executable}")
    log(f"Version: {sys.version}")

    for d in [TARGET, r"G:\pip_cache"]:
        os.makedirs(d, exist_ok=True)

    log(f"\n[1] 添加 {TARGET} 到 sys.path (末尾，保证site-packages优先)")
    if TARGET not in sys.path:
        sys.path.append(TARGET)
    log(f"  sys.path now has {len(sys.path)} entries")
    log(f"  前3项: {sys.path[:3]}")
    log(f"  最后1项: {sys.path[-1]}")
    
    log("\n[1.5] 应用 IncEx 补丁到 pydantic (Python 3.14兼容)")
    try:
        from typing import Set, Union, Any, Optional
        import pydantic
        if not hasattr(pydantic, "IncEx"):
            pydantic.IncEx = Optional[Union[Set[Any], Set[Union[int, str]]]]
            log("  ✓ pydantic.IncEx 补丁已应用")
        if not hasattr(pydantic.main, "IncEx"):
            pydantic.main.IncEx = pydantic.IncEx
            log("  ✓ pydantic.main.IncEx 补丁已应用")
        try:
            from pydantic.fields import FieldInfo
            if not hasattr(FieldInfo, "json_schema_extra"):
                FieldInfo.json_schema_extra = property(
                    lambda self: getattr(self, "extra", {}),
                    lambda self, v: setattr(self, "extra", v)
                )
                log("  ✓ FieldInfo.json_schema_extra 补丁已应用")
        except Exception as e:
            log(f"  ! FieldInfo补丁跳过: {e}")
    except Exception as e:
        log(f"  ! 补丁时异常: {e}")

    log("\n[2] 安装必要的依赖到 G:\\lib")
    basic_packages = [
        "aiohttp",
        "httpx",
        "starlette==0.27.0",
    ]
    all_ok = True
    for pkg in basic_packages:
        if not pip_install(pkg):
            all_ok = False

    log("\n[3] 验证依赖导入")
    packages_to_check = [
        ("fastapi", "fastapi"),
        ("uvicorn", "uvicorn"),
        ("pydantic", "pydantic"),
        ("starlette", "starlette"),
        ("aiohttp", "aiohttp"),
        ("httpx", "httpx"),
        ("bs4", "beautifulsoup4"),
        ("numpy", "numpy"),
        ("requests", "requests"),
    ]
    for imp_name, disp_name in packages_to_check:
        try:
            __import__(imp_name)
            log(f"  ✓ {disp_name}")
        except Exception as e:
            log(f"  ✗ {disp_name}: {e}")
            all_ok = False

    log("\n[4] 验证 FastAPI 导入")
    try:
        import fastapi
        log(f"  ✓ fastapi {fastapi.__version__}")
        from fastapi import FastAPI
        app = FastAPI()
        log("  ✓ FastAPI() 实例化成功")
    except Exception as e:
        import traceback
        log(f"  ✗ FastAPI导入失败: {e}")
        log(traceback.format_exc())
        all_ok = False

    log("\n[6] 验证核心模块导入")
    backend_path = r"G:\PycharmProjects\smart_crawler\backend"
    if backend_path not in sys.path:
        sys.path.insert(0, backend_path)
    
    core_modules = [
        "core.rl_agent",
        "core.crawler_engine", 
        "core.neural_network",
        "core.translator",
        "core.book_search",
        "core.video_search",
        "core.learning_assistant",
    ]
    for mod_name in core_modules:
        try:
            __import__(mod_name)
            log(f"  ✓ {mod_name}")
        except Exception as e:
            import traceback
            log(f"  ✗ {mod_name}: {e}")
            log("    " + "\n    ".join(traceback.format_exc().strip().splitlines()[-5:]))
            all_ok = False

    log("\n[7] 验证 main.py 应用导入")
    try:
        from main import app
        routes = [r.path for r in app.routes if hasattr(r, "path")]
        log(f"  ✓ main.app 加载成功，共 {len(routes)} 路由")
    except Exception as e:
        import traceback
        log(f"  ✗ main.app 导入失败: {e}")
        log(traceback.format_exc())
        all_ok = False

    log("\n" + "=" * 70)
    log(f"  总体结果: {'全部通过 ✓' if all_ok else '存在问题 ✗'}")
    log("=" * 70)
    
    save_log()
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())
