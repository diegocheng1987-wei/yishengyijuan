# -*- coding: utf-8 -*-
"""
学生画像相关数据模型
"""
from datetime import datetime
from app import db
import json


class Student(db.Model):
    """学生基本信息表"""
    __tablename__ = 't_student'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_no = db.Column(db.String(20), unique=True, nullable=False, comment='学号')
    exam_no = db.Column(db.String(20), comment='考号')
    name = db.Column(db.String(50), nullable=False, comment='姓名')
    class_id = db.Column(db.Integer, comment='班级ID')
    class_name = db.Column(db.String(50), comment='班级名称')
    school = db.Column(db.String(100), comment='学校')
    grade = db.Column(db.String(20), comment='年级')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    profile = db.relationship('StudentProfile', backref='student', uselist=False, lazy=True)
    exam_scores = db.relationship('ExamScore', backref='student', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_no': self.student_no,
            'exam_no': self.exam_no,
            'name': self.name,
            'class_id': self.class_id,
            'class_name': self.class_name,
            'school': self.school,
            'grade': self.grade,
            'profile': self.profile.to_dict() if self.profile else None
        }


class StudentProfile(db.Model):
    """学生画像表"""
    __tablename__ = 't_student_profile'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey('t_student.id'), nullable=False)
    
    # 综合评估
    level = db.Column(db.String(20), default='中等', comment='学业水平等级')
    total_avg_score = db.Column(db.Numeric(5, 2), comment='平均总分')
    
    # 知识掌握度 (JSON格式存储各知识点掌握情况)
    knowledge_mastery = db.Column(db.Text, comment='知识掌握度')
    
    # 能力层级评估
    ability_level = db.Column(db.Text, comment='能力层级评估')
    
    # 学习风格
    learning_style = db.Column(db.Text, comment='学习风格')
    
    # 薄弱知识点列表
    weak_points = db.Column(db.Text, comment='薄弱知识点')
    
    # 学习建议
    recommendations = db.Column(db.Text, comment='学习建议')
    
    # 统计数据
    exam_count = db.Column(db.Integer, default=0, comment='考试次数')
    improvement_trend = db.Column(db.String(20), comment='进步趋势')
    
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'level': self.level,
            'total_avg_score': float(self.total_avg_score) if self.total_avg_score else 0,
            'knowledge_mastery': json.loads(self.knowledge_mastery) if self.knowledge_mastery else {},
            'ability_level': json.loads(self.ability_level) if self.ability_level else {},
            'learning_style': json.loads(self.learning_style) if self.learning_style else {},
            'weak_points': json.loads(self.weak_points) if self.weak_points else [],
            'recommendations': json.loads(self.recommendations) if self.recommendations else [],
            'exam_count': self.exam_count,
            'improvement_trend': self.improvement_trend,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class ExamScore(db.Model):
    """考试成绩表"""
    __tablename__ = 't_exam_score'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey('t_student.id'), nullable=False)
    exam_name = db.Column(db.String(100), comment='考试名称')
    exam_date = db.Column(db.Date, comment='考试日期')
    total_score = db.Column(db.Numeric(5, 2), comment='总分')
    objective_score = db.Column(db.Numeric(5, 2), comment='客观题得分')
    subjective_score = db.Column(db.Numeric(5, 2), comment='主观题得分')
    ranking = db.Column(db.Integer, comment='排名')
    class_ranking = db.Column(db.Integer, comment='班级排名')
    question_scores = db.Column(db.Text, comment='各小题得分详情(JSON)')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'exam_name': self.exam_name,
            'exam_date': self.exam_date.isoformat() if self.exam_date else None,
            'total_score': float(self.total_score) if self.total_score else 0,
            'objective_score': float(self.objective_score) if self.objective_score else 0,
            'subjective_score': float(self.subjective_score) if self.subjective_score else 0,
            'ranking': self.ranking,
            'class_ranking': self.class_ranking,
            'question_scores': json.loads(self.question_scores) if self.question_scores else []
        }


class QuestionScore(db.Model):
    """小题得分表"""
    __tablename__ = 't_question_score'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey('t_student.id'), nullable=False)
    exam_score_id = db.Column(db.Integer, db.ForeignKey('t_exam_score.id'))
    question_id = db.Column(db.Integer, db.ForeignKey('t_question.id'))
    question_no = db.Column(db.Integer, comment='题号')
    score = db.Column(db.Numeric(5, 2), comment='得分')
    full_score = db.Column(db.Numeric(5, 2), comment='满分')
    answer = db.Column(db.String(50), comment='学生答案')
    correct_answer = db.Column(db.String(50), comment='正确答案')
    is_correct = db.Column(db.Boolean, comment='是否正确')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
