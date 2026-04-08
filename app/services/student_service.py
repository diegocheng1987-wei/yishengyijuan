# -*- coding: utf-8 -*-
"""
学生画像服务 - 学生数据处理和画像构建
"""
import pandas as pd
import json
import numpy as np
from app import db
from app.models import Student, StudentProfile, ExamScore, QuestionScore


def import_students_from_excel(file):
    """从Excel导入学生数据"""
    # 读取Excel
    df = pd.read_excel(file)
    
    # 获取真正的列名（从第二行）
    header_row = df.iloc[0]
    df = df.iloc[1:]  # 跳过标题行
    df.columns = range(len(df.columns))
    
    # 映射列名
    column_mapping = {
        0: 'student_no',
        1: 'exam_no',
        2: 'name',
        3: 'class_name',
        4: 'school',
        5: 'total_score',
        6: 'objective_score',
        7: 'subjective_score'
    }
    
    imported_count = 0
    errors = []
    
    for idx, row in df.iterrows():
        try:
            student_no = str(row[0]).strip() if pd.notna(row[0]) else None
            
            if not student_no or student_no == 'nan':
                continue
            
            # 检查学生是否存在
            student = Student.query.filter_by(student_no=student_no).first()
            
            if not student:
                student = Student(
                    student_no=student_no,
                    exam_no=str(row[1]).strip() if pd.notna(row[1]) else None,
                    name=str(row[2]).strip() if pd.notna(row[2]) else None,
                    class_name=str(row[3]).strip() if pd.notna(row[3]) else None,
                    school=str(row[4]).strip() if pd.notna(row[4]) else None
                )
                db.session.add(student)
                db.session.flush()
            
            # 记录成绩
            total_score = float(row[5]) if pd.notna(row[5]) else 0
            objective_score = float(row[6]) if pd.notna(row[6]) else 0
            subjective_score = float(row[7]) if pd.notna(row[7]) else 0
            
            exam_score = ExamScore(
                student_id=student.id,
                exam_name='英语考试',
                total_score=total_score,
                objective_score=objective_score,
                subjective_score=subjective_score
            )
            db.session.add(exam_score)
            db.session.flush()
            
            # 记录小题得分
            question_scores = []
            for col_idx in range(8, min(len(row), 150)):  # 从第9列开始是小题得分
                if pd.notna(row[col_idx]):
                    try:
                        score = float(row[col_idx]) if row[col_idx] not in ['A', 'B', 'C', 'D', 'E', 'F', 'G'] else 0
                        answer = str(row[col_idx + 1]).strip() if col_idx + 1 < len(row) and pd.notna(row[col_idx + 1]) else None
                        
                        question_scores.append({
                            'question_no': col_idx - 7,
                            'score': score,
                            'answer': answer
                        })
                    except:
                        pass
            
            exam_score.question_scores = json.dumps(question_scores)
            
            imported_count += 1
            
        except Exception as e:
            errors.append(f'第{idx}行: {str(e)}')
    
    db.session.commit()
    
    # 构建学生画像
    build_all_profiles()
    
    return {
        'count': imported_count,
        'errors': errors[:10]  # 只返回前10个错误
    }


def build_student_profile(student):
    """构建单个学生画像"""
    # 获取学生所有成绩
    scores = ExamScore.query.filter_by(student_id=student.id).all()
    
    if not scores:
        return None
    
    # 计算平均分
    avg_total = np.mean([float(s.total_score or 0) for s in scores])
    avg_objective = np.mean([float(s.objective_score or 0) for s in scores])
    avg_subjective = np.mean([float(s.subjective_score or 0) for s in scores])
    
    # 确定等级
    if avg_total >= 120:
        level = '优秀'
    elif avg_total >= 100:
        level = '良好'
    elif avg_total >= 80:
        level = '中等'
    else:
        level = '待提高'
    
    # 分析知识点掌握情况
    knowledge_mastery = analyze_knowledge_mastery(scores)
    
    # 分析能力层级
    ability_level = analyze_ability_level(scores, avg_total)
    
    # 识别薄弱点
    weak_points = identify_weak_points(knowledge_mastery)
    
    # 生成建议
    recommendations = generate_recommendations(level, weak_points)
    
    # 学习风格分析
    learning_style = analyze_learning_style(scores)
    
    # 进步趋势
    trend = calculate_trend(scores)
    
    # 创建或更新画像
    profile = StudentProfile.query.filter_by(student_id=student.id).first()
    
    if not profile:
        profile = StudentProfile(student_id=student.id)
        db.session.add(profile)
    
    profile.level = level
    profile.total_avg_score = avg_total
    profile.knowledge_mastery = json.dumps(knowledge_mastery, ensure_ascii=False)
    profile.ability_level = json.dumps(ability_level, ensure_ascii=False)
    profile.weak_points = json.dumps(weak_points, ensure_ascii=False)
    profile.recommendations = json.dumps(recommendations, ensure_ascii=False)
    profile.learning_style = json.dumps(learning_style, ensure_ascii=False)
    profile.exam_count = len(scores)
    profile.improvement_trend = trend
    
    db.session.commit()
    
    return profile


