# -*- coding: utf-8 -*-
"""
修复HTML文件中的路由链接，改为静态文件链接
"""
import os
import re

# 模板目录
template_dir = r'c:\Users\41065\Desktop\智慧教育\一生一卷系统\app\templates'

# 路由映射
route_mapping = {
    '/question-bank': 'question_bank.html',
    '/student-profile': 'student_profile.html',
    '/paper-generate': 'paper_generate.html',
    '/paper-analysis': 'paper_analysis.html',
    'href="/"': 'href="index.html"',
    'href=\'/\'': 'href=\'index.html\'',
}

# 遍历所有HTML文件
for filename in os.listdir(template_dir):
    if filename.endswith('.html'):
        filepath = os.path.join(template_dir, filename)
        
        # 读取文件
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 替换路由
        original_content = content
        for route, static_file in route_mapping.items():
            content = content.replace(route, static_file)
        
        # 如果有修改，保存文件
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f'已修复: {filename}')
        else:
            print(f'无需修改: {filename}')

print('\n所有文件处理完成！')
