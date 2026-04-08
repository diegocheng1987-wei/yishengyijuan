# -*- coding: utf-8 -*-
"""
学生画像API
"""
from flask import Blueprint, request
from app.api import api_response, handle_errors
from app.models import Student, StudentProfile, ExamScore
from app import db

student_bp = Blueprint('students', __name__)


@student_bp.route('/', methods=['GET'])
@handle_errors
def get_students():
    """获取学生列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    class_name = request.args.get('class')
    keyword = request.args.get('keyword')
    
    query = Student.query
    
    if class_name:
        query = query.filter(Student.class_name == class_name)
    if keyword:
        query = query.filter(
            db.or_(
                Student.name.contains(keyword),
                Student.student_no.contains(keyword)
            )
        )
    
    pagination = query.order_by(Student.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    students = []
    for s in pagination.items:
        student_dict = {
            'id': s.id,
            'student_no': s.student_no,
            'exam_no': s.exam_no,
            'name': s.name,
            'class_name': s.class_name,
            'school': s.school,
            'profile': None
        }
        if s.profile:
            try:
                student_dict['profile'] = {
                    'level': s.profile.level,
                    'total_avg_score': float(s.profile.total_avg_score) if s.profile.total_avg_score else 0
                }
            except Exception as e:
                print(f"Error getting profile for student {s.id}: {e}")
        students.append(student_dict)
    
    return api_response({
        'students': students,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })


@student_bp.route('/<int:student_id>', methods=['GET'])
@handle_errors
def get_student(student_id):
    """获取学生详情"""
    student = Student.query.get_or_404(student_id)
    return api_response(student.to_dict())


@student_bp.route('/<int:student_id>/profile', methods=['GET'])
@handle_errors
def get_student_profile(student_id):
    """获取学生画像"""
    profile = StudentProfile.query.filter_by(student_id=student_id).first()
    if not profile:
        return api_response(None, '画像未生成', 404)
    return api_response(profile.to_dict())


@student_bp.route('/<int:student_id>/profile', methods=['PUT'])
@handle_errors
def update_student_profile(student_id):
    """更新学生画像"""
    profile = StudentProfile.query.filter_by(student_id=student_id).first()
    if not profile:
        profile = StudentProfile(student_id=student_id)
        db.session.add(profile)
    
    data = request.get_json()
    
    import json
    for field in ['knowledge_mastery', 'ability_level', 'learning_style', 'weak_points', 'recommendations']:
        if field in data:
            setattr(profile, field, json.dumps(data[field]))
    
    if 'level' in data:
        profile.level = data['level']
    if 'total_avg_score' in data:
        profile.total_avg_score = data['total_avg_score']
    
    db.session.commit()
    return api_response(profile.to_dict(), '更新成功')


@student_bp.route('/<int:student_id>/scores', methods=['GET'])
@handle_errors
def get_student_scores(student_id):
    """获取学生成绩记录"""
    scores = ExamScore.query.filter_by(student_id=student_id).order_by(ExamScore.exam_date.desc()).all()
    return api_response([s.to_dict() for s in scores])


@student_bp.route('/import', methods=['POST'])
@handle_errors
def import_student_data():
    """导入学生数据"""
    if 'file' not in request.files:
        return api_response(None, '未上传文件', 400)
    
    file = request.files['file']
    if file.filename == '':
        return api_response(None, '未选择文件', 400)
    
    # 处理Excel导入
    from app.services.student_service import import_students_from_excel
    result = import_students_from_excel(file)
    
    return api_response(result, f'成功导入{result["count"]}条记录')


@student_bp.route('/classes', methods=['GET'])
@handle_errors
def get_classes():
    """获取班级列表"""
    classes = db.session.query(
        Student.class_name,
        db.func.count(Student.id).label('count')
    ).filter(Student.class_name != None).group_by(Student.class_name).all()
    
    return api_response([{'name': c[0], 'count': c[1]} for c in classes])


@student_bp.route('/statistics', methods=['GET'])
@handle_errors
def get_statistics():
    """获取学生统计信息"""
    total = Student.query.count()
    
    # 按班级统计
    by_class = db.session.query(
        Student.class_name,
        db.func.count(Student.id)
    ).filter(Student.class_name != None).group_by(Student.class_name).all()
    
    # 按等级统计
    by_level = db.session.query(
        StudentProfile.level,
        db.func.count(StudentProfile.id)
    ).group_by(StudentProfile.level).all()
    
    return api_response({
        'total': total,
        'by_class': dict(by_class),
        'by_level': dict(by_level)
    })


@student_bp.route('/build-profiles', methods=['POST'])
@handle_errors
def build_all_profiles():
    """构建所有学生画像"""
    from app.services.student_service import build_all_profiles as do_build
    
    try:
        do_build()
        return api_response({'success': True}, '学生画像构建完成')
    except Exception as e:
        return api_response(None, f'构建失败: {str(e)}', 500)
