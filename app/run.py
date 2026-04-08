# -*- coding: utf-8 -*-
"""
一生一卷系统启动文件
"""
import os
import sys

# 添加项目根目录到路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from app import create_app

app = create_app(os.environ.get('FLASK_ENV', 'development'))

if __name__ == '__main__':
    print("=" * 60)
    print("一生一卷系统 - 高中英语AI个性化测评平台")
    print("=" * 60)
    print("访问地址: http://localhost:5000")
    print("功能模块:")
    print("  - 题库管理: http://localhost:5000/question-bank")
    print("  - 学生画像: http://localhost:5000/student-profile")
    print("  - 试卷生成: http://localhost:5000/paper-generate")
    print("  - 分析评估: http://localhost:5000/paper-analysis")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
