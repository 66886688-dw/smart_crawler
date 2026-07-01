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
            "domain_restrict", "random_explore", "backtrack"
        ]
        
        self.action_names = {
            "bfs": "广度优先搜索",
            "dfs": "深度优先搜索",
            "keyword_focus": "关键词聚焦",
            "domain_restrict": "域名限制",
            "random_explore": "随机探索",
            "backtrack": "回溯搜索"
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
