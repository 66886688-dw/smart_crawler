from typing import List, Dict, Optional, Any
import asyncio
import json
import os
from dataclasses import dataclass, field, asdict
from datetime import datetime
import urllib.parse


@dataclass
class BookResource:
    title: str
    author: str = ""
    description: str = ""
    publish_year: str = ""
    source: str = ""
    source_url: str = ""
    download_url: str = ""
    format: str = ""
    file_size: str = ""
    language: str = "zh"
    is_free: bool = True
    is_legal: bool = True
    rating: float = 0.0
    tags: List[str] = field(default_factory=list)
    added_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict:
        return asdict(self)


CURATED_LEGAL_BOOKS: Dict[str, List[Dict]] = {
    "python": [
        {
            "title": "Python编程：从入门到实践（第2版）",
            "author": "Eric Matthes",
            "description": "畅销Python入门教程，适合零基础学习者。涵盖Python基础语法、列表、字典、类、文件处理、测试等核心知识。",
            "publish_year": "2023",
            "source": "人民邮电出版社",
            "source_url": "https://www.ituring.com.cn/book/2784",
            "download_url": "https://www.python.org/doc/",
            "format": "PDF/纸质",
            "file_size": "~15MB",
            "language": "zh",
            "is_free": True,
            "is_legal": True,
            "rating": 4.9,
            "tags": ["Python", "入门", "编程"]
        },
        {
            "title": "流畅的Python（第2版）",
            "author": "Luciano Ramalho",
            "description": "进阶Python必读，深入理解Python语言特性和设计理念。涵盖数据模型、序列、映射、函数、对象引用、继承等。",
            "publish_year": "2022",
            "source": "O'Reilly Media",
            "source_url": "https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/",
            "download_url": "https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/",
            "format": "PDF/EPUB",
            "file_size": "~25MB",
            "language": "zh/en",
            "is_free": False,
            "is_legal": True,
            "rating": 4.8,
            "tags": ["Python", "进阶", "语言特性"]
        },
    ],
    "machine learning": [
        {
            "title": "机器学习（周志华西瓜书）",
            "author": "周志华",
            "description": "经典机器学习教材，系统介绍机器学习基本概念、算法和应用。被誉为国内机器学习入门圣经。",
            "publish_year": "2016",
            "source": "清华大学出版社",
            "source_url": "https://cs.nju.edu.cn/zhouzh/zhouzh.files/publication/MLbook2016.pdf",
            "download_url": "https://cs.nju.edu.cn/zhouzh/zhouzh.files/publication/MLbook2016.pdf",
            "format": "PDF",
            "file_size": "~10MB",
            "language": "zh",
            "is_free": True,
            "is_legal": True,
            "rating": 4.9,
            "tags": ["机器学习", "AI", "算法"]
        },
    ],
    "deep learning": [
        {
            "title": "深度学习（花书）",
            "author": "Ian Goodfellow, Yoshua Bengio, Aaron Courville",
            "description": "深度学习领域权威著作！介绍深度学习基础、实践和研究方向，AI从业者必备。",
            "publish_year": "2016",
            "source": "MIT Press",
            "source_url": "https://www.deeplearningbook.org/",
            "download_url": "https://www.deeplearningbook.org/",
            "format": "PDF/在线阅读",
            "file_size": "~20MB",
            "language": "en",
            "is_free": True,
            "is_legal": True,
            "rating": 5.0,
            "tags": ["深度学习", "神经网络", "AI"]
        },
    ],
    "算法": [
        {
            "title": "算法导论（第3版）",
            "author": "Thomas H. Cormen 等",
            "description": "算法领域经典教材，全面介绍算法设计与分析。涵盖排序、搜索、图算法、动态规划、贪心等。",
            "publish_year": "2009",
            "source": "MIT Press",
            "source_url": "https://mitpress.mit.edu/books/introduction-algorithms-third-edition",
            "download_url": "https://mitpress.mit.edu/books/introduction-algorithms-third-edition",
            "format": "PDF/纸质",
            "file_size": "~50MB",
            "language": "en/zh",
            "is_free": False,
            "is_legal": True,
            "rating": 4.8,
            "tags": ["算法", "计算机基础"]
        },
    ],
    "java": [
        {
            "title": "Effective Java（第3版）",
            "author": "Joshua Bloch",
            "description": "Java开发必读，90条实用规则帮助你编写更清晰、更健壮、更高效的Java代码。",
            "publish_year": "2018",
            "source": "Addison-Wesley",
            "source_url": "https://www.oreilly.com/library/view/effective-java-3rd/9780134685991/",
            "download_url": "https://docs.oracle.com/en/java/",
            "format": "PDF/EPUB",
            "file_size": "~8MB",
            "language": "en/zh",
            "is_free": False,
            "is_legal": True,
            "rating": 4.9,
            "tags": ["Java", "最佳实践"]
        },
    ],
    "javascript": [
        {
            "title": "JavaScript高级程序设计（第4版）",
            "author": "Nicholas C. Zakas",
            "description": "JavaScript红宝书，全面介绍ES6+语法、DOM、BOM、事件、Ajax、模块化等前端核心知识。",
            "publish_year": "2020",
            "source": "人民邮电出版社",
            "source_url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
            "download_url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
            "format": "PDF",
            "file_size": "~18MB",
            "language": "zh",
            "is_free": True,
            "is_legal": True,
            "rating": 4.7,
            "tags": ["JavaScript", "前端"]
        },
    ],
}

