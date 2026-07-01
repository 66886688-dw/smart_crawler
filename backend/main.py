import sys
import os
import site

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

os.environ.setdefault("PYTHONIOENCODING", "utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if sys.platform == "win32":
    G_LIB = r"G:\lib"
    if os.path.isdir(G_LIB) and G_LIB not in sys.path:
        sys.path.append(G_LIB)

import asyncio
import uuid
import json
from typing import Dict, List, Optional, Any

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(
    title="智能爬虫与学习系统",
    description="基于强化学习和神经网络的全网智能爬取 + 多维度学习助手",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

frontend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

try:
    from core.rl_agent import QLearningAgent, CrawlerState
    rl_agent = QLearningAgent()
    print("✓ QLearningAgent 加载成功")
except Exception as e:
    print(f"✗ QLearningAgent 加载失败: {e}")
    rl_agent = None

try:
    from core.crawler_engine import SmartCrawler, CrawlerResult
    print("✓ SmartCrawler 加载成功")
except Exception as e:
    print(f"✗ SmartCrawler 加载失败: {e}")
    SmartCrawler = None

try:
    from core.neural_network import NeuralNetwork
    neural_agent = NeuralNetwork()
    print("✓ NeuralNetwork 加载成功")
except Exception as e:
    print(f"✗ NeuralNetwork 加载失败: {e}")
    neural_agent = None

try:
    from core.translator import Translator
    translator = Translator()
    print("✓ Translator (多维度翻译词典) 加载成功")
except Exception as e:
    print(f"✗ Translator 加载失败: {e}")
    translator = None

try:
    from core.book_search import BookSearchEngine
    book_search = BookSearchEngine()
    print("✓ BookSearchEngine 加载成功")
except Exception as e:
    print(f"✗ BookSearchEngine 加载失败: {e}")
    book_search = None

try:
    from core.video_search import VideoSearchEngine
    video_search = VideoSearchEngine()
    print("✓ VideoSearchEngine 加载成功")
except Exception as e:
    print(f"✗ VideoSearchEngine 加载失败: {e}")
    video_search = None

try:
    from core.learning_assistant import LearningAssistant
    learning_assistant = LearningAssistant()
    print("✓ LearningAssistant 加载成功")
except Exception as e:
    print(f"✗ LearningAssistant 加载失败: {e}")
    learning_assistant = None

crawl_tasks: Dict[str, Dict] = {}


class CrawlRequest(BaseModel):
    target_info: str
    max_pages: int = Field(default=50, ge=5, le=500)
    max_depth: int = Field(default=3, ge=1, le=10)


class TranslateRequest(BaseModel):
    text: str
    source_lang: str = "auto"
    target_lang: str = "zh"


class BookSearchRequest(BaseModel):
    query: str
    sources: Optional[List[str]] = None


class VideoSearchRequest(BaseModel):
    query: str
    platforms: Optional[List[str]] = None
    level: Optional[str] = None
    free_only: bool = False


class LearningPlanRequest(BaseModel):
    skill: str
    level: str = "beginner"
    hours_per_day: int = Field(default=2, ge=1, le=12)


class PracticeRequest(BaseModel):
    skill: str
    difficulty: str = "all"


@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html>
        <head><title>智能爬虫与学习系统 v2.0</title></head>
        <body style="font-family:sans-serif;padding:40px;background:linear-gradient(135deg,#667eea,#764ba2);min-height:100vh;color:white;">
            <h1>🕷️ 智能爬虫与学习系统 v2.0</h1>
            <p>基于强化学习 + 神经网络的全网智能爬取 + 多维度学习助手</p>
            <h2>功能模块：</h2>
            <ul>
                <li><strong>🔍 智能全网爬虫</strong> - Q-Learning强化学习自主选择策略</li>
                <li><strong>🧠 神经网络内容理解</strong> - PyTorch深度学习分类与推荐</li>
                <li><strong>📚 书籍资源搜索</strong> - Open Library、Google Books等合法资源</li>
                <li><strong>🎬 教学视频搜索</strong> - B站、YouTube、Coursera等平台</li>
                <li><strong>📖 多维度翻译词典</strong> - 发音、词源、解释、例句、同义词</li>
                <li><strong>🎯 智能学习助手</strong> - 学习路径规划、实践例子、知识图谱</li>
            </ul>
            <h3>快速开始：</h3>
            <p><a href="/static/index.html" style="color:yellow;font-size:20px;">➡️ 打开前端页面</a></p>
            <p><a href="/docs" style="color:yellow;">📚 API文档 (Swagger UI)</a></p>
            <hr>
            <p style="color:#ffdddd;font-size:12px;">
                ⚠️ 免责声明：本系统仅供合法学习研究使用，严禁用于破解网站、盗取账号、获取隐私、盗版下载等非法行为。
                请遵守目标网站robots.txt协议和相关法律法规。
            </p>
        </body>
    </html>
    """


@app.post("/api/crawl/start")
async def start_crawl(request: CrawlRequest, background_tasks: BackgroundTasks):
    if not request.target_info.strip():
        raise HTTPException(status_code=400, detail="目标信息不能为空")

    task_id = str(uuid.uuid4())
    crawl_tasks[task_id] = {
        "task_id": task_id,
        "target_info": request.target_info,
        "status": "pending",
        "results": [],
        "updates": 0,
        "created_at": asyncio.get_event_loop().time(),
        "max_pages": request.max_pages,
        "max_depth": request.max_depth
    }

    async def run_crawl():
        try:
            crawl_tasks[task_id]["status"] = "running"
            crawler = SmartCrawler(
                rl_agent=rl_agent,
                max_pages=request.max_pages,
                max_depth=request.max_depth
            )
            results = await crawler.crawl(
                target_info=request.target_info,
                task_id=task_id,
                progress_callback=lambda: crawl_tasks[task_id].__setitem__("updates", crawl_tasks[task_id]["updates"] + 1)
            )
            enhanced_results = []
            if neural_agent:
                for r in results:
                    try:
                        enhanced = neural_agent.process_crawl_result(r)
                        enhanced_results.append(enhanced)
                    except:
                        enhanced_results.append(r)
            else:
                enhanced_results = results
            crawl_tasks[task_id]["status"] = "completed"
            crawl_tasks[task_id]["results"] = enhanced_results
            crawl_tasks[task_id]["completed_at"] = asyncio.get_event_loop().time()
        except Exception as e:
            crawl_tasks[task_id]["status"] = "failed"
            crawl_tasks[task_id]["error"] = str(e)
            print(f"任务失败 {task_id}: {e}")

    background_tasks.add_task(run_crawl)
    return {
        "task_id": task_id,
        "status": "pending",
        "message": f"爬取任务已创建，正在处理: {request.target_info}"
    }


def sort_results_by_comprehensive(results):
    import time
    
    def comprehensive_score(r):
        relevance = r.get("relevance_score", 0)
        smart = r.get("smart_score", 0)
        crawled_at = r.get("crawled_at", 0)
        
        norm_relevance = relevance / 10.0 if relevance > 0 else 0
        norm_smart = smart / 5.0 if smart > 0 else 0
        
        current_time = time.time()
        age_hours = (current_time - crawled_at) / 3600
        freshness = max(0, 1 - age_hours / 24)
        
        score = norm_relevance * 0.4 + norm_smart * 0.3 + freshness * 0.3
        return score
    
    return sorted(results, key=comprehensive_score, reverse=True)


@app.get("/api/crawl/status/{task_id}")
async def get_crawl_status(task_id: str):
    if task_id not in crawl_tasks:
        raise HTTPException(status_code=404, detail="任务不存在")
    task = crawl_tasks[task_id]
    
    results = sort_results_by_comprehensive(task.get("results", []))
    total = len(results)
    page_size = 10
    total_pages = (total + page_size - 1) // page_size
    paginated_results = results[:page_size]
    
    return {
        "task_id": task_id,
        "status": task["status"],
        "total_results": total,
        "page": 1,
        "page_size": page_size,
        "total_pages": total_pages,
        "sort_by": "comprehensive",
        "results": paginated_results,
        "progress": {
            "updates": task.get("updates", 0),
            "max_pages": task.get("max_pages", 50)
        }
    }


@app.get("/api/crawl/result/{task_id}")
async def get_crawl_result(task_id: str, page: int = 1):
    if task_id not in crawl_tasks:
        raise HTTPException(status_code=404, detail="任务不存在")
    task = crawl_tasks[task_id]
    
    results = sort_results_by_comprehensive(task.get("results", []))
    total = len(results)
    page_size = 10
    total_pages = (total + page_size - 1) // page_size
    page = max(1, min(page, total_pages))
    start = (page - 1) * page_size
    end = start + page_size
    paginated_results = results[start:end]
    
    return {
        "task_id": task_id,
        "status": task["status"],
        "total_results": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "sort_by": "comprehensive",
        "results": paginated_results
    }


@app.get("/api/agent/status")
async def get_agent_status():
    rl_status = rl_agent.get_status() if rl_agent else {"error": "RL agent not loaded"}
    nn_status = neural_agent.get_status() if neural_agent else {"error": "Neural agent not loaded"}
    
    current_policy = {}
    if rl_agent:
        try:
            demo_state = CrawlerState(target_keywords=["demo"], depth=0, domain="general", link_count=0)
            current_policy = rl_agent.get_policy(demo_state)
        except:
            pass

    return {
        "rl_agent": rl_status,
        "neural_agent": nn_status,
        "current_policy": current_policy
    }


@app.get("/api/tasks")
async def list_tasks():
    return {
        "total_tasks": len(crawl_tasks),
        "tasks": [
            {
                "task_id": tid,
                "target_info": t["target_info"],
                "status": t["status"],
                "result_count": len(t.get("results", [])),
                "created_at": t.get("created_at")
            }
            for tid, t in crawl_tasks.items()
        ]
    }


@app.post("/api/translate")
async def translate(request: TranslateRequest):
    if not translator:
        raise HTTPException(status_code=503, detail="翻译模块未加载")
    try:
        result = await translator.translate(request.text, request.source_lang, request.target_lang)
        return {
            "success": True,
            "query": request.text,
            "translation": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"翻译失败: {str(e)}")


@app.get("/api/translate/{word}")
async def translate_get(word: str, source_lang: str = "auto", target_lang: str = "zh"):
    if not translator:
        raise HTTPException(status_code=503, detail="翻译模块未加载")
    try:
        result = await translator.translate(word, source_lang, target_lang)
        return {
            "success": True,
            "query": word,
            "translation": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"翻译失败: {str(e)}")


@app.get("/api/word-of-the-day")
async def word_of_the_day():
    if not translator:
        raise HTTPException(status_code=503, detail="翻译模块未加载")
    try:
        result = await translator.get_word_of_the_day()
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/books/search")
async def search_books(request: BookSearchRequest):
    if not book_search:
        raise HTTPException(status_code=503, detail="书籍搜索模块未加载")
    try:
        result = await book_search.search_books(request.query, request.sources)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"书籍搜索失败: {str(e)}")


@app.get("/api/books/search")
async def search_books_get(query: str):
    if not book_search:
        raise HTTPException(status_code=503, detail="书籍搜索模块未加载")
    try:
        result = await book_search.search_books(query)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"书籍搜索失败: {str(e)}")


@app.get("/api/books/learning-path/{topic}")
async def get_book_learning_path(topic: str):
    if not book_search:
        raise HTTPException(status_code=503, detail="书籍搜索模块未加载")
    try:
        result = await book_search.get_learning_path(topic)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/videos/search")
async def search_videos(request: VideoSearchRequest):
    if not video_search:
        raise HTTPException(status_code=503, detail="视频搜索模块未加载")
    try:
        result = await video_search.search_videos(
            request.query,
            request.platforms,
            request.level,
            request.free_only
        )
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"视频搜索失败: {str(e)}")


@app.get("/api/videos/search")
async def search_videos_get(
    query: str,
    level: Optional[str] = None,
    free_only: bool = False
):
    if not video_search:
        raise HTTPException(status_code=503, detail="视频搜索模块未加载")
    try:
        result = await video_search.search_videos(query, level=level, free_only=free_only)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"视频搜索失败: {str(e)}")


@app.get("/api/learning/skills")
async def get_available_skills():
    if not learning_assistant:
        raise HTTPException(status_code=503, detail="学习助手模块未加载")
    result = learning_assistant.get_all_available_skills()
    return {"success": True, "data": result}


@app.get("/api/learning/skill/{skill_name}")
async def get_skill_info(skill_name: str):
    if not learning_assistant:
        raise HTTPException(status_code=503, detail="学习助手模块未加载")
    result = learning_assistant.get_skill_info(skill_name)
    if not result.get("found") and "error" not in result:
        raise HTTPException(status_code=404, detail=result)
    return {"success": True, "data": result}


@app.post("/api/learning/plan")
async def get_learning_plan(request: LearningPlanRequest):
    if not learning_assistant:
        raise HTTPException(status_code=503, detail="学习助手模块未加载")
    result = learning_assistant.get_learning_plan(
        request.skill,
        request.level,
        request.hours_per_day
    )
    if not result.get("found"):
        raise HTTPException(status_code=404, detail=result)
    return {"success": True, "data": result}


@app.get("/api/learning/plan/{skill_name}")
async def get_learning_plan_get(
    skill_name: str,
    level: str = "beginner",
    hours_per_day: int = 2
):
    if not learning_assistant:
        raise HTTPException(status_code=503, detail="学习助手模块未加载")
    result = learning_assistant.get_learning_plan(skill_name, level, hours_per_day)
    if not result.get("found"):
        raise HTTPException(status_code=404, detail=result)
    return {"success": True, "data": result}


@app.post("/api/learning/practice")
async def get_practice_examples(request: PracticeRequest):
    if not learning_assistant:
        raise HTTPException(status_code=503, detail="学习助手模块未加载")
    result = await learning_assistant.get_practice_examples(request.skill, request.difficulty)
    if not result.get("found"):
        raise HTTPException(status_code=404, detail=result)
    return {"success": True, "data": result}


@app.get("/api/learning/practice/{skill_name}")
async def get_practice_examples_get(
    skill_name: str,
    difficulty: str = "all"
):
    if not learning_assistant:
        raise HTTPException(status_code=503, detail="学习助手模块未加载")
    result = await learning_assistant.get_practice_examples(skill_name, difficulty)
    if not result.get("found"):
        raise HTTPException(status_code=404, detail=result)
    return {"success": True, "data": result}


@app.get("/api/learning/knowledge-graph/{skill_name}")
async def get_knowledge_graph(skill_name: str):
    if not learning_assistant:
        raise HTTPException(status_code=503, detail="学习助手模块未加载")
    result = learning_assistant.get_knowledge_graph(skill_name)
    if not result.get("found"):
        raise HTTPException(status_code=404, detail=result)
    return {"success": True, "data": result}


@app.get("/api/system/status")
async def system_status():
    return {
        "success": True,
        "system": {
            "name": "智能爬虫与学习系统",
            "version": "2.0.0",
            "storage_location": "G盘（不占用C盘空间）"
        },
        "modules": {
            "crawler_engine": SmartCrawler is not None,
            "rl_agent": rl_agent is not None,
            "neural_network": neural_agent is not None,
            "translator": translator.get_status() if translator else False,
            "book_search": book_search.get_status() if book_search else False,
            "video_search": video_search.get_status() if video_search else False,
            "learning_assistant": learning_assistant.get_status() if learning_assistant else False
        },
        "disclaimer": "本系统仅供合法学习研究使用，严禁用于非法用途。"
    }


if __name__ == "__main__":
    import uvicorn
    log_dir = r"G:\PycharmProjects\smart_crawler\logs"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "server.log")
    import builtins
    _old_print = builtins.print
    def log_print(*args, **kwargs):
        try:
            msg = " ".join(str(a) for a in args)
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(msg + "\n")
        except Exception:
            pass
        _old_print(*args, **kwargs)
    builtins.print = log_print
    print("=" * 60)
    print("   智能爬虫与学习系统 v2.0 启动中...")
    print("=" * 60)
    print(f"  项目位置: G:\\PycharmProjects\\smart_crawler")
    print(f"  Python位置: G:\\Programs\\Python\\Python312 (64位 AMD64)")
    print(f"  Python版本: {sys.version}")
    print(f"  数据存储: G:\\PycharmProjects\\smart_crawler\\data")
    print(f"  日志位置: {log_file}")
    print()
    print("  访问地址:")
    print("    主页:     http://localhost:8000/")
    print("    前端页面: http://localhost:8000/static/index.html")
    print("    API文档:  http://localhost:8000/docs")
    print()
    print("  功能模块:")
    print(f"    {'✓' if SmartCrawler else '✗'} 智能全网爬虫 (强化学习)")
    print(f"    {'✓' if neural_agent else '✗'} 神经网络内容理解")
    print(f"    {'✓' if translator else '✗'} 多维度翻译词典")
    print(f"    {'✓' if book_search else '✗'} 书籍资源搜索")
    print(f"    {'✓' if video_search else '✗'} 教学视频搜索")
    print(f"    {'✓' if learning_assistant else '✗'} 智能学习助手")
    print()
    print("=" * 60)
    print("  ⚠️  本系统仅供合法学习研究使用")
    print("=" * 60)
    try:
        uvicorn.run(app, host="0.0.0.0", port=8000)
    except Exception as e:
        print(f"启动失败: {e}")
        import traceback
        print(traceback.format_exc())
