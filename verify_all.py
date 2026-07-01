import sys
import os
sys.path.insert(0, r"G:\PycharmProjects\smart_crawler\backend")

report_path = r"G:\PycharmProjects\smart_crawler\verify_report.txt"
f_out = open(report_path, "w", encoding="utf-8")

def write(msg=""):
    print(msg)
    f_out.write(msg + "\n")
    f_out.flush()

results = []
def check(name, condition, detail=""):
    status = "✅ PASS" if condition else "❌ FAIL"
    line = f"{status} | {name}"
    if detail:
        line += f" - {detail}"
    write(line)
    results.append((name, condition, detail))

write("=" * 70)
write("   智能爬虫与学习系统 - 模块验证报告")
write("=" * 70)
write(f"Python版本: {sys.version}")
write(f"Python路径: {sys.executable}")
write(f"工作目录: {os.getcwd()}")
write()

try:
    import fastapi
    check("1. fastapi", True, fastapi.__version__)
except Exception as e:
    check("1. fastapi", False, str(e))

try:
    import uvicorn
    check("2. uvicorn", True, getattr(uvicorn, "__version__", "unknown"))
except Exception as e:
    check("2. uvicorn", False, str(e))

try:
    import pydantic
    check("3. pydantic", True, getattr(pydantic, "VERSION", str(getattr(pydantic, "__version__", "unknown"))))
except Exception as e:
    check("3. pydantic", False, str(e))

for pkg, name in [("aiohttp", "4. aiohttp"), ("bs4", "5. beautifulsoup4"), 
                  ("numpy", "6. numpy"), ("httpx", "7. httpx"), ("requests", "8. requests")]:
    try:
        __import__(pkg)
        check(name, True)
    except Exception as e:
        check(name, False, str(e))

write()
write("-" * 70)
write("   核心模块验证")
write("-" * 70)

try:
    from core.rl_agent import QLearningAgent, CrawlerState
    check("9. RL强化学习模块", True)
    try:
        agent = QLearningAgent()
        check("9.1 QLearningAgent实例化", True)
        state = CrawlerState(target_keywords=["python", "教程"], depth=0, domain="general", link_count=5)
        action = agent.select_action(state)
        check("9.2 选择策略动作", True, f"动作={action}")
    except Exception as e:
        check("9.x RL测试", False, str(e))
except Exception as e:
    check("9. RL强化学习模块", False, str(e))

try:
    from core.crawler_engine import SmartCrawler, CrawlerResult
    check("10. 爬虫引擎模块", True)
except Exception as e:
    check("10. 爬虫引擎模块", False, str(e))

try:
    from core.neural_network import NeuralCrawlerAgent
    check("11. 神经网络模块", True)
    try:
        nn = NeuralCrawlerAgent()
        check("11.1 实例化", True)
        check("11.2 状态", True, str(nn.get_status()))
    except Exception as e:
        check("11.x 神经网络测试", False, str(e))
except Exception as e:
    check("11. 神经网络模块", False, str(e))

try:
    from core.translator import MultiDimensionalTranslator
    check("12. 翻译模块", True)
    try:
        tr = MultiDimensionalTranslator()
        check("12.1 实例化", True)
        import asyncio
        res = asyncio.run(tr.translate("学习", "zh", "en"))
        check("12.2 翻译测试", True, f"keys={list(res.keys())[:6]}")
    except Exception as e:
        check("12.x 翻译测试", False, str(e))
except Exception as e:
    check("12. 翻译模块", False, str(e))

try:
    from core.book_search import BookSearchEngine
    check("13. 书籍搜索模块", True)
    try:
        bs = BookSearchEngine()
        check("13.1 实例化", True)
    except Exception as e:
        check("13.1 实例化", False, str(e))
except Exception as e:
    check("13. 书籍搜索模块", False, str(e))

try:
    from core.video_search import VideoSearchEngine
    check("14. 视频搜索模块", True)
    try:
        vs = VideoSearchEngine()
        check("14.1 实例化", True)
    except Exception as e:
        check("14.1 实例化", False, str(e))
except Exception as e:
    check("14. 视频搜索模块", False, str(e))

try:
    from core.learning_assistant import LearningAssistant
    check("15. 学习助手模块", True)
    try:
        la = LearningAssistant()
        check("15.1 实例化", True)
        skills = la.get_all_available_skills()
        check("15.2 技能列表", True, f"{len(skills)}个技能")
        plan = la.get_learning_plan("Python编程", "beginner", 2)
        check("15.3 学习路径", True, f"found={plan.get('found')}")
    except Exception as e:
        check("15.x 学习助手测试", False, str(e))
except Exception as e:
    check("15. 学习助手模块", False, str(e))

write()
write("-" * 70)
write("   FastAPI应用验证")
write("-" * 70)

try:
    from main import app
    check("16. FastAPI主应用", True)
    routes = [r.path for r in app.routes if hasattr(r, 'path')]
    check("16.1 路由数量", True, f"{len(routes)}个")
    check("16.2 关键端点", all([
        "/api/crawl/start" in routes,
        any(r.startswith("/api/translate") for r in routes),
        any(r.startswith("/api/books") for r in routes),
        any(r.startswith("/api/videos") for r in routes),
        any(r.startswith("/api/learning") for r in routes),
        "/api/system/status" in routes,
    ]), "爬虫/翻译/书籍/视频/学习/状态")
except Exception as e:
    check("16. FastAPI主应用", False, str(e))

write()
write("=" * 70)
passed = sum(1 for _, ok, _ in results if ok)
total = len(results)
write(f"   验证结果: {passed}/{total} 项通过")
write("=" * 70)

if passed < total:
    write("\n失败项目:")
    for name, ok, detail in results:
        if not ok:
            write(f"  ❌ {name}: {detail}")

f_out.close()
print(f"\n报告: {report_path}")
