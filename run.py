# -*- coding: utf-8 -*-
"""
一生一卷系统启动文件
"""
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'))

from app import create_app

app = create_app(os.environ.get('FLASK_ENV', 'development'))

# 打印所有注册的路由（调试用）
print("\n" + "="*60)
print("注册的路由:")
for rule in app.url_map.iter_rules():
    print(f"  {rule.methods} {rule.rule} -> {rule.endpoint}")
print("="*60 + "\n")

if __name__ == '__main__':
    # 获取端口号(Railway会设置PORT环境变量)
    port = int(os.environ.get('PORT', 5000))
    
    print("=" * 60)
    print("一生一卷系统 - 高中英语AI个性化测评平台")
    print("=" * 60)
    print(f"访问地址: http://localhost:{port}")
    print("功能模块:")
    print(f"  - 题库管理: http://localhost:{port}/question-bank")
    print(f"  - 学生画像: http://localhost:{port}/student-profile")
    print(f"  - 试卷生成: http://localhost:{port}/paper-generate")
    print(f"  - 分析评估: http://localhost:{port}/paper-analysis")
    print("=" * 60)
    
    # 生产环境不开启debug模式
    debug = os.environ.get('FLASK_ENV', 'development') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
