import re
import json
import urllib.parse
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from gtts import gTTS
import io
import base64


@dataclass
class WordDefinition:
    part_of_speech: str
    definition: str
    example: Optional[str] = None


@dataclass
class Etymology:
    language: str
    original_word: str
    meaning: str
    period: Optional[str] = None


@dataclass
class TranslationResult:
    original: str
    translation: str
    phonetic: Optional[str] = None
    audio_data: Optional[str] = None
    definitions: List[WordDefinition] = field(default_factory=list)
    etymology: List[Etymology] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)
    synonyms: List[str] = field(default_factory=list)
    antonyms: List[str] = field(default_factory=list)
    related_words: List[str] = field(default_factory=list)
    usage_notes: List[str] = field(default_factory=list)
    source_lang: str = ""
    target_lang: str = ""
    error: Optional[str] = None

    def to_dict(self) -> Dict:
        return {
            "original": self.original,
            "translation": self.translation,
            "phonetic": self.phonetic,
            "has_audio": self.audio_data is not None,
            "audio_data": self.audio_data,
            "definitions": [d.__dict__ for d in self.definitions],
            "etymology": [e.__dict__ for e in self.etymology],
            "examples": self.examples,
            "synonyms": self.synonyms,
            "antonyms": self.antonyms,
            "related_words": self.related_words,
            "usage_notes": self.usage_notes,
            "source_lang": self.source_lang,
            "target_lang": self.target_lang,
            "error": self.error,
        }


