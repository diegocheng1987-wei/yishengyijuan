# -*- coding: utf-8 -*-
"""
系统配置文件
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    """基础配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'yishengyijuan-secret-key-2024'
    
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'data', 'yishengyijuan.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 文件上传配置
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    
    # 题库配置
    QUESTION_BANK_PATH = os.path.join(BASE_DIR, '..', '题库')
    STUDENT_DATA_PATH = os.path.join(BASE_DIR, '..', '学生画像库')
    
    # 难度等级
    DIFFICULTY_LEVELS = {
        1: '基础',
        2: '中等',
        3: '较难',
        4: '困难'
    }
    
    # 题型配置
    QUESTION_TYPES = {
        'listening': '听力理解',
        'reading': '阅读理解',
        'cloze': '完形填空',
        'grammar': '语法填空',
        'writing': '书面表达'
    }
    
    # 试卷配置
    PAPER_CONFIG = {
        'listening': {'count': 20, 'score_per_question': 1.5, 'total': 30},
        'reading': {'count': 20, 'score_per_question': 2.5, 'total': 50},
        'cloze': {'count': 15, 'score_per_question': 1, 'total': 15},
        'grammar': {'count': 10, 'score_per_question': 1.5, 'total': 15},
        'writing': {'count': 2, 'score_per_question': 20, 'total': 40}
    }


class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