def analyze_knowledge_mastery(scores):
    """分析知识点掌握情况"""
    mastery = {
        '听力理解': 0.7,
        '阅读理解': 0.65,
        '语言知识运用': 0.6,
        '书面表达': 0.55
    }
    
    # 根据客观题和主观题得分调整
    for score in scores:
        obj_score = float(score.objective_score or 0)
        subj_score = float(score.subjective_score or 0)
        total = float(score.total_score or 150)
        
        if total > 0:
            # 客观题主要反映听力和阅读
            mastery['听力理解'] = min(1.0, 0.7 + (obj_score / 80 - 0.5) * 0.3)
            mastery['阅读理解'] = min(1.0, 0.65 + (obj_score / 80 - 0.5) * 0.35)
            # 主观题反映写作
            mastery['书面表达'] = min(1.0, 0.55 + (subj_score / 40 - 0.5) * 0.45)
            mastery['语言知识运用'] = min(1.0, 0.6 + (obj_score / 80 - 0.5) * 0.4)
    
    return mastery


def analyze_ability_level(scores, avg_score):
    """分析能力层级"""
    # 基于平均分估算各能力层级得分率
    base_rate = avg_score / 150
    
    return {
        '记忆': min(1.0, base_rate + 0.15),
        '理解': min(1.0, base_rate + 0.10),
        '应用': min(1.0, base_rate + 0.05),
        '分析': base_rate,
        '评价': max(0.3, base_rate - 0.05),
        '创造': max(0.2, base_rate - 0.10)
    }


def identify_weak_points(knowledge_mastery):
    """识别薄弱知识点"""
    weak = []
    for area, mastery in knowledge_mastery.items():
        if mastery < 0.6:
            weak.append({
                'area': area,
                'mastery': mastery,
                'suggestion': f'建议加强{area}练习'
            })
    return weak


def generate_recommendations(level, weak_points):
    """生成学习建议"""
    recommendations = []
    
    for wp in weak_points:
        recommendations.append(wp['suggestion'])
    
    if level == '待提高':
        recommendations.append('建议多做基础题，夯实基础知识')
        recommendations.append('可以寻求老师一对一辅导')
    elif level == '中等':
        recommendations.append('建议适当挑战中等偏难题目')
        recommendations.append('注意总结错题，避免重复错误')
    elif level == '良好':
        recommendations.append('可以尝试一些综合性和创新性题目')
        recommendations.append('注重提高答题速度和准确率')
    else:  # 优秀
        recommendations.append('可以挑战高难度题目')
        recommendations.append('关注细节，争取更高分数')
    
    return recommendations[:5]


def analyze_learning_style(scores):
    """分析学习风格"""
    if len(scores) < 2:
        return {
            'preferred_difficulty': '中等',
            'answer_speed': '数据不足',
            'stability': '数据不足'
        }
    
    # 计算成绩稳定性
    score_values = [float(s.total_score or 0) for s in scores]
    std = np.std(score_values)
    
    if std < 5:
        stability = '稳定'
    elif std < 10:
        stability = '较稳定'
    else:
        stability = '波动较大'
    
    return {
        'preferred_difficulty': '中等',
        'answer_speed': '适中',
        'stability': stability
    }


def calculate_trend(scores):
    """计算进步趋势"""
    if len(scores) < 2:
        return '数据不足'
    
    # 按时间排序
    sorted_scores = sorted(scores, key=lambda x: x.created_at)
    first_half = sorted_scores[:len(sorted_scores)//2]
    second_half = sorted_scores[len(sorted_scores)//2:]
    
    if not first_half or not second_half:
        return '数据不足'
    
    avg_first = np.mean([float(s.total_score or 0) for s in first_half])
    avg_second = np.mean([float(s.total_score or 0) for s in second_half])
    
    diff = avg_second - avg_first
    
    if diff > 5:
        return '显著进步'
    elif diff > 0:
        return '小幅进步'
    elif diff > -5:
        return '基本持平'
    else:
        return '需要关注'


def build_all_profiles():
    """构建所有学生画像"""
    students = Student.query.all()
    
    for student in students:
        try:
            build_student_profile(student)
        except Exception as e:
            print(f"构建学生{student.student_no}画像失败: {e}")
    
    print(f"完成{len(students)}个学生画像构建")
