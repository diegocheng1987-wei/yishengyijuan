# -*- coding: utf-8 -*-
"""
腾讯云Web函数入口
"""
import os
import sys

# 添加父目录到路径
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from app import create_app

# 创建Flask应用
app = create_app('production')

# Web函数入口
def main_handler(event, context):
    """
    腾讯云Web函数入口
    Web函数会直接调用Flask应用
    """
    return app(event, context)
