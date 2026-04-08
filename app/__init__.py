# -*- coding: utf-8 -*-
"""
Flask应用程序初始化
"""
from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os

db = SQLAlchemy()


def create_app(config_name='default'):
    """创建Flask应用"""
    # 获取app模块所在目录
    app_dir = os.path.dirname(os.path.abspath(__file__))
    template_dir = os.path.join(app_dir, 'templates')
    static_dir = os.path.join(app_dir, 'static')
    
    app = Flask(__name__,
                template_folder=template_dir,
                static_folder=static_dir)
    
    # 加载配置
    from app.config import config
    app.config.from_object(config[config_name])
    
    # 确保数据目录存在
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    
    # 确保上传目录存在
    upload_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    # 初始化扩展
    CORS(app)
    db.init_app(app)
    
    # 注册蓝图
    from app.api.question_api import question_bp
    from app.api.student_api import student_bp
    from app.api.paper_api import paper_bp
    from app.api.analysis_api import analysis_bp
    
    app.register_blueprint(question_bp, url_prefix='/api/questions')
    app.register_blueprint(student_bp, url_prefix='/api/students')
    app.register_blueprint(paper_bp, url_prefix='/api/papers')
    app.register_blueprint(analysis_bp, url_prefix='/api/analysis')
    
    # 注册主页路由
    from app.views import main_bp
    app.register_blueprint(main_bp)
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
        # 初始化知识点
        from app.services.init_service import init_knowledge_points
        init_knowledge_points()
    
    return app
