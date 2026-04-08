# -*- coding: utf-8 -*-
"""
题库相关数据模型
"""
from datetime import datetime
from app import db
import json


class KnowledgePoint(db.Model):
    """知识点表"""
    __tablename__ = 't_knowledge_point'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False, comment='知识点名称')
    parent_id = db.Column(db.Integer, db.ForeignKey('t_knowledge_point.id'), comment='父节点ID')
    level = db.Column(db.SmallInteger, default=1, comment='层级')
    description = db.Column(db.Text, comment='描述')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    children = db.relationship('KnowledgePoint', backref=db.backref('parent', remote_side=[id]))
    questions = db.relationship('QuestionKnowledge', backref='knowledge_point', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'parent_id': self.parent_id,
            'level': self.level,
            'description': self.description,
            'children': [child.to_dict() for child in self.children]
        }


class Question(db.Model):
    """试题表"""
    __tablename__ = 't_question'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    content = db.Column(db.Text, nullable=False, comment='题目内容')
    type = db.Column(db.String(20), nullable=False, comment='题型')
    difficulty = db.Column(db.SmallInteger, default=2, comment='难度等级(1-4)')
    score = db.Column(db.Numeric(5, 2), default=1.0, comment='分值')
    answer = db.Column(db.Text, comment='标准答案')
    analysis = db.Column(db.Text, comment='解析内容')
    options = db.Column(db.Text, comment='选项(JSON格式)')
    source = db.Column(db.String(100), comment='来源试卷')
    year = db.Column(db.Integer, comment='年份')
    region = db.Column(db.String(50), comment='地区/试卷类型')
    audio_url = db.Column(db.String(255), comment='听力音频地址')
    tags = db.Column(db.Text, comment='标签(JSON格式)')
    usage_count = db.Column(db.Integer, default=0, comment='使用次数')
    correct_rate = db.Column(db.Numeric(5, 4), comment='正确率')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    knowledge_relations = db.relationship('QuestionKnowledge', backref='question', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'content': self.content,
            'type': self.type,
            'difficulty': self.difficulty,
            'score': float(self.score) if self.score else 0,
            'answer': self.answer,
            'analysis': self.analysis,
            'options': json.loads(self.options) if self.options else None,
            'source': self.source,
            'year': self.year,
            'region': self.region,
            'audio_url': self.audio_url,
            'tags': json.loads(self.tags) if self.tags else [],
            'knowledge_points': [kr.knowledge_point.name for kr in self.knowledge_relations]
        }


class QuestionKnowledge(db.Model):
    """试题-知识点关联表"""
    __tablename__ = 't_question_knowledge'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    question_id = db.Column(db.Integer, db.ForeignKey('t_question.id'), nullable=False)
    knowledge_id = db.Column(db.Integer, db.ForeignKey('t_knowledge_point.id'), nullable=False)
    is_primary = db.Column(db.Boolean, default=False, comment='是否主要知识点')
    
    __table_args__ = (
        db.UniqueConstraint('question_id', 'knowledge_id', name='uq_question_knowledge'),
    )
