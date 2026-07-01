from typing import List, Dict, Optional, Any
import asyncio
import json
import os
from dataclasses import dataclass, field, asdict
from datetime import datetime
import urllib.parse


@dataclass
class VideoResource:
    title: str
    url: str
    platform: str = ""
    author: str = ""
    description: str = ""
    duration: str = ""
    views: str = ""
    level: str = "beginner"
    is_free: bool = True
    has_subtitles: bool = True
    language: str = "zh"
    tags: List[str] = field(default_factory=list)
    thumbnail: str = ""
    rating: float = 0.0
    added_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict:
        return asdict(self)


CURATED_VIDEOS: Dict[str, List[Dict]] = {
    "python": [
        {
            "title": "Python编程零基础入门教学（全集）",
            "url": "https://search.bilibili.com/all?keyword=Python%E5%85%A5%E9%97%A8%E6%95%99%E7%A8%8B",
            "platform": "bilibili",
            "author": "多UP主合集",
            "description": "B站上高质量的Python入门教程合集，适合零基础快速上手Python编程语言。",
            "duration": "~20小时",
            "views": "百万+",
            "level": "beginner",
            "is_free": True,
            "has_subtitles": True,
            "language": "zh",
            "tags": ["Python", "入门", "编程"],
            "rating": 4.8
        },
        {
            "title": "Python爬虫从入门到精通教程",
            "url": "https://search.bilibili.com/all?keyword=Python%E7%88%AC%E8%99%AB%E6%95%99%E7%A8%8B",
            "platform": "bilibili",
            "author": "技术UP主合集",
            "description": "requests、BeautifulSoup、Selenium、Scrapy等爬虫技术实战教程，附项目实战。",
            "duration": "~15小时",
            "views": "50万+",
            "level": "intermediate",
            "is_free": True,
            "has_subtitles": True,
            "language": "zh",
            "tags": ["Python", "爬虫", "实战"],
            "rating": 4.7
        },
    ],
    "机器学习": [
        {
            "title": "吴恩达机器学习2024（中文翻译版）",
            "url": "https://search.bilibili.com/all?keyword=%E5%90%B4%E6%81%A9%E8%BE%BE%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0",
            "platform": "bilibili",
            "author": "Andrew Ng (Coursera)",
            "description": "斯坦福大学吴恩达教授经典机器学习课程，B站中文翻译高清完整版。ML入门必看！",
            "duration": "~30小时",
            "views": "千万+",
            "level": "beginner",
            "is_free": True,
            "has_subtitles": True,
            "language": "zh/en",
            "tags": ["机器学习", "Andrew Ng", "经典"],
            "rating": 5.0
        },
        {
            "title": "李宏毅机器学习2024春季课程",
            "url": "https://search.bilibili.com/all?keyword=%E6%9D%8E%E5%AE%8F%E6%AF%85%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A02024",
            "platform": "bilibili",
            "author": "李宏毅 (台大)",
            "description": "台大李宏毅教授最新机器学习课程，幽默风趣，通俗易懂，涵盖深度学习前沿。",
            "duration": "~40小时",
            "views": "百万+",
            "level": "intermediate",
            "is_free": True,
            "has_subtitles": True,
            "language": "zh",
            "tags": ["机器学习", "深度学习", "台大"],
            "rating": 4.9
        },
    ],
    "深度学习": [
        {
            "title": "PyTorch深度学习实战教程",
            "url": "https://search.bilibili.com/all?keyword=PyTorch%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0",
            "platform": "bilibili",
            "author": "技术UP主合集",
            "description": "PyTorch框架从零到实战，包含CNN、RNN、GAN、Transformer等核心模型实现。",
            "duration": "~25小时",
            "views": "80万+",
            "level": "intermediate",
            "is_free": True,
            "has_subtitles": True,
            "language": "zh",
            "tags": ["PyTorch", "深度学习", "实战"],
            "rating": 4.7
        },
    ],
    "算法": [
        {
            "title": "LeetCode算法面试题精讲（Python版）",
            "url": "https://search.bilibili.com/all?keyword=LeetCode%E7%AE%97%E6%B3%95%E8%AE%B2%E8%A7%A3",
            "platform": "bilibili",
            "author": "算法UP主合集",
            "description": "数据结构与算法面试题系统讲解，包含数组、链表、树、图、动态规划等专题。",
            "duration": "~60小时",
            "views": "百万+",
            "level": "intermediate",
            "is_free": True,
            "has_subtitles": True,
            "language": "zh",
            "tags": ["算法", "LeetCode", "面试"],
            "rating": 4.8
        },
    ],
    "前端": [
        {
            "title": "Vue3+React前端开发全家桶教程",
            "url": "https://search.bilibili.com/all?keyword=Vue3%20React%20%E5%89%8D%E7%AB%AF%E6%95%99%E7%A8%8B",
            "platform": "bilibili",
            "author": "前端UP主合集",
            "description": "HTML/CSS/JavaScript基础 + Vue3 + React + TypeScript 完整前端学习路线。",
            "duration": "~100小时",
            "views": "百万+",
            "level": "beginner",
            "is_free": True,
            "has_subtitles": True,
            "language": "zh",
            "tags": ["前端", "Vue", "React"],
            "rating": 4.6
        },
    ],
    "java": [
        {
            "title": "Java从入门到精通（2024最新版）",
            "url": "https://search.bilibili.com/all?keyword=Java%E5%85%A5%E9%97%A8%E6%95%99%E7%A8%8B2024",
            "platform": "bilibili",
            "author": "JavaUP主合集",
            "description": "Java基础语法 + 面向对象 + SpringBoot框架 + 微服务分布式项目实战。",
            "duration": "~80小时",
            "views": "百万+",
            "level": "beginner",
            "is_free": True,
            "has_subtitles": True,
            "language": "zh",
            "tags": ["Java", "Spring", "后端"],
            "rating": 4.7
        },
    ],
}

