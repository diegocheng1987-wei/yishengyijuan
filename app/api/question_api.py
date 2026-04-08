# -*- coding: utf-8 -*-
"""
题库管理API
"""
from flask import Blueprint, request, jsonify
from app.api import api_response, handle_errors
from app.models import Question, KnowledgePoint, QuestionKnowledge
from app import db
import json

question_bp = Blueprint('questions', __name__)


@question_bp.route('/', methods=['GET'])
@handle_errors
def get_questions():
    """获取试题列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    question_type = request.args.get('type')
    difficulty = request.args.get('difficulty', type=int)
    keyword = request.args.get('keyword')
    
    query = Question.query
    
    if question_type:
        query = query.filter(Question.type == question_type)
    if difficulty:
        query = query.filter(Question.difficulty == difficulty)
    if keyword:
        query = query.filter(Question.content.contains(keyword))
    
    pagination = query.order_by(Question.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    questions = [q.to_dict() for q in pagination.items]
    
    return api_response({
        'questions': questions,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })


@question_bp.route('/<int:question_id>', methods=['GET'])
@handle_errors
def get_question(question_id):
    """获取单个试题详情"""
    question = Question.query.get_or_404(question_id)
    return api_response(question.to_dict())


@question_bp.route('/', methods=['POST'])
@handle_errors
def create_question():
    """创建试题"""
    data = request.get_json()
    
    question = Question(
        content=data.get('content'),
        type=data.get('type'),
        difficulty=data.get('difficulty', 2),
        score=data.get('score', 1),
        answer=data.get('answer'),
        analysis=data.get('analysis'),
        options=json.dumps(data.get('options')) if data.get('options') else None,
        source=data.get('source'),
        year=data.get('year'),
        region=data.get('region'),
        tags=json.dumps(data.get('tags')) if data.get('tags') else None
    )
    
    db.session.add(question)
    db.session.commit()
    
    # 关联知识点
    knowledge_ids = data.get('knowledge_ids', [])
    for kid in knowledge_ids:
        rel = QuestionKnowledge(
            question_id=question.id,
            knowledge_id=kid,
            is_primary=(kid == knowledge_ids[0]) if knowledge_ids else False
        )
        db.session.add(rel)
    db.session.commit()
    
    return api_response(question.to_dict(), '创建成功', 201)


@question_bp.route('/<int:question_id>', methods=['PUT'])
@handle_errors
def update_question(question_id):
    """更新试题"""
    question = Question.query.get_or_404(question_id)
    data = request.get_json()
    
    for field in ['content', 'type', 'difficulty', 'score', 'answer', 'analysis', 'source', 'year', 'region']:
        if field in data:
            setattr(question, field, data[field])
    
    if 'options' in data:
        question.options = json.dumps(data['options'])
    if 'tags' in data:
        question.tags = json.dumps(data['tags'])
    
    db.session.commit()
    return api_response(question.to_dict(), '更新成功')


@question_bp.route('/<int:question_id>', methods=['DELETE'])
@handle_errors
def delete_question(question_id):
    """删除试题"""
    question = Question.query.get_or_404(question_id)
    db.session.delete(question)
    db.session.commit()
    return api_response(None, '删除成功')


@question_bp.route('/knowledge-points', methods=['GET'])
@handle_errors
def get_knowledge_points():
    """获取知识点树"""
    # 获取顶级知识点
    root_points = KnowledgePoint.query.filter(KnowledgePoint.parent_id == None).all()
    tree = [kp.to_dict() for kp in root_points]
    return api_response(tree)


@question_bp.route('/statistics', methods=['GET'])
@handle_errors
def get_statistics():
    """获取题库统计信息"""
    total = Question.query.count()
    by_type = db.session.query(
        Question.type,
        db.func.count(Question.id)
    ).group_by(Question.type).all()
    
    by_difficulty = db.session.query(
        Question.difficulty,
        db.func.count(Question.id)
    ).group_by(Question.difficulty).all()
    
    by_year = db.session.query(
        Question.year,
        db.func.count(Question.id)
    ).group_by(Question.year).all()
    
    return api_response({
        'total': total,
        'by_type': dict(by_type),
        'by_difficulty': {str(k): v for k, v in by_difficulty},
        'by_year': {str(k): v for k, v in by_year if k}
    })
