# -*- coding: utf-8 -*-
"""
题库服务 - 试题导入和管理
"""
from docx import Document
from app import db
from app.models import Question, KnowledgePoint, QuestionKnowledge
import re
import json
import os


def parse_question_content(text):
    """解析试题内容，提取题号、题干、选项等"""
    # 匹配题号和内容
    pattern = r'^(\d+)\.[\s]*(.*?)(?=\n[A-D]\.|$)'
    matches = re.findall(pattern, text, re.MULTILINE | re.DOTALL)
    return matches


def extract_questions_from_docx(file_path):
    """从Word文档中提取试题"""
    questions = []
    
    try:
        doc = Document(file_path)
        current_section = ""
        current_content = []
        
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            
            # 识别大题标题
            if any(keyword in text for keyword in ['听力', '阅读', '完形', '语法填空', '写作', '书面表达']):
                if current_content:
                    questions.append({
                        'section': current_section,
                        'content': '\n'.join(current_content)
                    })
                current_section = text
                current_content = []
            else:
                current_content.append(text)
        
        # 添加最后一部分
        if current_content:
            questions.append({
                'section': current_section,
                'content': '\n'.join(current_content)
            })
        
        return questions
    
    except Exception as e:
        print(f"解析文档失败: {e}")
        return []


def determine_question_type(section_name):
    """根据部分名称确定题型"""
    type_mapping = {
        '听力': 'listening',
        '阅读': 'reading',
        '完形': 'cloze',
        '语法填空': 'grammar',
        '写作': 'writing',
        '书面表达': 'writing'
    }
    
    for keyword, q_type in type_mapping.items():
        if keyword in section_name:
            return q_type
    
    return 'reading'  # 默认


def import_questions_from_docx(file_path, source_info=None):
    """从Word文档导入试题到数据库"""
    raw_questions = extract_questions_from_docx(file_path)
    
    imported_count = 0
    source = source_info.get('source', os.path.basename(file_path))
    year = source_info.get('year')
    region = source_info.get('region')
    
    for q_data in raw_questions:
        # 判断题型
        q_type = determine_question_type(q_data['section'])
        
        # 创建试题
        question = Question(
            content=q_data['content'],
            type=q_type,
            difficulty=2,  # 默认中等难度
            score=2.5 if q_type == 'reading' else 1.5,
            source=source,
            year=year,
            region=region
        )
        
        db.session.add(question)
        imported_count += 1
    
    db.session.commit()
    
    return {
        'total': len(raw_questions),
        'imported': imported_count,
        'source': source
    }


def batch_import_from_directory(directory_path):
    """批量导入目录下的所有Word文档"""
    results = []
    
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            if file.endswith('.docx') and not file.startswith('~'):
                file_path = os.path.join(root, file)
                
                # 从文件名解析年份和地区
                year_match = re.search(r'(\d{4})', file)
                year = int(year_match.group(1)) if year_match else None
                
                region_match = re.search(r'(全国[甲乙ⅠⅡ]|新课标|北京|天津)', file)
                region = region_match.group(1) if region_match else None
                
                source_info = {
                    'source': file.replace('.docx', ''),
                    'year': year,
                    'region': region
                }
                
                try:
                    result = import_questions_from_docx(file_path, source_info)
                    results.append(result)
                except Exception as e:
                    results.append({
                        'file': file,
                        'error': str(e)
                    })
    
    return results


def get_questions_by_filter(filters):
    """根据条件筛选试题"""
    query = Question.query
    
    if filters.get('type'):
        query = query.filter(Question.type == filters['type'])
    
    if filters.get('difficulty'):
        query = query.filter(Question.difficulty == filters['difficulty'])
    
    if filters.get('knowledge_id'):
        query = query.join(QuestionKnowledge).filter(
            QuestionKnowledge.knowledge_id == filters['knowledge_id']
        )
    
    if filters.get('year'):
        query = query.filter(Question.year == filters['year'])
    
    if filters.get('min_difficulty'):
        query = query.filter(Question.difficulty >= filters['min_difficulty'])
    
    if filters.get('max_difficulty'):
        query = query.filter(Question.difficulty <= filters['max_difficulty'])
    
    return query.all()
