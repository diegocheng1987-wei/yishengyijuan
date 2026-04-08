# -*- coding: utf-8 -*-
"""
初始化服务 - 初始化知识点体系
"""
from app import db
from app.models import KnowledgePoint


def init_knowledge_points():
    """初始化高中英语知识点体系"""
    # 检查是否已初始化
    if KnowledgePoint.query.count() > 0:
        return
    
    knowledge_tree = [
        {
            'name': '听力理解',
            'children': [
                {'name': '主旨大意'},
                {'name': '细节理解'},
                {'name': '推理判断'},
                {'name': '观点态度'}
            ]
        },
        {
            'name': '阅读理解',
            'children': [
                {'name': '主旨要义'},
                {'name': '细节理解'},
                {'name': '推理判断'},
                {'name': '词义猜测'},
                {'name': '文章结构'}
            ]
        },
        {
            'name': '语言知识运用',
            'children': [
                {
                    'name': '词汇知识',
                    'children': [
                        {'name': '词义辨析'},
                        {'name': '词形变化'},
                        {'name': '固定搭配'}
                    ]
                },
                {
                    'name': '语法知识',
                    'children': [
                        {'name': '时态语态'},
                        {'name': '定语从句'},
                        {'name': '名词性从句'},
                        {'name': '状语从句'},
                        {'name': '非谓语动词'},
                        {'name': '特殊句式'}
                    ]
                },
                {'name': '语篇衔接'}
            ]
        },
        {
            'name': '书面表达',
            'children': [
                {
                    'name': '应用文写作',
                    'children': [
                        {'name': '书信类'},
                        {'name': '通知类'},
                        {'name': '发言稿类'}
                    ]
                },
                {'name': '读后续写'},
                {'name': '概要写作'}
            ]
        }
    ]
    
    def create_knowledge_nodes(nodes, parent_id=None, level=1):
        for node in nodes:
            kp = KnowledgePoint(
                name=node['name'],
                parent_id=parent_id,
                level=level
            )
            db.session.add(kp)
            db.session.commit()  # 直接提交获取ID
            
            if 'children' in node:
                create_knowledge_nodes(node['children'], kp.id, level + 1)
    
    create_knowledge_nodes(knowledge_tree)
    db.session.commit()
    print("知识点体系初始化完成")