BILIBILI_SEARCH = "https://search.bilibili.com/all?keyword="
YOUTUBE_SEARCH = "https://www.youtube.com/results?search_query="
COURSERA_SEARCH = "https://www.coursera.org/search?query="


class VideoSearchEngine:
    def __init__(self, data_path: str = "G:/PycharmProjects/smart_crawler/data"):
        self.data_path = data_path
        os.makedirs(data_path, exist_ok=True)
        self.history_file = os.path.join(data_path, "video_search_history.json")
        self.history: List[Dict] = self._load_history()

    def _load_history(self) -> List[Dict]:
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return []

    def _save_history(self):
        try:
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(self.history[-500:], f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _search_curated(self, query: str, level: Optional[str] = None, 
                       free_only: bool = True) -> List[Dict]:
        q = query.lower().strip()
        results = []
        for key, videos in CURATED_VIDEOS.items():
            if key in q or q in key:
                results.extend(videos)
                continue
            for video in videos:
                text = (video["title"] + " " + video["author"] + " " + 
                       " ".join(video.get("tags", []))).lower()
                if any(w in text for w in q.split() if len(w) > 1):
                    results.append(video)
        if level and level != "all":
            results = [v for v in results if v.get("level") == level]
        if free_only:
            results = [v for v in results if v.get("is_free", True)]
        seen = set()
        uniq = []
        for r in results:
            k = r["title"]
            if k not in seen:
                seen.add(k)
                uniq.append(r)
        return uniq

    async def search_videos(self, query: str,
                           platforms: Optional[List[str]] = None,
                           level: Optional[str] = None,
                           free_only: bool = True) -> Dict:
        if platforms is None:
            platforms = ["bilibili", "youtube", "coursera"]
        
        all_videos: List[Dict] = []
        
        all_videos.extend(self._search_curated(query, level, free_only))
        
        encoded_q = urllib.parse.quote(query)
        
        if "bilibili" in platforms:
            all_videos.append({
                "title": f"B站搜索: {query}",
                "url": BILIBILI_SEARCH + encoded_q,
                "platform": "bilibili",
                "author": "官方搜索结果",
                "description": "点击链接在哔哩哔哩(B站)搜索相关视频教程，中文资源最丰富的平台",
                "level": level or "all",
                "is_free": True,
                "has_subtitles": True,
                "language": "zh",
                "tags": ["B站", "搜索链接"],
                "rating": 4.5
            })
        
        if "youtube" in platforms:
            all_videos.append({
                "title": f"YouTube搜索: {query}",
                "url": YOUTUBE_SEARCH + encoded_q,
                "platform": "youtube",
                "author": "官方搜索结果",
                "description": "点击链接在YouTube搜索全球优质英文教程和技术视频",
                "level": level or "all",
                "is_free": True,
                "has_subtitles": True,
                "language": "en",
                "tags": ["YouTube", "搜索链接", "英文"],
                "rating": 4.5
            })
        
        if "coursera" in platforms:
            all_videos.append({
                "title": f"Coursera搜索: {query}",
                "url": COURSERA_SEARCH + encoded_q,
                "platform": "coursera",
                "author": "官方搜索结果",
                "description": "全球顶尖大学课程平台，包含斯坦福、MIT、北大等名校系统课程",
                "level": level or "all",
                "is_free": False,
                "has_subtitles": True,
                "language": "en/zh",
                "tags": ["Coursera", "大学课程", "认证"],
                "rating": 4.6
            })
        
        self.history.append({
            "query": query,
            "platforms": platforms,
            "result_count": len(all_videos),
            "timestamp": datetime.now().isoformat()
        })
        self._save_history()
        
        return {
            "success": True,
            "query": query,
            "platforms": platforms,
            "total": len(all_videos),
            "results": all_videos,
            "note": "所有资源均来自公开合法平台，仅供学习研究使用"
        }

    def get_status(self) -> Dict:
        return {
            "available": True,
            "history_count": len(self.history),
            "curated_categories": len(CURATED_VIDEOS),
            "supported_platforms": ["bilibili", "youtube", "coursera"]
        }
