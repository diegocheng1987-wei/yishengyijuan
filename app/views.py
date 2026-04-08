# -*- coding: utf-8 -*-
"""
主页视图路由
"""
from flask import Blueprint, render_template, send_from_directory
import os

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """主页"""
    return render_template('index.html')


@main_bp.route('/test')
def test():
    """测试路由"""
    return 'Test route works!'


@main_bp.route('/question-bank')
def question_bank():
    """题库管理页面"""
    try:
        return render_template('question_bank.html')
    except Exception as e:
        return f'Error: {str(e)}', 500


@main_bp.route('/student-profile')
def student_profile():
    """学生画像页面"""
    try:
        return render_template('student_profile.html')
    except Exception as e:
        return f'Error: {str(e)}', 500


@main_bp.route('/paper-generate')
def paper_generate():
    """试卷生成页面"""
    try:
        return render_template('paper_generate.html')
    except Exception as e:
        return f'Error: {str(e)}', 500


@main_bp.route('/paper-analysis')
def paper_analysis():
    """试卷分析页面"""
    try:
        return render_template('paper_analysis.html')
    except Exception as e:
        return f'Error: {str(e)}', 500


@main_bp.route('/uploads/<filename>')
def uploaded_file(filename):
    """获取上传文件"""
    from flask import current_app
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)
