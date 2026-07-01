@echo off
chcp 65001 >nul
"G:\Programs\Python\Python312\python.exe" -c "import sys; open(r'G:\PycharmProjects\smart_crawler\_pyver.txt','w',encoding='utf-8').write(sys.version+'\n'+sys.executable+'\n')"
echo OK written
type G:\PycharmProjects\smart_crawler\_pyver.txt
