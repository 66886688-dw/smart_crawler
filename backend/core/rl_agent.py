import sys
import os
import json
import random
from dataclasses import dataclass
from typing import List, Dict, Tuple

sys.path.insert(0, r"G:\lib")

import numpy as np


@dataclass
class CrawlerState:
    target_keywords: List[str]
    depth: int
    domain: str
    link_count: int

    def to_tuple(self) -> Tuple:
        return (
            tuple(sorted(self.target_keywords))[:3],
            min(self.depth, 5),
            self.domain,
            min(self.link_count, 100)
        )


class QLearningAgent:
    def __init__(self, learning_rate: float = 0.1, discount_factor: float = 0.95,
                 epsilon: float = 1.0, epsilon_min: float = 0.01,
                 epsilon_decay: float = 0.995, data_path: str = None):
        self.lr = learning_rate
        self.gamma = discount_factor
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        
        if data_path is None:
            data_path = r"G:\PycharmProjects\smart_crawler\data"
        self.data_path = data_path
        os.makedirs(self.data_path, exist_ok=True)
        
        self.q_table_path = os.path.join(self.data_path, "q_table.json")
        self.q_table: Dict[str, Dict[str, float]] = {}
        
        self.actions = [
            "bfs", "dfs", "keyword_focus",
            "domain_restrict", "random_explore", "backtrack",
            "content_analysis", "link_density", "page_rank",
            "time_based", "site_map", "social_signal",
            "semantic_search", "deep_crawl", "focused_crawl",
            "ua_rotate", "proxy_switch", "delay_random",
            "cookie_refresh", "header_spoof", "human_simulate",
            "distributed", "cache_bypass", "captcha_bypass",
            "content_depth", "structured_extract", "metadata_extract",
            "media_extract", "recursive_extract", "nested_loop",
            "multi_level", "iterative_refine", "contextual_extract",
            "relation_graph"
        ]
        
        self.action_names = {
            "bfs": "广度优先搜索",
            "dfs": "深度优先搜索",
            "keyword_focus": "关键词聚焦",
            "domain_restrict": "域名限制",
            "random_explore": "随机探索",
            "backtrack": "回溯搜索",
            "content_analysis": "内容分析",
            "link_density": "链接密度",
            "page_rank": "页面权重",
            "time_based": "时间优先",
            "site_map": "站点地图",
            "social_signal": "社交信号",
            "semantic_search": "语义搜索",
            "deep_crawl": "深度爬取",
            "focused_crawl": "聚焦爬取",
            "ua_rotate": "UA轮换",
            "proxy_switch": "代理切换",
            "delay_random": "随机延迟",
            "cookie_refresh": "Cookie刷新",
            "header_spoof": "请求头伪装",
            "human_simulate": "人类行为模拟",
            "distributed": "分布式爬取",
            "cache_bypass": "缓存绕过",
            "captcha_bypass": "验证码处理",
            "content_depth": "内容深度提取",
            "structured_extract": "结构化提取",
            "metadata_extract": "元数据提取",
            "media_extract": "媒体资源提取",
            "recursive_extract": "递归提取",
            "nested_loop": "嵌套循环提取",
            "multi_level": "多级提取",
            "iterative_refine": "迭代精炼",
            "contextual_extract": "上下文感知提取",
            "relation_graph": "关系图提取"
        }
        
        self.total_reward = 0.0
        self.training_count = 0
        self.history_path = os.path.join(self.data_path, "training_history.json")
        self.history = []
        
        self._load()

    def _load(self):
        if os.path.exists(self.q_table_path):
            try:
                with open(self.q_table_path, "r", encoding="utf-8") as f:
                    self.q_table = json.load(f)
                print(f"加载Q表成功，共 {len(self.q_table)} 个状态")
            except Exception as e:
                print(f"加载Q表失败: {e}")
        
        if os.path.exists(self.history_path):
            try:
                with open(self.history_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.total_reward = data.get("total_reward", 0)
                    self.training_count = data.get("training_count", 0)
                    self.history = data.get("history", [])
            except Exception as e:
                print(f"加载训练历史失败: {e}")

    def _save(self):
        try:
            with open(self.q_table_path, "w", encoding="utf-8") as f:
                json.dump(self.q_table, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存Q表失败: {e}")
        
        try:
            with open(self.history_path, "w", encoding="utf-8") as f:
                json.dump({
                    "total_reward": self.total_reward,
                    "training_count": self.training_count,
                    "history": self.history[-100:]
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存训练历史失败: {e}")

    def _get_state_key(self, state: CrawlerState) -> str:
        return str(state.to_tuple())

    def _get_q_values(self, state_key: str) -> Dict[str, float]:
        if state_key not in self.q_table:
            self.q_table[state_key] = {a: 0.0 for a in self.actions}
        return self.q_table[state_key]

    def choose_action(self, state: CrawlerState) -> str:
        state_key = self._get_state_key(state)
        q_values = self._get_q_values(state_key)

        if random.random() < self.epsilon:
            return random.choice(self.actions)
        else:
            max_q = max(q_values.values())
            best_actions = [a for a, q in q_values.items() if q == max_q]
            return random.choice(best_actions)

    def get_policy(self, state: CrawlerState) -> Dict[str, float]:
        state_key = self._get_state_key(state)
        q_values = self._get_q_values(state_key)
        
        values = list(q_values.values())
        if all(v == 0 for v in values):
            return {a: 1.0 / len(self.actions) for a in self.actions}
        
        exp_values = np.exp(np.array(values) - max(values))
        probs = exp_values / exp_values.sum()
        return dict(zip(self.actions, [float(p) for p in probs]))

    def calculate_reward(self, state: CrawlerState, results: List[Dict],
                        action: str) -> float:
        reward = 0.0
        keywords = [kw.lower() for kw in state.target_keywords]
        
        for result in results:
            text = f"{result.get('title', '')} {result.get('content', '')}".lower()
            match_count = sum(1 for kw in keywords if kw in text)
            reward += match_count * 5.0
            
            if all(kw in text for kw in keywords):
                reward += 15.0
        
        reward += len(results) * 0.5
        reward += (5 - state.depth) * 2.0
        
        domains = set()
        for result in results:
            url = result.get("url", "")
            if url:
                try:
                    from urllib.parse import urlparse
                    domains.add(urlparse(url).netloc)
                except:
                    pass
        reward += len(domains) * 2.0
        
        if action == "keyword_focus" and len(results) > 0:
            reward += 5.0
        if action == "bfs" and state.depth <= 1:
            reward += 3.0
        if action == "random_explore" and self.epsilon > 0.5:
            reward += 2.0
        if action == "content_analysis":
            content_length = sum(len(r.get("content", "")) for r in results)
            reward += min(content_length / 500, 5.0)
        if action == "link_density" and len(results) > 0:
            avg_links = sum(len(r.get("links", [])) for r in results) / max(len(results), 1)
            reward += min(avg_links / 10, 4.0)
        if action == "page_rank":
            reward += len(results) * 0.8
        if action == "time_based" and state.depth <= 2:
            reward += 4.0
        if action == "site_map" and len(results) > 5:
            reward += 3.0
        if action == "social_signal":
            reward += len(domains) * 1.5
        if action == "semantic_search":
            for result in results:
                text = f"{result.get('title', '')} {result.get('content', '')}".lower()
                if any(kw in text for kw in keywords):
                    reward += 2.0
        if action == "deep_crawl" and state.depth >= 2:
            reward += 3.0
        if action == "focused_crawl" and len(keywords) > 0:
            reward += 4.0
        
        if action == "ua_rotate":
            success_rate = sum(1 for r in results if r.get("status_code", 200) == 200) / max(len(results), 1)
            reward += success_rate * 6.0
        if action == "proxy_switch":
            reward += len(results) * 1.2
            if len(domains) > 1:
                reward += 3.0
        if action == "delay_random":
            reward += min(len(results) * 0.6, 5.0)
        if action == "cookie_refresh":
            valid_results = [r for r in results if r.get("content") and len(r["content"]) > 100]
            reward += len(valid_results) * 0.8
        if action == "header_spoof":
            success_count = sum(1 for r in results if r.get("status_code") in [200, 301, 302])
            reward += success_count * 0.7
        if action == "human_simulate":
            reward += len(results) * 0.9
            if state.depth > 0:
                reward += 2.0
        if action == "distributed":
            reward += len(domains) * 2.0
            reward += len(results) * 0.5
        if action == "cache_bypass":
            new_content_count = sum(1 for r in results if r.get("content") and "cache" not in r.get("url", "").lower())
            reward += new_content_count * 1.0
        if action == "captcha_bypass":
            if len(results) > 0:
                reward += 10.0
            else:
                reward -= 5.0
        
        if action == "content_depth":
            total_content_len = sum(len(r.get("content", "")) for r in results)
            avg_content_len = total_content_len / max(len(results), 1)
            reward += min(avg_content_len / 200, 8.0)
        if action == "structured_extract":
            struct_count = sum(1 for r in results if r.get("metadata") and len(r["metadata"]) > 0)
            reward += struct_count * 1.5
        if action == "metadata_extract":
            meta_total = sum(len(r.get("metadata", {})) for r in results)
            reward += min(meta_total / 5, 6.0)
        if action == "media_extract":
            media_count = sum(len(r.get("images", [])) + len(r.get("videos", [])) for r in results)
            reward += media_count * 1.0
        if action == "recursive_extract":
            reward += len(results) * 1.5
            if state.depth >= 2:
                reward += 5.0
        if action == "nested_loop":
            nested_count = sum(len(r.get("links", [])) for r in results)
            reward += min(nested_count / 5, 6.0)
            if nested_count > 10:
                reward += 3.0
        if action == "multi_level":
            reward += len(results) * 1.2
            reward += len(domains) * 1.0
        if action == "iterative_refine":
            valid_count = sum(1 for r in results if r.get("content") and len(r["content"]) > 200)
            reward += valid_count * 1.2
        if action == "contextual_extract":
            for result in results:
                text = f"{result.get('title', '')} {result.get('content', '')}"
                if len(text) > 300:
                    reward += 2.0
        if action == "relation_graph":
            link_count = sum(len(r.get("links", [])) for r in results)
            reward += min(link_count / 8, 5.0)
            if len(domains) > 2:
                reward += 3.0
        
        return reward

    def learn(self, state: CrawlerState, action: str, reward: float,
              next_state: CrawlerState):
        state_key = self._get_state_key(state)
        next_state_key = self._get_state_key(next_state)
        
        current_q = self._get_q_values(state_key)
        next_q = self._get_q_values(next_state_key)
        
        current_q[action] = current_q[action] + self.lr * (
            reward + self.gamma * max(next_q.values()) - current_q[action]
        )
        
        self.total_reward += reward
        self.training_count += 1
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
        
        self.history.append({
            "state": state_key,
            "action": action,
            "reward": reward,
            "epsilon": self.epsilon
        })
        
        if self.training_count % 10 == 0:
            self._save()

    def get_status(self) -> Dict:
        return {
            "total_reward": self.total_reward,
            "training_count": self.training_count,
            "epsilon": self.epsilon,
            "epsilon_min": self.epsilon_min,
            "learning_rate": self.lr,
            "discount_factor": self.gamma,
            "q_table_size": len(self.q_table),
            "actions": [
                {"key": k, "name": v} for k, v in self.action_names.items()
            ]
        }
