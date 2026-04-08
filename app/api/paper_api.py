# -*- coding: utf-8 -*-
"""
试卷生成API
"""
from flask import Blueprint, request, current_app
from werkzeug.utils import secure_filename
from app.api import api_response, handle_errors
from app.models import GeneratedPaper, Student, Question
from app import db
import json
import os
import uuid
from datetime import datetime

paper_bp = Blueprint('papers', __name__)

ALLOWED_EXTENSIONS = {'docx', 'doc', 'pdf'}


def allowed_file(filename):
    """检查文件类型是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@paper_bp.route('/', methods=['GET'])
@handle_errors
def get_papers():
    """获取试卷列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    student_id = request.args.get('student_id', type=int)
    status = request.args.get('status')
    
    query = GeneratedPaper.query
    
    if student_id:
        query = query.filter(GeneratedPaper.student_id == student_id)
    if status:
        query = query.filter(GeneratedPaper.status == status)
    
    pagination = query.order_by(GeneratedPaper.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    papers = [p.to_dict() for p in pagination.items]
    
    return api_response({
        'papers': papers,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })


@paper_bp.route('/<int:paper_id>', methods=['GET'])
@handle_errors
def get_paper(paper_id):
    """获取试卷详情"""
    paper = GeneratedPaper.query.get_or_404(paper_id)
    return api_response(paper.to_dict())


@paper_bp.route('/generate', methods=['POST'])
@handle_errors
def generate_paper():
    """为指定学生生成个性化试卷"""
    data = request.get_json()
    student_id = data.get('student_id')
    
    if not student_id:
        return api_response(None, '请指定学生ID', 400)
    
    student = Student.query.get_or_404(student_id)
    
    # 获取生成配置
    config = data.get('config', {})
    target_difficulty = config.get('difficulty', 0.5)
    
    # 调用试卷生成服务
    from app.services.paper_service import generate_personalized_paper
    result = generate_personalized_paper(student, config)
    
    # 解包返回结果
    if isinstance(result, tuple):
        paper, paper_path, answer_path = result
        return api_response({
            'paper': paper.to_dict(),
            'paper_file': paper_path,
            'answer_file': answer_path
        }, '试卷生成成功', 201)
    else:
        return api_response(result.to_dict(), '试卷生成成功', 201)


@paper_bp.route('/batch-generate', methods=['POST'])
@handle_errors
def batch_generate():
    """批量生成试卷"""
    data = request.get_json()
    student_ids = data.get('student_ids', [])
    config = data.get('config', {})
    
    if not student_ids:
        return api_response(None, '请指定学生列表', 400)
    
    from app.services.paper_service import generate_personalized_paper
    papers = []
    paper_files = []
    
    for sid in student_ids:
        student = Student.query.get(sid)
        if student:
            result = generate_personalized_paper(student, config)
            if isinstance(result, tuple):
                paper, paper_path, answer_path = result
                papers.append(paper.to_dict())
                paper_files.append({
                    'student_name': student.name,
                    'paper_file': paper_path,
                    'answer_file': answer_path
                })
            else:
                papers.append(result.to_dict())
    
    return api_response({
        'papers': papers,
        'paper_files': paper_files,
        'count': len(papers)
    }, f'成功生成{len(papers)}份试卷')


@paper_bp.route('/<int:paper_id>/html', methods=['GET'])
@handle_errors
def get_paper_html(paper_id):
    """获取试卷HTML内容"""
    paper = GeneratedPaper.query.get_or_404(paper_id)
    return paper.html_content


@paper_bp.route('/<int:paper_id>/answer', methods=['GET'])
@handle_errors
def get_paper_answer(paper_id):
    """获取试卷答案"""
    paper = GeneratedPaper.query.get_or_404(paper_id)
    return paper.answer_content


@paper_bp.route('/<int:paper_id>/download', methods=['GET'])
@handle_errors
def download_paper(paper_id):
    """下载试卷"""
    from flask import make_response
    paper = GeneratedPaper.query.get_or_404(paper_id)
    
    response = make_response(paper.html_content)
    response.headers['Content-Type'] = 'text/html; charset=utf-8'
    response.headers['Content-Disposition'] = f'attachment; filename=paper_{paper_id}.html'
    
    return response


@paper_bp.route('/preview/<int:paper_id>', methods=['GET'])
@handle_errors
def preview_paper(paper_id):
    """预览试卷"""
    paper = GeneratedPaper.query.get_or_404(paper_id)
    
    # 返回完整的可预览HTML
    from app.services.paper_service import generate_paper_preview_html
    html = generate_paper_preview_html(paper)
    
    return html


@paper_bp.route('/upload', methods=['POST'])
@handle_errors
def upload_paper():
    """上传试卷文件进行评估"""
    if 'file' not in request.files:
        return api_response(None, '没有上传文件', 400)
    
    file = request.files['file']
    
    if file.filename == '':
        return api_response(None, '没有选择文件', 400)
    
    if not allowed_file(file.filename):
        return api_response(None, '不支持的文件类型，请上传 .docx, .doc 或 .pdf 文件', 400)
    
    # 保存文件
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_filename = f"{timestamp}_{uuid.uuid4().hex[:8]}_{filename}"
    
    upload_folder = current_app.config.get('UPLOAD_FOLDER', os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads'))
    os.makedirs(upload_folder, exist_ok=True)
    
    file_path = os.path.join(upload_folder, unique_filename)
    file.save(file_path)
    
    # 解析试卷内容
    questions = []
    paper_content = ""
    
    try:
        if filename.endswith('.docx') or filename.endswith('.doc'):
            # 解析Word文档
            from docx import Document
            doc = Document(file_path)
            
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text.strip())
            
            paper_content = '\n'.join(paragraphs)
            
            # 简单识别题型和题目数量
            type_keywords = {'听力': 'listening', '阅读': 'reading', '完形': 'cloze', '语法': 'grammar', '写作': 'writing', '书面表达': 'writing'}
            
            current_type = 'reading'
            for para in paragraphs:
                for keyword, q_type in type_keywords.items():
                    if keyword in para and len(para) < 30:
                        current_type = q_type
                        break
                
                # 简单判断是否为题目
                if para[0].isdigit() and '.' in para[:5]:
                    questions.append({
                        'content': para,
                        'type': current_type,
                        'difficulty': 2
                    })
        
        elif filename.endswith('.pdf'):
            # PDF解析（简化处理）
            paper_content = "PDF文件内容（需要进一步解析）"
        
    except Exception as e:
        # 解析失败也返回成功，后续可以手动评估
        paper_content = f"文件上传成功，但解析失败: {str(e)}"
    
    # 创建试卷记录
    paper = GeneratedPaper(
        paper_name=f"上传试卷_{filename}",
        student_id=None,
        target_difficulty=0.5,
        status='uploaded',
        questions=json.dumps(questions, ensure_ascii=False) if questions else None,
        html_content=f"<html><body><pre>{paper_content}</pre></body></html>"
    )
    
    db.session.add(paper)
    db.session.commit()
    
    return api_response({
        'paper_id': paper.id,
        'filename': filename,
        'file_path': file_path,
        'question_count': len(questions),
        'message': '试卷上传成功'
    }, '试卷上传成功', 200)