OPEN_LIBRARY_API = "https://openlibrary.org/search.json"
PROJECT_GUTENBERG_SEARCH = "https://www.gutenberg.org/ebooks/search/?query="


class BookSearchEngine:
    def __init__(self, data_path: str = "G:/PycharmProjects/smart_crawler/data"):
        self.data_path = data_path
        os.makedirs(data_path, exist_ok=True)
        self.history_file = os.path.join(data_path, "book_search_history.json")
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

    def _search_curated(self, query: str) -> List[Dict]:
        q = query.lower().strip()
        results = []
        for key, books in CURATED_LEGAL_BOOKS.items():
            if key in q or q in key:
                results.extend(books)
                continue
            for book in books:
                text = (book["title"] + " " + book["author"] + " " + 
                       " ".join(book.get("tags", []))).lower()
                if any(w in text for w in q.split() if len(w) > 1):
                    results.append(book)
        seen = set()
        uniq = []
        for r in results:
            k = r["title"]
            if k not in seen:
                seen.add(k)
                uniq.append(r)
        return uniq

    async def search_books(self, query: str, 
                          sources: Optional[List[str]] = None,
                          free_only: bool = True) -> Dict:
        if sources is None:
            sources = ["curated", "openlibrary"]
        
        all_books: List[Dict] = []
        
        if "curated" in sources:
            all_books.extend(self._search_curated(query))
        
        encoded_q = urllib.parse.quote(query)
        
        if "gutenberg" in sources:
            all_books.append({
                "title": f"Gutenberg项目搜索: {query}",
                "author": "Project Gutenberg",
                "description": "点击链接在古腾堡项目中搜索超过70,000本免费的公有领域书籍",
                "publish_year": "",
                "source": "Project Gutenberg (古腾堡)",
                "source_url": PROJECT_GUTENBERG_SEARCH + encoded_q,
                "download_url": PROJECT_GUTENBERG_SEARCH + encoded_q,
                "format": "多种格式",
                "file_size": "",
                "language": "多语言",
                "is_free": True,
                "is_legal": True,
                "rating": 4.5,
                "tags": ["古腾堡", "公有领域", "免费"]
            })
        
        if "openlibrary" in sources:
            all_books.append({
                "title": f"Open Library搜索: {query}",
                "author": "Internet Archive",
                "description": "Open Library拥有超过300万本可借阅的免费图书，点击链接搜索官方资源",
                "publish_year": "",
                "source": "Open Library",
                "source_url": f"https://openlibrary.org/search?q={encoded_q}",
                "download_url": f"https://openlibrary.org/search?q={encoded_q}",
                "format": "在线借阅/多种格式",
                "file_size": "",
                "language": "多语言",
                "is_free": True,
                "is_legal": True,
                "rating": 4.6,
                "tags": ["Open Library", "借阅", "免费"]
            })
        
        if free_only:
            all_books = [b for b in all_books if b.get("is_free", True)]
        
        self.history.append({
            "query": query,
            "result_count": len(all_books),
            "timestamp": datetime.now().isoformat()
        })
        self._save_history()
        
        return {
            "success": True,
            "query": query,
            "total": len(all_books),
            "results": all_books,
            "note": "所有资源均来自合法开源渠道，仅供学习研究使用"
        }

    def get_status(self) -> Dict:
        return {
            "available": True,
            "history_count": len(self.history),
            "curated_categories": len(CURATED_LEGAL_BOOKS),
            "supported_sources": ["curated", "openlibrary", "gutenberg"]
        }

    async def get_learning_path(self, topic: str) -> Dict:
        books = self._search_curated(topic)
        return {
            "success": True,
            "topic": topic,
            "book_count": len(books),
            "recommended_books": books[:8],
            "steps": [
                {"step": 1, "title": f"阅读《{books[0]['title'] if books else topic基础入门}》建立基础概念",
                 "duration": "1-2周", "resources": [b["source_url"] for b in books[:2] if b.get("source_url")]},
                {"step": 2, "title": "系统学习核心知识并做笔记", "duration": "2-4周",
                 "resources": [b["source_url"] for b in books[2:4] if b.get("source_url")]},
                {"step": 3, "title": "完成2-3个实践项目巩固", "duration": "2-4周",
                 "resources": [f"B站搜索 {topic} 实战项目"]},
                {"step": 4, "title": "深入进阶阅读经典书籍", "duration": "持续",
                 "resources": [b["source_url"] for b in books[4:6] if b.get("source_url")]},
            ]
        }
