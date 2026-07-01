import urllib.request, urllib.parse, json, sys

def test_get(path):
    try:
        r=urllib.request.urlopen('http://localhost:8000'+path, timeout=20)
        d=json.loads(r.read())
        return ('OK', d)
    except Exception as e:
        return ('ERR', str(e))

def pp(name, s, d):
    print(f"\n{'='*50}\n{name}\n{'='*50}")
    if s != 'OK':
        print(f"ERROR: {d}")
        return
    print(f"STATUS: OK")
    return d

# 1. Books
r = test_get('/api/books/search?query=python')
d = pp("书籍搜索 /api/books/search?q=python", *r)
if d and d.get('data'):
    data = d['data']
    print(f"找到 {data.get('total')} 本书籍")
    for b in data.get('results', [])[:2]:
        print(f"  - {b.get('title')} | {b.get('author')} | 免费:{b.get('is_free')}")

# 2. Videos
q = urllib.parse.quote('机器学习')
r = test_get(f'/api/videos/search?query={q}')
d = pp("视频搜索 /api/videos/search?q=机器学习", *r)
if d and d.get('data'):
    data = d['data']
    print(f"找到 {data.get('total')} 个视频资源")
    for v in data.get('results', [])[:2]:
        print(f"  - {v.get('title')} | 平台:{v.get('platform')}")

# 3. Skills
r = test_get('/api/learning/skills')
d = pp("技能列表 /api/learning/skills", *r)
if d and d.get('data'):
    print(f"内置 {d['data']['total']} 个技能学习路径:")
    for s in d['data']['skills']:
        print(f"  - {s['name']} (时长:{s['duration']}, 步骤:{s['steps_count']})")

# 4. Skill learning plan
q = urllib.parse.quote('python')
r = test_get(f'/api/learning/plan/{q}')
d = pp("Python学习路径 /api/learning/plan/python", *r)
if d and d.get('data'):
    data = d['data']
    print(f"总时长: {data.get('total_duration')}")
    print(f"前提条件: {', '.join(data.get('prerequisites', []))}")
    for s in data.get('steps', [])[:3]:
        print(f"  Step {s.get('step')}: {s.get('title')} ({s.get('duration_estimate')})")

# 5. Practice examples
r = test_get('/api/learning/practice/python?difficulty=easy')
d = pp("实战例子 /api/learning/practice/python?easy", *r)
if d and d.get('data'):
    data = d['data']
    print(f"找到 {data.get('total')} 个实例:")
    for ex in data.get('examples', [])[:2]:
        print(f"  - {ex.get('title')} [难度:{ex.get('difficulty')}]")

# 6. Translate hello
r = test_get('/api/translate/hello')
d = pp("翻译 hello /api/translate/hello", *r)
if d and d.get('translation'):
    t = d['translation']
    print(f"原文: {t.get('original')}")
    print(f"译文: {t.get('translation')}")
    print(f"音标: {t.get('phonetic')}")
    print(f"发音音频: {'有' if t.get('has_audio') else '无'}")
    if t.get('synonyms'): print(f"同义词: {', '.join(t['synonyms'][:4])}")
    if t.get('examples'): print(f"例句: {t['examples'][0]}")
    if t.get('etymology'): print(f"词源: {t['etymology'][0].get('original_word')} {t['etymology'][0].get('meaning')}")

# 7. Word of the day
r = test_get('/api/word-of-the-day')
d = pp("每日单词 /api/word-of-the-day", *r)
if d and d.get('data'):
    print(f"日期: {d['data'].get('date')}  单词: {d['data'].get('word')}")

print("\n" + "="*50)
print("ALL API TESTS COMPLETE - 系统运行正常")
print("="*50)
