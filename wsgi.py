# -*- coding: utf-8 -*-
"""
PythonAnywhere WSGI入口文件
"""
import sys
import os

# 添加项目路径
project_home = '/home/你的用户名/一生一卷系统'
if project_home not in sys.path:
    sys.path.insert(0, project_home)
    sys.path.insert(0, os.path.join(project_home, 'app'))

# 导入Flask应用
from run import app as application

# 设置环境变量
os.environ['FLASK_ENV'] = 'production'
