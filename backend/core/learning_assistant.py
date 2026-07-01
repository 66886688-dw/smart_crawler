from typing import List, Dict, Optional, Any
import asyncio
import json
import os
from dataclasses import dataclass, field, asdict
from datetime import datetime


@dataclass
class PracticeExample:
    title: str
    description: str
    difficulty: str = "easy"
    code: str = ""
    steps: List[str] = field(default_factory=list)
    expected_output: str = ""
    hints: List[str] = field(default_factory=list)
    links: List[str] = field(default_factory=list)


@dataclass
class LearningStep:
    step: int
    title: str
    description: str
    duration_estimate: str = ""
    key_concepts: List[str] = field(default_factory=list)
    resources: List[str] = field(default_factory=list)
    examples: List[Dict] = field(default_factory=list)


@dataclass
class SkillLearningPath:
    skill: str
    level: str = "beginner"
    total_duration: str = ""
    prerequisites: List[str] = field(default_factory=list)
    steps: List[Dict] = field(default_factory=list)
    practice_projects: List[Dict] = field(default_factory=list)
    further_reading: List[str] = field(default_factory=list)
    assessment: List[Dict] = field(default_factory=list)


SKILL_KNOWLEDGE_BASE: Dict[str, Dict] = {
    "python": {
        "prerequisites": ["基础计算机操作", "愿意学习编程"],
        "duration": "4-8周",
        "steps": [
            {
                "step": 1,
                "title": "Python基础语法入门",
                "description": "了解Python语言特点，安装环境，学习变量、数据类型、基本运算、输入输出。",
                "duration_estimate": "3-5天",
                "key_concepts": ["变量", "int", "float", "str", "bool", "print", "input"],
                "resources": [
                    "Python官方文档 https://docs.python.org/zh-cn/3/tutorial/",
                    "菜鸟教程Python https://www.runoob.com/python3/python3-tutorial.html"
                ],
                "examples": [
                    {
                        "title": "Hello World",
                        "difficulty": "easy",
                        "code": 'print("Hello, World!")\nname = input("请输入你的名字: ")\nprint(f"欢迎, {name}!")',
                        "steps": ["打开终端/IDLE", "输入代码", "运行观察输出"],
                        "expected_output": "打印问候语和输入的名字"
                    },
                    {
                        "title": "计算器",
                        "difficulty": "easy",
                        "code": "a = 10\nb = 3\nprint(f\"和: {a+b}\")\nprint(f\"差: {a-b}\")\nprint(f\"积: {a*b}\")\nprint(f\"商: {a/b}\")",
                        "steps": ["理解运算符", "修改变量测试", "尝试加入 input()"],
                        "expected_output": "显示四个运算结果"
                    }
                ]
            },
            {
                "step": 2,
                "title": "流程控制与列表字典",
                "description": "学习if/else条件判断、for/while循环、列表list、字典dict的操作。",
                "duration_estimate": "5-7天",
                "key_concepts": ["if/elif/else", "for循环", "while循环", "list", "dict", "切片"],
                "resources": ["廖雪峰Python教程 https://www.liaoxuefeng.com/wiki/1016959663602400"],
                "examples": [
                    {
                        "title": "猜数字游戏",
                        "difficulty": "medium",
                        "code": "import random\nanswer = random.randint(1, 100)\ncount = 0\nwhile True:\n    n = int(input(\"猜一个1-100的数: \"))\n    count += 1\n    if n == answer:\n        print(f\"恭喜！猜了{count}次\")\n        break\n    elif n < answer:\n        print(\"太小了！\")\n    else:\n        print(\"太大了！\")",
                        "steps": ["分析代码逻辑", "运行游戏", "修改难度范围"],
                        "expected_output": "猜中数字并显示次数"
                    }
                ]
            },
            {
                "step": 3,
                "title": "函数与模块",
                "description": "定义函数、参数传递、返回值、模块导入、包的概念、常用标准库。",
                "duration_estimate": "4-6天",
                "key_concepts": ["def", "参数", "return", "import", "os", "sys", "math"],
                "resources": ["Python模块文档 https://docs.python.org/zh-cn/3/py-modindex.html"],
                "examples": [
                    {
                        "title": "斐波那契函数",
                        "difficulty": "medium",
                        "code": "def fib(n):\n    a, b = 0, 1\n    result = []\n    for _ in range(n):\n        a, b = b, a + b\n        result.append(a)\n    return result\n\nprint(fib(10))",
                        "steps": ["理解函数定义", "理解多变量赋值", "修改参数看输出变化"],
                        "expected_output": "[1, 1, 2, 3, 5, 8, 13, 21, 34, 55]"
                    }
                ]
            },
            {
                "step": 4,
                "title": "面向对象编程",
                "description": "类和对象、属性和方法、继承、多态、封装，__init__等魔术方法。",
                "duration_estimate": "5-7天",
                "key_concepts": ["class", "self", "__init__", "继承", "方法重写"],
                "resources": ["OOP教程 https://www.runoob.com/python3/python3-class.html"],
                "examples": [
                    {
                        "title": "学生管理类",
                        "difficulty": "medium",
                        "code": "class Student:\n    def __init__(self, name, score):\n        self.name = name\n        self.score = score\n    def info(self):\n        return f\"{self.name}: {self.score}分\"\n    def grade(self):\n        if self.score >= 90: return \"A\"\n        elif self.score >= 60: return \"B\"\n        else: return \"C\"\n\ns = Student(\"小明\", 85)\nprint(s.info(), s.grade())",
                        "steps": ["理解构造函数", "创建多个学生对象", "扩展增加学号属性"],
                        "expected_output": "小明: 85分 B"
                    }
                ]
            },
            {
                "step": 5,
                "title": "文件处理与异常",
                "description": "读写文本/CSV/JSON文件，try/except异常处理，with上下文管理器。",
                "duration_estimate": "4-5天",
                "key_concepts": ["open()", "read/write", "with", "try/except", "json模块"],
                "resources": ["文件I/O文档 https://docs.python.org/zh-cn/3/tutorial/inputoutput.html"],
                "examples": [
                    {
                        "title": "TODO记事本",
                        "difficulty": "medium",
                        "code": "import json, os\nFILE = \"todo.json\"\n\ndef load():\n    if os.path.exists(FILE):\n        with open(FILE) as f:\n            return json.load(f)\n    return []\n\ndef save(todos):\n    with open(FILE, \"w\") as f:\n        json.dump(todos, f, ensure_ascii=False, indent=2)\n\ndef main():\n    todos = load()\n    while True:\n        print(\"\\n1.查看 2.添加 3.完成 4.退出\")\n        c = input(\"选择: \")\n        if c == \"1\":\n            [print(f\"[{i+1}] {'[✓]' if t['done'] else '[ ]'} {t['text']}\") for i,t in enumerate(todos)]\n        elif c == \"2\":\n            t = input(\"待办: \")\n            todos.append({\"text\": t, \"done\": False})\n            save(todos)\n        elif c == \"3\":\n            i = int(input(\"完成序号: \")) - 1\n            if 0 <= i < len(todos):\n                todos[i][\"done\"] = True\n                save(todos)\n        elif c == \"4\":\n            break\n\nmain()",
                        "steps": ["运行程序", "添加几个待办", "关闭重开确认数据持久化"],
                        "expected_output": "TODO列表持久保存到JSON文件"
                    }
                ]
            }
        ],
        "practice_projects": [
            {
                "title": "命令行记账程序",
                "difficulty": "medium",
                "description": "使用文件存储收支记录，支持添加、查询、统计月支出。涵盖I/O+字典+循环综合应用。",
                "hints": ["用CSV或JSON存储", "按日期索引", "用列表推导式统计"]
            },
            {
                "title": "英汉词典小程序",
                "difficulty": "hard",
                "description": "从本地词库文件读取单词，支持查词、背单词、测验模式。使用随机抽取功能。",
                "hints": ["构建Dict结构", "random.choice抽题", "统计正确率"]
            }
        ],
        "assessment": [
            {"q": "Python如何定义函数？", "a": "使用 def 关键字，如 def my_func(x): return x+1"},
            {"q": "list和tuple的区别？", "a": "list可变用[]，tuple不可变用()"},
            {"q": "解释__init__方法？", "a": "类的构造函数，创建对象时自动调用初始化属性"}
        ]
    },
    "爬虫": {
        "prerequisites": ["Python基础", "了解HTML/CSS"],
        "duration": "3-6周",
        "steps": [
            {
                "step": 1,
                "title": "HTTP基础与requests库",
                "description": "理解HTTP请求方法、状态码、Headers，使用requests发送GET/POST请求。",
                "duration_estimate": "3-5天",
                "key_concepts": ["HTTP", "GET", "POST", "Headers", "Cookie", "Session"],
                "resources": ["requests文档 https://requests.readthedocs.io/zh_CN/latest/"],
                "examples": [
                    {
                        "title": "抓取网页内容",
                        "difficulty": "easy",
                        "code": "import requests\nurl = \"https://www.example.com\"\nheaders = {\"User-Agent\": \"Mozilla/5.0\"}\nr = requests.get(url, headers=headers)\nprint(r.status_code)\nprint(r.text[:500])",
                        "steps": ["安装 requests (pip install requests)", "修改URL测试", "添加超时参数"],
                        "expected_output": "200 + HTML前500字符"
                    }
                ]
            },
            {
                "step": 2,
                "title": "HTML解析 BeautifulSoup",
                "description": "使用BeautifulSoup解析HTML，提取标签、属性、文本，CSS选择器。",
                "duration_estimate": "4-6天",
                "key_concepts": ["BeautifulSoup", "find/find_all", "CSS选择器", ".text", ".get(attr)"],
                "resources": ["BS4文档 https://www.crummy.com/software/BeautifulSoup/bs4/doc.zh/"],
                "examples": [
                    {
                        "title": "抓取文章标题列表",
                        "difficulty": "medium",
                        "code": "import requests\nfrom bs4 import BeautifulSoup\nurl = \"https://news.ycombinator.com/\"\nr = requests.get(url, headers={\"User-Agent\": \"Mozilla/5.0\"})\nsoup = BeautifulSoup(r.text, \"html.parser\")\nfor link in soup.select(\".titleline a\")[:10]:\n    print(link.text, \"->\", link[\"href\"])",
                        "steps": ["安装 beautifulsoup4", "理解CSS选择器", "换其他网站测试"],
                        "expected_output": "Hacker News 前10条标题+链接"
                    }
                ]
            },
            {
                "step": 3,
                "title": "数据存储 (CSV/JSON/SQLite)",
                "description": "将爬取数据持久化存储到CSV、JSON、SQLite数据库，便于后续分析。",
                "duration_estimate": "3-4天",
                "key_concepts": ["csv", "json.dump", "sqlite3", "CREATE TABLE", "INSERT"],
                "resources": ["sqlite3文档 https://docs.python.org/zh-cn/3/library/sqlite3.html"],
                "examples": [
                    {
                        "title": "保存到SQLite",
                        "difficulty": "medium",
                        "code": "import sqlite3\nconn = sqlite3.connect(\"books.db\")\nc = conn.cursor()\nc.execute(\"\"\"CREATE TABLE IF NOT EXISTS books\n    (id INTEGER PRIMARY KEY, title TEXT, author TEXT)\"\"\")\nc.execute(\"INSERT INTO books VALUES (NULL, ?, ?)\", (\"Python入门\", \"Eric\"))\nconn.commit()\nfor row in c.execute(\"SELECT * FROM books\"):\n    print(row)\nconn.close()",
                        "steps": ["运行代码建表", "插入多条数据", "查询筛选结果"],
                        "expected_output": "显示插入的书籍记录"
                    }
                ]
            },
            {
                "step": 4,
                "title": "Selenium动态网页",
                "description": "使用Selenium+ChromeDriver爬取JS渲染的动态页面，处理滚动、点击等交互。",
                "duration_estimate": "5-7天",
                "key_concepts": ["Selenium", "WebDriver", "find_element", "click()", "execute_script"],
                "resources": ["Selenium文档 https://www.selenium.dev/zh-cn/documentation/"],
                "examples": [
                    {
                        "title": "模拟搜索",
                        "difficulty": "medium",
                        "code": "from selenium import webdriver\nfrom selenium.webdriver.common.by import By\nimport time\n\ndriver = webdriver.Chrome()\ntry:\n    driver.get(\"https://www.bing.com\")\n    search_box = driver.find_element(By.NAME, \"q\")\n    search_box.send_keys(\"Python爬虫\")\n    search_box.submit()\n    time.sleep(2)\n    for r in driver.find_elements(By.CSS_SELECTOR, \"li.b_algo h2\")[:5]:\n        print(r.text)\nfinally:\n    driver.quit()",
                        "steps": ["安装 selenium", "下载ChromeDriver", "观察浏览器自动化"],
                        "expected_output": "Bing搜索Python爬虫的前5条结果标题"
                    }
                ]
            }
        ],
        "practice_projects": [
            {
                "title": "豆瓣电影TOP250爬虫",
                "difficulty": "medium",
                "description": "爬取豆瓣电影TOP250所有电影的名称、评分、评价人数、链接，保存到CSV。",
                "hints": ["分析分页URL规律", "观察页面结构找选择器", "处理反爬Headers"]
            },
            {
                "title": "天气信息定时推送",
                "difficulty": "hard",
                "description": "爬取指定城市天气，每天早上自动通过邮件发送。使用schedule库定时。",
                "hints": ["用wttr.in或天气API", "smtplib发邮件", "schedule.every().day"]
            }
        ],
        "assessment": [
            {"q": "HTTP GET与POST区别？", "a": "GET参数在URL、用于查询；POST参数在body、用于提交数据"},
            {"q": "BeautifulSoup如何找class为title的div？", "a": "soup.find('div', class_='title') 或 soup.select('div.title')"},
            {"q": "为什么要设置User-Agent？", "a": "模拟浏览器，避免被服务器识别为爬虫拒绝访问"}
        ]
    },
    "机器学习": {
        "prerequisites": ["Python基础", "线性代数基础", "概率论基础"],
        "duration": "8-16周",
        "steps": [
            {
                "step": 1,
                "title": "NumPy与Pandas数据处理",
                "description": "科学计算基础包NumPy数组操作，数据分析神器Pandas的DataFrame操作。",
                "duration_estimate": "1-2周",
                "key_concepts": ["ndarray", "向量化运算", "DataFrame", "groupby", "merge"],
                "resources": ["NumPy中文文档 https://www.numpy.org.cn/"],
                "examples": [
                    {
                        "title": "Pandas分析CSV",
                        "difficulty": "medium",
                        "code": "import pandas as pd\nimport numpy as np\n\ndata = pd.DataFrame({\n    'name': ['A','B','C','D','E'],\n    'score': [85, 72, 90, 65, 78],\n    'class': ['1班','2班','1班','2班','1班']\n})\nprint(\"平均分:\", data['score'].mean())\nprint(\"\\n按班分组统计:\")\nprint(data.groupby('class')['score'].agg(['mean', 'max', 'min']))",
                        "steps": ["安装 pandas numpy", "查看输出", "扩展添加更多统计指标"],
                        "expected_output": "显示分数统计和分组结果"
                    }
                ]
            },
            {
                "step": 2,
                "title": "Matplotlib数据可视化",
                "description": "折线图、柱状图、散点图、直方图、热力图、箱线图等常用统计图表。",
                "duration_estimate": "3-5天",
                "key_concepts": ["plt.plot", "plt.bar", "plt.scatter", "plt.hist", "seaborn"],
                "resources": ["Matplotlib教程 https://www.runoob.com/w3cnote/matplotlib-tutorial.html"],
                "examples": [
                    {
                        "title": "可视化鸢尾花数据",
                        "difficulty": "medium",
                        "code": "import matplotlib.pyplot as plt\nfrom sklearn.datasets import load_iris\niris = load_iris()\nX = iris.data\ny = iris.target\nplt.figure(figsize=(10,4))\nplt.subplot(121)\nplt.scatter(X[:,0], X[:,1], c=y, cmap='viridis')\nplt.xlabel('花萼长度'); plt.ylabel('花萼宽度')\nplt.subplot(122)\nplt.scatter(X[:,2], X[:,3], c=y, cmap='viridis')\nplt.xlabel('花瓣长度'); plt.ylabel('花瓣宽度')\nplt.colorbar(label='类别')\nplt.tight_layout()\nplt.show()",
                        "steps": ["安装 matplotlib scikit-learn", "运行弹出图表窗口", "调整参数观察变化"],
                        "expected_output": "两张散点图对比花萼与花瓣分布"
                    }
                ]
            },
            {
                "step": 3,
                "title": "scikit-learn经典算法",
                "description": "线性回归、逻辑回归、决策树、随机森林、SVM、KNN、KMeans聚类等。",
                "duration_estimate": "2-3周",
                "key_concepts": ["fit/predict", "train_test_split", "accuracy", "混淆矩阵"],
                "resources": ["sklearn中文文档 https://sklearn.apachecn.org/"],
                "examples": [
                    {
                        "title": "鸢尾花分类",
                        "difficulty": "medium",
                        "code": "from sklearn.datasets import load_iris\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.ensemble import RandomForestClassifier\nfrom sklearn.metrics import accuracy_score, classification_report\n\niris = load_iris()\nX_train, X_test, y_train, y_test = train_test_split(\n    iris.data, iris.target, test_size=0.2, random_state=42)\nmodel = RandomForestClassifier(n_estimators=100, random_state=42)\nmodel.fit(X_train, y_train)\ny_pred = model.predict(X_test)\nprint(f\"准确率: {accuracy_score(y_test, y_pred):.2%}\")\nprint(\"\\n分类报告:\")\nprint(classification_report(y_test, y_pred, target_names=iris.target_names))",
                        "steps": ["理解训练/测试集划分", "运行查看准确率", "换其他模型对比"],
                        "expected_output": "约97-100%准确率+详细分类报告"
                    }
                ]
            },
            {
                "step": 4,
                "title": "深度学习与PyTorch入门",
                "description": "神经网络基础，PyTorch张量操作、自动求导、构建和训练CNN/MNIST分类器。",
                "duration_estimate": "3-4周",
                "key_concepts": ["Tensor", "Autograd", "nn.Module", "SGD/Adam", "反向传播"],
                "resources": ["PyTorch教程 https://pytorch.org/tutorials/"],
                "examples": [
                    {
                        "title": "手写数字识别",
                        "difficulty": "hard",
                        "code": "import torch\nimport torch.nn as nn\nfrom torch.utils.data import DataLoader\nfrom torchvision import datasets, transforms\n\ntransform = transforms.ToTensor()\ntrain = datasets.MNIST('./data', train=True, download=True, transform=transform)\ntest = datasets.MNIST('./data', train=False, download=True, transform=transform)\n\ntrain_loader = DataLoader(train, batch_size=64, shuffle=True)\n\nmodel = nn.Sequential(\n    nn.Flatten(),\n    nn.Linear(28*28, 256), nn.ReLU(),\n    nn.Linear(256, 10)\n)\ncriterion = nn.CrossEntropyLoss()\noptimizer = torch.optim.Adam(model.parameters(), lr=1e-3)\n\nfor epoch in range(3):\n    for x, y in train_loader:\n        optimizer.zero_grad()\n        loss = criterion(model(x), y)\n        loss.backward()\n        optimizer.step()\n    print(f\"Epoch {epoch+1} loss={loss.item():.4f}\")\nprint(\"训练完成！\")",
                        "steps": ["安装 torch torchvision", "观察每轮loss下降", "运行测试集评估"],
                        "expected_output": "3个epoch后loss下降到0.1以下，测试集准确率>97%"
                    }
                ]
            }
        ],
        "practice_projects": [
            {
                "title": "房价预测模型",
                "difficulty": "medium",
                "description": "Kaggle房价竞赛数据，用Pandas做特征工程，用XGBoost/LightGBM建模预测。",
                "hints": ["处理缺失值", "类别特征One-Hot编码", "交叉验证调参"]
            },
            {
                "title": "垃圾分类图像识别",
                "difficulty": "hard",
                "description": "ResNet18预训练模型迁移学习，训练自己的4/6类垃圾图片分类器。",
                "hints": ["torchvision.models", "Data Augmentation", "保存模型供推理"]
            }
        ],
        "assessment": [
            {"q": "监督学习vs无监督学习？", "a": "监督有标签(分类/回归)；无监督无标签(聚类/降维)"},
            {"q": "过拟合如何解决？", "a": "增加数据、正则化(L1/L2/Dropout)、早停、简化模型"},
            {"q": "梯度下降原理？", "a": "沿损失函数负梯度方向迭代更新参数，使loss最小化"}
        ]
    }
}


