# -*- coding: utf-8 -*-
"""
试卷生成相关数据模型
"""
from datetime import datetime
from app import db
import json


class GeneratedPaper(db.Model):
    """生成试卷表"""
    __tablename__ = 't_generated_paper'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey('t_student.id'))
    paper_name = db.Column(db.String(100), nullable=False, comment='试卷名称')
    target_difficulty = db.Column(db.Numeric(3, 2), default=0.5, comment='目标难度系数')
    actual_difficulty = db.Column(db.Numeric(3, 2), comment='实际难度系数')
    
    # 试卷配置
    question_types = db.Column(db.Text, comment='题型配置(JSON)')
    difficulty_distribution = db.Column(db.Text, comment='难度分布(JSON)')
    
    # 试卷内容
    questions = db.Column(db.Text, comment='试题列表(JSON)')
    html_content = db.Column(db.Text, comment='HTML内容')
    answer_content = db.Column(db.Text, comment='答案解析内容')
    
    # 统计信息
    total_score = db.Column(db.Numeric(5, 2), default=150, comment='总分')
    question_count = db.Column(db.Integer, default=0, comment='题目数量')
    knowledge_coverage = db.Column(db.Text, comment='知识点覆盖(JSON)')
    
    # 状态
    status = db.Column(db.String(20), default='generated', comment='状态')
    is_printed = db.Column(db.Boolean, default=False, comment='是否已打印')
    is_submitted = db.Column(db.Boolean, default=False, comment='是否已提交')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    paper_questions = db.relationship('PaperQuestion', backref='paper', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'paper_name': self.paper_name,
            'target_difficulty': float(self.target_difficulty) if self.target_difficulty else 0.5,
            'actual_difficulty': float(self.actual_difficulty) if self.actual_difficulty else None,
            'question_types': json.loads(self.question_types) if self.question_types else {},
            'questions': json.loads(self.questions) if self.questions else [],
            'total_score': float(self.total_score) if self.total_score else 150,
            'question_count': self.question_count,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class PaperQuestion(db.Model):
    """试卷-试题关联表"""
    __tablename__ = 't_paper_question'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    paper_id = db.Column(db.Integer, db.ForeignKey('t_generated_paper.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('t_question.id'), nullable=False)
    question_no = db.Column(db.Integer, nullable=False, comment='题号')
    section = db.Column(db.String(20), comment='所属部分')
    score = db.Column(db.Numeric(5, 2), comment='分值')
    
    # 学生答题情况
    student_answer = db.Column(db.String(100), comment='学生答案')
    student_score = db.Column(db.Numeric(5, 2), comment='学生得分')
    is_correct = db.Column(db.Boolean, comment='是否正确')
    time_spent = db.Column(db.Integer, comment='答题时间(秒)')
    
    __table_args__ = (
        db.UniqueConstraint('paper_id', 'question_no', name='uq_paper_question_no'),
    )


class PaperAnalysis(db.Model):
    """试卷分析表"""
    __tablename__ = 't_paper_analysis'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    paper_id = db.Column(db.Integer, db.ForeignKey('t_generated_paper.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('t_student.id'))
    
    # 分数统计
    total_score = db.Column(db.Numeric(5, 2), comment='总分')
    objective_score = db.Column(db.Numeric(5, 2), comment='客观题得分')
    subjective_score = db.Column(db.Numeric(5, 2), comment='主观题得分')
    
    # 分析结果
    knowledge_analysis = db.Column(db.Text, comment='知识点分析(JSON)')
    ability_analysis = db.Column(db.Text, comment='能力分析(JSON)')
    error_analysis = db.Column(db.Text, comment='错误分析(JSON)')
    
    # 评估指标
    reliability = db.Column(db.Numeric(5, 4), comment='信度')
    validity = db.Column(db.Numeric(5, 4), comment='效度')
    difficulty_coefficient = db.Column(db.Numeric(5, 4), comment='难度系数')
    discrimination = db.Column(db.Numeric(5, 4), comment='区分度')
    
    # 建议
    recommendations = db.Column(db.Text, comment='学习建议(JSON)')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'paper_id': self.paper_id,
            'student_id': self.student_id,
            'total_score': float(self.total_score) if self.total_score else 0,
            'objective_score': float(self.objective_score) if self.objective_score else 0,
            'subjective_score': float(self.subjective_score) if self.subjective_score else 0,
            'knowledge_analysis': json.loads(self.knowledge_analysis) if self.knowledge_analysis else {},
            'ability_analysis': json.loads(self.ability_analysis) if self.ability_analysis else {},
            'error_analysis': json.loads(self.error_analysis) if self.error_analysis else {},
            'recommendations': json.loads(self.recommendations) if self.recommendations else [],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