class Translator:
    def __init__(self):
        self._etymology_db = self._load_etymology_db()
        self._dictionary_db = self._load_dictionary_db()

    def _load_etymology_db(self) -> Dict:
        return {
            "hello": [Etymology("Old English", "hál", "health, prosperity", "19th century")],
            "goodbye": [Etymology("Middle English", "godbwye", "God be with ye", "16th century")],
            "love": [Etymology("Old English", "lufu", "feeling of affection", "Old English period")],
            "computer": [Etymology("Latin", "computare", "to reckon, compute", "17th century")],
            "internet": [Etymology("Latin", "inter" + "network", "between networks", "20th century")],
            "python": [Etymology("Greek", "Python", "serpent in Greek mythology", "1991 (programming language)")],
            "java": [Etymology("Indonesian", "Java island", "coffee from Java", "1995 (programming language)")],
            "algorithm": [Etymology("Arabic", "al-Khwarizmi", "Persian mathematician", "17th century")],
        }

    def _load_dictionary_db(self) -> Dict:
        return {
            "hello": [
                WordDefinition("interjection", "Used as a greeting or to begin a phone conversation", "Hello, how are you?"),
                WordDefinition("noun", "An utterance of 'hello'; a greeting", "She gave me a warm hello.")
            ],
            "world": [
                WordDefinition("noun", "The earth, together with all of its countries and peoples", "The world is becoming more connected."),
                WordDefinition("noun", "A particular region or group of countries", "The Western world has different customs.")
            ],
            "computer": [
                WordDefinition("noun", "An electronic device for storing and processing data", "I use my computer for work."),
                WordDefinition("noun", "A person who makes calculations", "Before calculators, computers were people.")
            ],
            "python": [
                WordDefinition("noun", "A large heavy-bodied nonvenomous snake", "The python swallowed its prey whole."),
                WordDefinition("noun", "A high-level programming language", "Python is popular for data science.")
            ],
            "algorithm": [
                WordDefinition("noun", "A process or set of rules to be followed in calculations", "The algorithm efficiently sorted the data."),
                WordDefinition("noun", "A step-by-step procedure for solving a problem", "We need a better algorithm for this task.")
            ],
            "function": [
                WordDefinition("noun", "An activity or purpose natural to a person or thing", "The function of the heart is to pump blood."),
                WordDefinition("verb", "Work or operate in a proper or particular way", "The old machine still functions well."),
                WordDefinition("noun", "A block of code that performs a specific task", "Write a function to calculate the sum.")
            ],
            "class": [
                WordDefinition("noun", "A set or category of things having some property in common", "This class of drugs is very effective."),
                WordDefinition("noun", "A course of instruction", "I have a math class at 9 AM."),
                WordDefinition("noun", "A blueprint for creating objects in OOP", "Create a class with methods and attributes.")
            ],
            "variable": [
                WordDefinition("noun", "An element, feature, or factor that is liable to vary or change", "Temperature is a key variable."),
                WordDefinition("noun", "A named storage location in programming", "Assign the value to a variable.")
            ],
            "loop": [
                WordDefinition("noun", "A shape produced by a curve that bends around and crosses itself", "The rope formed a loop."),
                WordDefinition("verb", "Move in a circular course", "The plane looped around the city."),
                WordDefinition("noun", "A programming structure that repeats a block of code", "Use a for loop to iterate.")
            ],
            "data": [
                WordDefinition("noun", "Facts and statistics collected together for reference", "The data shows a clear trend."),
                WordDefinition("noun", "Information in digital form", "Store the data in the database.")
            ],
        }

    def _generate_audio(self, text: str, lang: str = 'en') -> Optional[str]:
        try:
            tts = gTTS(text=text, lang=lang, slow=False)
            audio_buffer = io.BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            audio_bytes = audio_buffer.read()
            return base64.b64encode(audio_bytes).decode('utf-8')
        except Exception:
            return None

    def _get_phonetic(self, word: str) -> Optional[str]:
        phonetic_db = {
            "hello": "/həˈloʊ/",
            "world": "/wɜːrld/",
            "computer": "/kəmˈpjuːtər/",
            "python": "/ˈpaɪθɑːn/",
            "algorithm": "/ˈælɡərɪðəm/",
            "function": "/ˈfʌŋkʃn/",
            "class": "/klæs/",
            "variable": "/ˈveriəbl/",
            "loop": "/luːp/",
            "data": "/ˈdeɪtə/",
        }
        return phonetic_db.get(word.lower())

    def _get_examples(self, word: str) -> List[str]:
        examples_db = {
            "hello": [
                "Hello, nice to meet you!",
                "She picked up the phone and said, 'Hello?'",
                "Hello everyone, welcome to the meeting."
            ],
            "computer": [
                "I bought a new computer for programming.",
                "The computer crashed during the presentation.",
                "Computer science is a rapidly growing field."
            ],
            "python": [
                "I'm learning Python for data analysis.",
                "Python is known for its readability.",
                "The Python community is very supportive."
            ],
            "algorithm": [
                "This algorithm has O(n log n) time complexity.",
                "Machine learning algorithms require large datasets.",
                "The algorithm correctly classified 95% of the samples."
            ],
            "function": [
                "The function returns the square of a number.",
                "This function takes two parameters.",
                "Recursive functions can be elegant but tricky."
            ],
        }
        return examples_db.get(word.lower(), [])

    def _get_synonyms(self, word: str) -> List[str]:
        synonym_db = {
            "hello": ["hi", "greetings", "hey", "good day", "howdy"],
            "computer": ["machine", "computing device", "PC", "laptop", "workstation"],
            "python": ["programming language", "serpent", "snake"],
            "algorithm": ["procedure", "method", "process", "technique", "algorithm"],
            "function": ["method", "routine", "subroutine", "procedure", "operation"],
            "class": ["category", "type", "kind", "sort", "variety"],
            "variable": ["factor", "element", "parameter", "unknown"],
            "loop": ["cycle", "repetition", "iteration", "circuit"],
            "data": ["information", "facts", "figures", "statistics"],
        }
        return synonym_db.get(word.lower(), [])

    def _get_antonyms(self, word: str) -> List[str]:
        antonym_db = {
            "hello": ["goodbye", "farewell", "bye", "see you"],
            "computer": ["human", "person"],
            "function": ["dysfunction", "malfunction"],
        }
        return antonym_db.get(word.lower(), [])

    def _get_related_words(self, word: str) -> List[str]:
        related_db = {
            "hello": ["greeting", "welcome", "introduction", "salutation"],
            "computer": ["software", "hardware", "programming", "code", "developer"],
            "python": ["programming", "coding", "data science", "AI", "machine learning"],
            "algorithm": ["complexity", "efficiency", "optimization", "sorting", "searching"],
            "function": ["parameters", "return", "call", "invoke", "recursion"],
            "class": ["object", "inheritance", "polymorphism", "encapsulation", "method"],
            "variable": ["assignment", "type", "value", "reference", "pointer"],
            "loop": ["iteration", "condition", "break", "continue", "for", "while"],
            "data": ["database", "storage", "processing", "analysis", "big data"],
        }
        return related_db.get(word.lower(), [])

    def _get_usage_notes(self, word: str) -> List[str]:
        usage_db = {
            "hello": [
                "Formal: 'Hello' is appropriate in most situations.",
                "Informal: 'Hey' or 'Hi' are more casual.",
                "Business: 'Good morning/afternoon' is more formal."
            ],
            "python": [
                "Python uses indentation to define code blocks.",
                "Python 3 is the current version, Python 2 is deprecated.",
                "PEP 8 is the style guide for Python code."
            ],
            "algorithm": [
                "Big O notation describes algorithm complexity.",
                "Consider space-time tradeoffs when choosing algorithms.",
                "Common algorithms: sorting, searching, dynamic programming."
            ],
            "function": [
                "Functions should do one thing well (single responsibility).",
                "Use descriptive names for functions.",
                "Document functions with docstrings."
            ],
            "variable": [
                "Use meaningful variable names.",
                "Follow naming conventions (snake_case in Python).",
                "Initialize variables before use."
            ],
        }
        return usage_db.get(word.lower(), [])

    def _detect_language(self, text: str) -> str:
        chinese_chars = re.findall(r'[\u4e00-\u9fff]', text)
        if len(chinese_chars) / max(1, len(text)) > 0.3:
            return 'zh'
        return 'en'

    async def translate(self, text: str, source_lang: str = 'auto', target_lang: str = 'auto') -> Dict:
        text = text.strip()
        if not text:
            return TranslationResult(original="", translation="", error="Empty text").to_dict()

        if source_lang == 'auto' or source_lang is None:
            source_lang = self._detect_language(text)
        
        if target_lang == 'auto' or target_lang is None:
            target_lang = 'en' if source_lang == 'zh' else 'zh'

        try:
            from deep_translator import GoogleTranslator
            translation = GoogleTranslator(source=source_lang, target=target_lang).translate(text)
            if not translation:
                raise Exception("empty translation")
        except Exception:
            translation = self._simple_translate(text, source_lang, target_lang)
        
        result = TranslationResult(
            original=text,
            translation=translation,
            phonetic=self._get_phonetic(text) if source_lang == 'en' else self._get_phonetic(translation),
            audio_data=self._generate_audio(translation if target_lang == 'en' else text, 
                                           'en' if target_lang == 'en' else 'zh'),
            source_lang=source_lang,
            target_lang=target_lang
        )

        lookup_word = text.lower() if source_lang == 'en' else translation.lower()
        
        if lookup_word in self._dictionary_db:
            result.definitions = self._dictionary_db[lookup_word]
        
        if lookup_word in self._etymology_db:
            result.etymology = self._etymology_db[lookup_word]
        
        result.examples = self._get_examples(lookup_word)
        result.synonyms = self._get_synonyms(lookup_word)
        result.antonyms = self._get_antonyms(lookup_word)
        result.related_words = self._get_related_words(lookup_word)
        result.usage_notes = self._get_usage_notes(lookup_word)

        return result.to_dict()

    async def get_word_of_the_day(self) -> Dict:
        import random
        from datetime import datetime
        words = list(self._dictionary_db.keys())
        seed = int(datetime.now().strftime("%Y%m%d"))
        rng = random.Random(seed)
        word = rng.choice(words) if words else "hello"
        result = await self.translate(word, 'en', 'zh')
        return {
            "word": word,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "details": result
        }

    def get_status(self) -> Dict:
        return {
            "available": True,
            "dictionary_words": len(self._dictionary_db),
            "etymology_entries": len(self._etymology_db),
            "features": ["发音", "音标", "词源", "同义词", "反义词", "例句", "使用说明", "每日单词"]
        }

    def _simple_translate(self, text: str, source_lang: str, target_lang: str) -> str:
        zh_to_en = {
            "你好": "hello",
            "世界": "world",
            "计算机": "computer",
            "编程": "programming",
            "学习": "learn",
            "函数": "function",
            "类": "class",
            "变量": "variable",
            "循环": "loop",
            "数据": "data",
            "算法": "algorithm",
            "代码": "code",
            "程序": "program",
            "网络": "network",
            "系统": "system",
            "人工智能": "artificial intelligence",
            "机器学习": "machine learning",
            "深度学习": "deep learning",
            "神经网络": "neural network",
            "数据库": "database",
            "python": "python",
            "谢谢": "thank you",
            "再见": "goodbye",
            "朋友": "friend",
            "爱": "love",
            "书": "book",
            "视频": "video",
            "音乐": "music",
            "电影": "movie",
            "工作": "work",
            "生活": "life",
            "时间": "time",
            "问题": "problem",
            "方法": "method",
            "技术": "technology",
            "科学": "science",
            "数学": "mathematics",
            "英语": "English",
            "中文": "Chinese",
        }

        en_to_zh = {v: k for k, v in zh_to_en.items()}

        words = text.split()
        translated = []

        for word in words:
            word_lower = word.lower()
            if source_lang == 'zh' and target_lang == 'en':
                if word in zh_to_en:
                    translated.append(zh_to_en[word])
                else:
                    translated.append(word)
            elif source_lang == 'en' and target_lang == 'zh':
                if word_lower in en_to_zh:
                    translated.append(en_to_zh[word_lower])
                else:
                    translated.append(word)
            else:
                translated.append(word)

        result = ' '.join(translated)
        
        if not translated or result == text:
            return f"[{target_lang.upper()}] {text}"
        
        return result

    async def translate_batch(self, texts: List[str], target_lang: str = 'auto') -> List[TranslationResult]:
        results = []
        for text in texts:
            result = await self.translate(text, target_lang)
            results.append(result)
        return results
