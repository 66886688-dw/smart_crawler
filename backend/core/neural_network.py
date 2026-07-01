import json
import os
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import hashlib


@dataclass
class UserFeedback:
    query: str
    response: str
    rating: int
    timestamp: datetime
    category: str = "general"


@dataclass
class LearningState:
    user_preferences: Dict[str, float] = field(default_factory=dict)
    query_history: List[str] = field(default_factory=list)
    feedback_history: List[UserFeedback] = field(default_factory=list)
    response_templates: Dict[str, str] = field(default_factory=dict)
    knowledge_base: Dict[str, Any] = field(default_factory=dict)
    learning_rate: float = 0.1
    total_interactions: int = 0


class NeuralNetwork:
    def __init__(self, data_path: str = "G:/PycharmProjects/smart_crawler/data"):
        self.data_path = data_path
        os.makedirs(data_path, exist_ok=True)
        self.state_file = os.path.join(data_path, "neural_state.json")
        self.state = self._load_state()
        self._weights = self._initialize_weights()

    def _initialize_weights(self) -> Dict[str, np.ndarray]:
        return {
            'query_embedding': np.random.randn(100, 50) * 0.01,
            'response_ranking': np.random.randn(50, 1) * 0.01,
            'preference': np.random.randn(20, 1) * 0.01,
        }

    def _load_state(self) -> LearningState:
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    state = LearningState(
                        user_preferences=data.get('user_preferences', {}),
                        query_history=data.get('query_history', []),
                        learning_rate=data.get('learning_rate', 0.1),
                        total_interactions=data.get('total_interactions', 0),
                        response_templates=data.get('response_templates', {}),
                        knowledge_base=data.get('knowledge_base', {})
                    )
                    for fb in data.get('feedback_history', []):
                        state.feedback_history.append(UserFeedback(
                            query=fb['query'],
                            response=fb['response'],
                            rating=fb['rating'],
                            timestamp=datetime.fromisoformat(fb['timestamp']),
                            category=fb.get('category', 'general')
                        ))
                    return state
            except Exception:
                pass
        return LearningState()

    def save_state(self):
        data = {
            'user_preferences': self.state.user_preferences,
            'query_history': self.state.query_history[-1000:],
            'feedback_history': [
                {
                    'query': fb.query,
                    'response': fb.response,
                    'rating': fb.rating,
                    'timestamp': fb.timestamp.isoformat(),
                    'category': fb.category
                }
                for fb in self.state.feedback_history[-500:]
            ],
            'learning_rate': self.state.learning_rate,
            'total_interactions': self.state.total_interactions,
            'response_templates': self.state.response_templates,
            'knowledge_base': self.state.knowledge_base
        }
        try:
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving state: {e}")

    def _text_to_vector(self, text: str, size: int = 50) -> np.ndarray:
        text = text.lower()
        vector = np.zeros(size)
        words = text.split()
        for i, word in enumerate(words[:size]):
            hash_val = int(hashlib.md5(word.encode()).hexdigest(), 16)
            vector[i % size] = (hash_val % 1000) / 1000.0
        return vector

    def _compute_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        if np.linalg.norm(vec1) == 0 or np.linalg.norm(vec2) == 0:
            return 0.0
        return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

    def learn_from_feedback(self, feedback: UserFeedback):
        self.state.feedback_history.append(feedback)
        self.state.total_interactions += 1

        category = feedback.category
        if category not in self.state.user_preferences:
            self.state.user_preferences[category] = 0.5
        
        adjustment = (feedback.rating - 2.5) * self.state.learning_rate * 0.1
        self.state.user_preferences[category] = max(0.0, min(1.0, 
            self.state.user_preferences[category] + adjustment))

        query_vec = self._text_to_vector(feedback.query)
        response_vec = self._text_to_vector(feedback.response)
        
        rating_factor = feedback.rating / 5.0
        self._weights['query_embedding'] += np.outer(
            np.concatenate([query_vec, np.zeros(50)]),
            response_vec[:50]
        ) * self.state.learning_rate * rating_factor

        self._weights['response_ranking'] += response_vec.reshape(-1, 1)[:50] * \
            (feedback.rating - 3) * self.state.learning_rate

        if feedback.rating >= 4:
            key = f"{feedback.category}:{feedback.query[:50]}"
            self.state.response_templates[key] = feedback.response

        self.save_state()

    def record_query(self, query: str, category: str = "general"):
        self.state.query_history.append(query)
        self.state.total_interactions += 1

        if category not in self.state.user_preferences:
            self.state.user_preferences[category] = 0.5
        else:
            self.state.user_preferences[category] = min(1.0, 
                self.state.user_preferences[category] + self.state.learning_rate * 0.01)

        self.save_state()

    def get_preferred_categories(self, top_n: int = 5) -> List[Tuple[str, float]]:
        sorted_prefs = sorted(
            self.state.user_preferences.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_prefs[:top_n]

    def suggest_related_queries(self, query: str, category: str = "general") -> List[str]:
        query_vec = self._text_to_vector(query)
        suggestions = []

        for past_query in self.state.query_history[-100:]:
            if past_query == query:
                continue
            past_vec = self._text_to_vector(past_query)
            similarity = self._compute_similarity(query_vec, past_vec)
            if similarity > 0.3:
                suggestions.append((past_query, similarity))

        suggestions.sort(key=lambda x: x[1], reverse=True)
        return [q for q, s in suggestions[:5]]

    def predict_response_quality(self, query: str, response: str) -> float:
        query_vec = self._text_to_vector(query)
        response_vec = self._text_to_vector(response)
        
        combined = np.concatenate([query_vec[:25], response_vec[:25]])
        
        if combined.shape[0] < 50:
            combined = np.pad(combined, (0, 50 - combined.shape[0]))
        
        score = np.dot(combined[:50], self._weights['response_ranking'].flatten())
        
        normalized = 1 / (1 + np.exp(-score)) * 5
        return max(1.0, min(5.0, normalized))

    def find_similar_queries(self, query: str) -> List[Dict]:
        query_vec = self._text_to_vector(query)
        results = []

        for i, past_query in enumerate(self.state.query_history[-200:]):
            if past_query == query:
                continue
            past_vec = self._text_to_vector(past_query)
            similarity = self._compute_similarity(query_vec, past_vec)
            if similarity > 0.2:
                results.append({
                    'query': past_query,
                    'similarity': similarity
                })

        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results[:10]

    def add_knowledge(self, topic: str, content: Any):
        self.state.knowledge_base[topic.lower()] = {
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'access_count': 0
        }
        self.save_state()

    def get_knowledge(self, topic: str) -> Optional[Any]:
        topic_lower = topic.lower()
        if topic_lower in self.state.knowledge_base:
            self.state.knowledge_base[topic_lower]['access_count'] += 1
            self.save_state()
            return self.state.knowledge_base[topic_lower]['content']
        return None

    def search_knowledge(self, query: str) -> List[Dict]:
        query_vec = self._text_to_vector(query)
        results = []

        for topic, data in self.state.knowledge_base.items():
            topic_vec = self._text_to_vector(topic)
            content_vec = self._text_to_vector(str(data.get('content', '')))
            combined_vec = (topic_vec + content_vec) / 2
            similarity = self._compute_similarity(query_vec, combined_vec)
            if similarity > 0.15:
                results.append({
                    'topic': topic,
                    'content': data.get('content'),
                    'similarity': similarity,
                    'access_count': data.get('access_count', 0)
                })

        results.sort(key=lambda x: x['similarity'] * (1 + np.log(1 + x['access_count'])), reverse=True)
        return results[:10]

    def get_learning_insights(self) -> Dict:
        total_feedback = len(self.state.feedback_history)
        if total_feedback > 0:
            avg_rating = sum(fb.rating for fb in self.state.feedback_history) / total_feedback
        else:
            avg_rating = 0.0

        category_stats = {}
        for fb in self.state.feedback_history:
            if fb.category not in category_stats:
                category_stats[fb.category] = {'count': 0, 'avg_rating': 0}
            category_stats[fb.category]['count'] += 1
            category_stats[fb.category]['avg_rating'] += fb.rating

        for cat in category_stats:
            category_stats[cat]['avg_rating'] /= category_stats[cat]['count']

        return {
            'total_interactions': self.state.total_interactions,
            'total_feedback': total_feedback,
            'average_rating': round(avg_rating, 2),
            'preferred_categories': self.get_preferred_categories(),
            'category_stats': category_stats,
            'knowledge_base_size': len(self.state.knowledge_base),
            'learning_rate': self.state.learning_rate,
            'recent_queries': self.state.query_history[-10:],
        }

    def adapt_learning_rate(self):
        if len(self.state.feedback_history) >= 10:
            recent_ratings = [fb.rating for fb in self.state.feedback_history[-10:]]
            avg_recent = sum(recent_ratings) / len(recent_ratings)
            
            if avg_recent > 4.0:
                self.state.learning_rate = max(0.01, self.state.learning_rate * 0.9)
            elif avg_recent < 2.5:
                self.state.learning_rate = min(0.3, self.state.learning_rate * 1.1)
        
        self.save_state()

    def evolve(self, query: str, response: str, rating: int, category: str = "general"):
        feedback = UserFeedback(
            query=query,
            response=response,
            rating=rating,
            timestamp=datetime.now(),
            category=category
        )
        self.learn_from_feedback(feedback)
        self.adapt_learning_rate()
        
        return {
            'preference_update': self.state.user_preferences.get(category, 0.5),
            'predicted_quality': self.predict_response_quality(query, response),
            'learning_rate': self.state.learning_rate
        }

    def get_status(self) -> Dict:
        return {
            "available": True,
            "total_interactions": self.state.total_interactions,
            "total_feedback": len(self.state.feedback_history),
            "knowledge_topics": len(self.state.knowledge_base),
            "learning_rate": self.state.learning_rate,
            "preferred_categories": self.get_preferred_categories(3),
            "model_path": self.data_path
        }

    def process_crawl_result(self, crawl_result: Any) -> Any:
        if hasattr(crawl_result, 'title') and hasattr(crawl_result, 'content'):
            quality = self.predict_response_quality(
                crawl_result.title or "",
                crawl_result.content or ""
            )
            if hasattr(crawl_result, 'relevance_score'):
                try:
                    crawl_result.relevance_score = (
                        crawl_result.relevance_score * 0.5 + quality * 0.5
                    )
                except Exception:
                    pass
        return crawl_result
