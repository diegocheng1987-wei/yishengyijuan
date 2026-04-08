# -*- coding: utf-8 -*-
"""
PythonAnywhere WSGI入口文件 - 修正版
"""
import sys
import os

# ============================================
# 重要: 将下面的 'your_username' 替换为你的PythonAnywhere用户名
# ============================================
USERNAME = 'your_username'  # 替换这里!

# 设置项目路径
project_home = f'/home/{USERNAME}/一生一卷系统'
app_home = os.path.join(project_home, 'app')

# 添加到系统路径
if project_home not in sys.path:
    sys.path.insert(0, project_home)
if app_home not in sys.path:
    sys.path.insert(0, app_home)

# 设置工作目录
os.chdir(app_home)

# 导入Flask应用
from run import app as application

# 设置环境变量
os.environ['FLASK_ENV'] = 'production'

# 调试信息(部署成功后可删除)
print(f"Project home: {project_home}")
print(f"App home: {app_home}")
print(f"Current directory: {os.getcwd()}")
print(f"Templates folder: {os.path.join(app_home, 'templates')}")
print(f"Templates exists: {os.path.exists(os.path.join(app_home, 'templates'))}")
