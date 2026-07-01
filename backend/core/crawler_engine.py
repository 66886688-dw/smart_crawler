import sys
import os
import asyncio
import re
import time
import urllib.parse
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Callable
from urllib.parse import urljoin, urlparse, quote, urlunparse

sys.path.insert(0, r"G:\lib")

import aiohttp
from bs4 import BeautifulSoup

try:
    from fake_useragent import UserAgent
    FAKE_UA_AVAILABLE = True
except ImportError:
    FAKE_UA_AVAILABLE = False


@dataclass
class CrawlerResult:
    url: str
    title: str = ""
    content: str = ""
    links: List[str] = field(default_factory=list)
    images: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    status_code: int = 0
    error: Optional[str] = None
    relevance_score: float = 0.0
    crawled_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict:
        return {
            "url": self.url,
            "title": self.title,
            "content": self.content,
            "links": self.links[:20],
            "images": self.images[:10],
            "metadata": self.metadata,
            "status_code": self.status_code,
            "error": self.error,
            "relevance_score": self.relevance_score,
            "crawled_at": self.crawled_at
        }


class SmartCrawler:
    def __init__(self, rl_agent=None, max_pages: int = 50, max_depth: int = 3,
                 max_concurrent: int = 5, request_timeout: int = 20,
                 request_delay: float = 0.5, data_path: str = None):
        self.rl_agent = rl_agent
        self.max_pages = max_pages
        self.max_depth = max_depth
        self.max_concurrent = max_concurrent
        self.request_timeout = request_timeout
        self.request_delay = request_delay

        if data_path is None:
            data_path = r"G:\PycharmProjects\smart_crawler\data"
        self.data_path = data_path
        os.makedirs(self.data_path, exist_ok=True)

        if FAKE_UA_AVAILABLE:
            self.ua = UserAgent()
        else:
            self.user_agents = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15"
            ]

        self.session = None
        self.visited_urls: set = set()
        self.results: List[CrawlerResult] = []
        self.last_request_time: Dict[str, float] = {}
        self.domain_request_count: Dict[str, int] = {}

    def _get_random_headers(self, domain: str = "") -> Dict[str, str]:
        if FAKE_UA_AVAILABLE:
            user_agent = self.ua.random
        else:
            import random
            user_agent = random.choice(self.user_agents)

        return {
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0'
        }

    async def _respect_rate_limit(self, domain: str):
        if domain in self.last_request_time:
            elapsed = time.time() - self.last_request_time[domain]
            if elapsed < self.request_delay:
                await asyncio.sleep(self.request_delay - elapsed)
        self.last_request_time[domain] = time.time()
        self.domain_request_count[domain] = self.domain_request_count.get(domain, 0) + 1

    @staticmethod
    def _clean_text(text: str) -> str:
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[\n\r\t]', ' ', text)
        return text.strip()

    @staticmethod
    def _get_domain(url: str) -> str:
        try:
            return urlparse(url).netloc
        except:
            return ""

    def _calculate_relevance(self, url: str, title: str, content: str,
                             keywords: List[str]) -> float:
        score = 0.0
        text = f"{title} {content} {url}".lower()
        keywords_lower = [kw.lower() for kw in keywords]

        for kw in keywords_lower:
            if kw in title.lower():
                score += 10.0
            if kw in content.lower()[:500]:
                score += 5.0
            count = text.count(kw)
            score += min(count, 10) * 1.0

        if all(kw in text for kw in keywords_lower):
            score += 20.0

        title_len = len(title)
        if 10 < title_len < 100:
            score += 2.0

        return score / (len(keywords_lower) * 10.0 + 1.0)

    def _extract_content(self, soup: BeautifulSoup) -> str:
        for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside',
                             'noscript', 'iframe', 'form', 'button']):
            element.decompose()

        content_tags = soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
                                       'li', 'article', 'section', 'div'])
        texts = []
        for tag in content_tags:
            text = tag.get_text(strip=True)
            if text and len(text) > 15 and len(text) < 2000:
                texts.append(text)

        return ' '.join(texts)

    def _extract_links(self, soup: BeautifulSoup, base_url: str,
                       keywords: List[str]) -> List[str]:
        links = []
        keywords_lower = [kw.lower() for kw in keywords]

        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            try:
                full_url = urljoin(base_url, href)
                parsed = urlparse(full_url)

                if parsed.scheme not in ('http', 'https'):
                    continue

                clean_url = urlunparse((
                    parsed.scheme, parsed.netloc, parsed.path,
                    parsed.params, parsed.query, ''
                ))

                if clean_url in links or clean_url in self.visited_urls:
                    continue

                link_text = a_tag.get_text(strip=True).lower()
                link_relevance = sum(1 for kw in keywords_lower if kw in link_text or kw in clean_url.lower())

                if link_relevance > 0 or len(links) < 50:
                    links.append((link_relevance, clean_url))

            except Exception:
                continue

        links.sort(key=lambda x: x[0], reverse=True)
        return [url for _, url in links[:100]]

    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        images = []
        for img in soup.find_all('img', src=True):
            src = img['src']
            try:
                full_url = urljoin(base_url, src)
                if full_url.startswith('http') and full_url not in images:
                    images.append(full_url)
            except Exception:
                continue
        return images[:20]

    async def fetch(self, url: str, keywords: List[str]) -> Optional[CrawlerResult]:
        if url in self.visited_urls:
            return None

        domain = self._get_domain(url)
        await self._respect_rate_limit(domain)
        self.visited_urls.add(url)

        try:
            headers = self._get_random_headers(domain)
            timeout = aiohttp.ClientTimeout(total=self.request_timeout)

            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, headers=headers, allow_redirects=True,
                                       max_redirects=5) as response:
                    status_code = response.status

                    if status_code != 200:
                        return CrawlerResult(
                            url=url,
                            status_code=status_code,
                            error=f"HTTP {status_code}"
                        )

                    content_type = response.headers.get('Content-Type', '')
                    if 'text/html' not in content_type and 'application/xml' not in content_type:
                        return CrawlerResult(
                            url=url,
                            status_code=status_code,
                            error=f"Not HTML content: {content_type[:50]}"
                        )

                    html = await response.text(encoding='utf-8', errors='replace')
                    soup = BeautifulSoup(html, 'lxml')

                    title = soup.title.string if soup.title else ""
                    title = self._clean_text(title)
                    content = self._extract_content(soup)
                    content = self._clean_text(content)
                    links = self._extract_links(soup, url, keywords)
                    images = self._extract_images(soup, url)

                    metadata = {}
                    for meta in soup.find_all('meta'):
                        name = meta.get('name') or meta.get('property')
                        if name and meta.get('content'):
                            metadata[name] = meta['content']

                    relevance_score = self._calculate_relevance(url, title, content, keywords)

                    return CrawlerResult(
                        url=url,
                        title=title,
                        content=content,
                        links=links,
                        images=images,
                        metadata=metadata,
                        status_code=status_code,
                        relevance_score=relevance_score
                    )

        except asyncio.TimeoutError:
            return CrawlerResult(url=url, error="Request timeout")
        except Exception as e:
            return CrawlerResult(url=url, error=str(e))

    def _generate_seed_urls(self, target_info: str) -> List[str]:
        keywords = [kw.strip() for kw in target_info.split() if kw.strip()]
        if not keywords:
            return []

        query = quote(' '.join(keywords))
        seed_urls = [
            f"https://www.bing.com/search?q={query}",
            f"https://search.yahoo.com/search?p={query}",
            f"https://duckduckgo.com/html/?q={query}",
            f"https://www.baidu.com/s?wd={query}",
            f"https://www.sogou.com/web?query={query}",
            f"https://so.toutiao.com/search?keyword={query}",
            f"https://www.zhihu.com/search?q={query}",
            f"https://search.bilibili.com/all?keyword={query}",
            f"https://weibo.com/search?q={query}"
        ]

        return seed_urls

    async def crawl(self, target_info: str, task_id: str = None,
                    progress_callback: Callable = None) -> List[Dict]:
        keywords = [kw.strip() for kw in target_info.split() if kw.strip()]
        if not keywords:
            return []

        seed_urls = self._generate_seed_urls(target_info)
        url_queue: List[Tuple[int, int, str]] = [(0, 100, url) for url in seed_urls]

        sem = asyncio.Semaphore(self.max_concurrent)
        self.visited_urls = set()
        self.results = []

        async def fetch_with_semaphore(depth: int, priority: int, url: str):
            async with sem:
                result = await self.fetch(url, keywords)
                return depth, result

        tasks_pending = []
        pages_crawled = 0

        while url_queue and pages_crawled < self.max_pages:
            url_queue.sort(key=lambda x: (-x[1], x[0]))

            batch = []
            while url_queue and len(batch) < self.max_concurrent and pages_crawled < self.max_pages:
                depth, priority, url = url_queue.pop(0)
                if depth > self.max_depth:
                    continue
                batch.append((depth, priority, url))

            if not batch:
                break

            tasks = [fetch_with_semaphore(d, p, u) for d, p, u in batch]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            for result_item in results:
                if isinstance(result_item, Exception) or not result_item:
                    continue

                depth, crawl_result = result_item
                if crawl_result is None:
                    continue

                pages_crawled += 1

                if crawl_result.error is None and crawl_result.content:
                    self.results.append(crawl_result)

                    if depth < self.max_depth:
                        for link in crawl_result.links:
                            link_priority = 50
                            if any(kw.lower() in link.lower() for kw in keywords):
                                link_priority = 80
                            url_queue.append((depth + 1, link_priority, link))

                if progress_callback:
                    try:
                        progress_callback()
                    except:
                        pass

            await asyncio.sleep(0.1)

        self.results.sort(key=lambda r: r.relevance_score, reverse=True)

        if self.rl_agent is not None:
            try:
                from .rl_agent import CrawlerState
                state = CrawlerState(
                    target_keywords=keywords,
                    depth=0,
                    domain="general",
                    link_count=len(self.visited_urls)
                )
                results_dicts = [r.to_dict() for r in self.results[:30]]
                reward = self.rl_agent.calculate_reward(state, results_dicts, "bfs")
                next_state = CrawlerState(
                    target_keywords=keywords,
                    depth=1,
                    domain="general",
                    link_count=len(self.visited_urls)
                )
                self.rl_agent.learn(state, "bfs", reward, next_state)
                print(f"强化学习更新 - 奖励: {reward:.2f}, 探索率: {self.rl_agent.epsilon:.4f}")
            except Exception as e:
                print(f"强化学习更新失败: {e}")

        return [r.to_dict() for r in self.results]

    def get_status(self) -> Dict:
        return {
            "visited_urls": len(self.visited_urls),
            "results_count": len(self.results),
            "domain_requests": self.domain_request_count,
            "max_pages": self.max_pages,
            "max_depth": self.max_depth,
            "max_concurrent": self.max_concurrent
        }