class LearningAssistant:
    def __init__(self, data_path: str = "G:/PycharmProjects/smart_crawler/data"):
        self.data_path = data_path
        os.makedirs(data_path, exist_ok=True)
        self.history_file = os.path.join(data_path, "learning_history.json")
        self.user_progress_file = os.path.join(data_path, "user_progress.json")
        self.history: List[Dict] = self._load(self.history_file)
        self.user_progress: Dict = self._load(self.user_progress_file)

    def _load(self, path: str) -> Any:
        try:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {} if path.endswith("progress.json") else []

    def _save(self, obj: Any, path: str):
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(obj, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _match_skill(self, query: str) -> Optional[str]:
        q = query.lower().strip()
        for skill in SKILL_KNOWLEDGE_BASE:
            if skill in q or q in skill:
                return skill
        for skill, info in SKILL_KNOWLEDGE_BASE.items():
            steps_text = " ".join(s["title"] + " " + s["description"] for s in info.get("steps", []))
            all_text = (skill + " " + steps_text).lower()
            if any(w in all_text for w in q.split() if len(w) > 1):
                return skill
        return None

    async def generate_learning_path(self, skill: str, 
                                     level: str = "beginner") -> Dict:
        matched = self._match_skill(skill)
        
        if matched:
            info = SKILL_KNOWLEDGE_BASE[matched]
            result = {
                "success": True,
                "matched_skill": matched,
                "query": skill,
                "level": level,
                "prerequisites": info.get("prerequisites", []),
                "total_duration": info.get("duration", ""),
                "steps": info.get("steps", []),
                "practice_projects": info.get("practice_projects", []),
                "further_reading": [
                    f"B站搜索教程: https://search.bilibili.com/all?keyword={matched}",
                    f"Coursera课程: https://www.coursera.org/search?query={matched}",
                    f"知乎专栏: https://www.zhihu.com/search?q={matched}"
                ],
                "assessment": info.get("assessment", []),
                "source": "curated_knowledge_base"
            }
        else:
            result = {
                "success": True,
                "matched_skill": skill,
                "query": skill,
                "level": level,
                "prerequisites": ["根据自身背景确定"],
                "total_duration": "根据学习强度决定",
                "steps": [
                    {
                        "step": 1,
                        "title": f"了解{skill}基础概念",
                        "description": f"通过搜索了解{skill}是什么、能做什么、应用场景，建立整体认知。",
                        "resources": [f"百度百科 https://baike.baidu.com/item/{skill}"]
                    },
                    {
                        "step": 2,
                        "title": f"系统学习{skill}核心知识",
                        "description": "通过视频课程或官方文档，按顺序掌握核心知识点。",
                        "resources": [
                            f"B站搜索 https://search.bilibili.com/all?keyword={skill}",
                            f"Coursera https://www.coursera.org/search?query={skill}"
                        ]
                    },
                    {
                        "step": 3,
                        "title": "动手实践项目",
                        "description": "理论结合实践，完成2-3个小项目巩固所学。",
                    },
                    {
                        "step": 4,
                        "title": "深入进阶与社区交流",
                        "description": f"加入{skill}开源社区，阅读源码，参与讨论。",
                    }
                ],
                "practice_projects": [
                    {"title": f"一个简单的{skill}入门项目", "difficulty": "medium",
                     "description": "从GitHub搜索awesome-xxx列表找到推荐项目",
                     "hints": [f"https://github.com/sindresorhus/awesome"]}
                ],
                "further_reading": [
                    f"GitHub搜索: https://github.com/search?q={skill}",
                    f"知乎讨论: https://www.zhihu.com/search?q={skill}"
                ],
                "source": "generic_template"
            }
        
        self.history.append({
            "query": skill,
            "matched": matched,
            "timestamp": datetime.now().isoformat()
        })
        self._save(self.history, self.history_file)
        
        return result

    async def get_practice_examples(self, skill: str, 
                                    difficulty: str = "all") -> Dict:
        matched = self._match_skill(skill)
        examples = []
        
        if matched:
            info = SKILL_KNOWLEDGE_BASE[matched]
            for step in info.get("steps", []):
                for ex in step.get("examples", []):
                    if difficulty == "all" or ex.get("difficulty") == difficulty:
                        examples.append(ex)
        
        return {
            "success": True,
            "found": True,
            "skill": skill,
            "matched": matched,
            "difficulty": difficulty,
            "total": len(examples),
            "examples": examples
        }

    async def get_knowledge_summary(self, topic: str) -> Dict:
        matched = self._match_skill(topic)
        if not matched:
            return {
                "success": True,
                "topic": topic,
                "matched": None,
                "summary": f"关于 {topic} 的学习资源搜索链接",
                "resources": [
                    f"百度搜索 https://www.baidu.com/s?wd={topic}",
                    f"B站教程 https://search.bilibili.com/all?keyword={topic}",
                    f"GitHub https://github.com/search?q={topic}"
                ]
            }
        
        info = SKILL_KNOWLEDGE_BASE[matched]
        concepts = []
        for step in info.get("steps", []):
            concepts.extend(step.get("key_concepts", []))
        
        return {
            "success": True,
            "topic": topic,
            "matched": matched,
            "summary": f"{matched}是重要技术领域，学习周期约{info.get('duration')}。",
            "prerequisites": info.get("prerequisites", []),
            "key_concepts": list(set(concepts))[:30],
            "steps_count": len(info.get("steps", [])),
            "projects_count": len(info.get("practice_projects", []))
        }

    def update_progress(self, skill: str, step: int, completed: bool = True) -> Dict:
        if skill not in self.user_progress:
            self.user_progress[skill] = {"completed_steps": []}
        if completed:
            if step not in self.user_progress[skill]["completed_steps"]:
                self.user_progress[skill]["completed_steps"].append(step)
        else:
            if step in self.user_progress[skill]["completed_steps"]:
                self.user_progress[skill]["completed_steps"].remove(step)
        self._save(self.user_progress, self.user_progress_file)
        return {"skill": skill, "completed": self.user_progress[skill]["completed_steps"]}

    def get_status(self) -> Dict:
        return {
            "available": True,
            "history_count": len(self.history),
            "skills_in_kb": list(SKILL_KNOWLEDGE_BASE.keys()),
            "progress_count": len(self.user_progress)
        }

    def get_all_available_skills(self) -> Dict:
        skills = []
        for k, v in SKILL_KNOWLEDGE_BASE.items():
            skills.append({
                "name": k,
                "duration": v.get("duration", ""),
                "prerequisites": v.get("prerequisites", []),
                "steps_count": len(v.get("steps", [])),
                "projects_count": len(v.get("practice_projects", []))
            })
        return {"total": len(skills), "skills": skills}

    def get_skill_info(self, skill_name: str) -> Dict:
        matched = self._match_skill(skill_name)
        if not matched:
            return {"found": False, "skill": skill_name, "note": f"未内置{skill_name}详细资料，已返回通用模板"}
        info = SKILL_KNOWLEDGE_BASE[matched]
        concepts = []
        for s in info.get("steps", []):
            concepts.extend(s.get("key_concepts", []))
        return {
            "found": True,
            "skill": matched,
            "query": skill_name,
            "prerequisites": info.get("prerequisites", []),
            "duration": info.get("duration", ""),
            "core_concepts": list(set(concepts)),
            "steps": info.get("steps", []),
            "assessment": info.get("assessment", [])
        }

    def get_learning_plan(self, skill: str, level: str = "beginner", 
                          hours_per_day: int = 2) -> Dict:
        matched = self._match_skill(skill)
        if not matched:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                r = loop.run_until_complete(self.generate_learning_path(skill, level))
            finally:
                loop.close()
            r["found"] = True
            r["hours_per_day"] = hours_per_day
            return r
        info = SKILL_KNOWLEDGE_BASE[matched]
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            r = loop.run_until_complete(self.generate_learning_path(skill, level))
        finally:
            loop.close()
        r["found"] = True
        r["hours_per_day"] = hours_per_day
        return r

    def get_knowledge_graph(self, skill_name: str) -> Dict:
        matched = self._match_skill(skill_name)
        if not matched:
            return {"found": False, "skill": skill_name}
        info = SKILL_KNOWLEDGE_BASE[matched]
        nodes = [{"id": "root", "label": matched, "group": "core"}]
        edges = []
        for idx, step in enumerate(info.get("steps", [])):
            step_id = f"step_{idx}"
            nodes.append({"id": step_id, "label": step.get("title", f"Step{idx+1}"), "group": "step"})
            edges.append({"from": "root", "to": step_id})
            for cidx, concept in enumerate(step.get("key_concepts", [])[:6]):
                cid = f"c_{idx}_{cidx}"
                nodes.append({"id": cid, "label": concept, "group": "concept"})
                edges.append({"from": step_id, "to": cid})
        return {"found": True, "skill": matched, "nodes": nodes, "edges": edges}
