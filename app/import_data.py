# -*- coding: utf-8 -*-
"""
数据导入脚本 - 导入题库和学生数据
"""
import os
import sys
import re

# 添加项目根目录到路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from app import create_app, db
from app.models import Question, Student, StudentProfile, ExamScore, KnowledgePoint
from app.services.student_service import build_student_profile
from docx import Document
import pandas as pd


def import_question_bank():
    """导入题库数据"""
    app = create_app()
    with app.app_context():
        print("开始导入题库数据...")
        
        question_bank_path = os.path.join(os.path.dirname(__file__), '..', '题库')
        
        if not os.path.exists(question_bank_path):
            print(f"题库目录不存在: {question_bank_path}")
            return
        
        total_imported = 0
        
        # 遍历题库目录
        for root, dirs, files in os.walk(question_bank_path):
            for file in files:
                if file.endswith('.docx') and not file.startswith('~'):
                    file_path = os.path.join(root, file)
                    
                    # 解析文件名获取年份和地区
                    year_match = re.search(r'(\d{4})', file)
                    year = int(year_match.group(1)) if year_match else None
                    
                    region_match = re.search(r'(全国[甲乙ⅠⅡ]|新课标|北京|天津)', file)
                    region = region_match.group(1) if region_match else None
                    
                    # 判断是否为解析版
                    is_answer = '解析' in file or '解析版' in file
                    
                    try:
                        imported = parse_and_import_docx(
                            file_path, 
                            source=file.replace('.docx', ''),
                            year=year,
                            region=region,
                            is_answer=is_answer
                        )
                        total_imported += imported
                        print(f"导入 {file}: {imported} 道题")
                    except Exception as e:
                        print(f"导入 {file} 失败: {e}")
        
        print(f"\n题库导入完成，共导入 {total_imported} 道题")


def parse_and_import_docx(file_path, source, year, region, is_answer):
    """解析Word文档并导入试题"""
    try:
        doc = Document(file_path)
    except Exception as e:
        print(f"无法读取文档: {e}")
        return 0
    
    questions = []
    current_type = 'reading'
    current_content = []
    
    # 题型关键词
    type_keywords = {
        '听力': 'listening',
        '阅读': 'reading',
        '完形': 'cloze',
        '语法填空': 'grammar',
        '写作': 'writing',
        '书面表达': 'writing'
    }
    
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        
        # 检测题型变化
        detected_type = None
        for keyword, q_type in type_keywords.items():
            if keyword in text and len(text) < 30:
                detected_type = q_type
                break
        
        if detected_type:
            # 保存上一部分内容
            if current_content:
                raw_content = '\n'.join(current_content)
                if len(raw_content) > 50:  # 过滤太短的内容
                    # 分离答案和解析
                    content, answer, analysis = separate_answer_and_analysis(raw_content)
                    questions.append({
                        'content': content,
                        'answer': answer,
                        'analysis': analysis,
                        'type': current_type,
                        'source': source,
                        'year': year,
                        'region': region
                    })
            
            current_type = detected_type
            current_content = []
        else:
            current_content.append(text)
    
    # 保存最后一部分
    if current_content:
        raw_content = '\n'.join(current_content)
        if len(raw_content) > 50:
            content, answer, analysis = separate_answer_and_analysis(raw_content)
            questions.append({
                'content': content,
                'answer': answer,
                'analysis': analysis,
                'type': current_type,
                'source': source,
                'year': year,
                'region': region
            })
    
    # 导入数据库
    imported = 0
    for q_data in questions:
        # 检查是否已存在相同内容的题目
        existing = Question.query.filter(
            Question.content == q_data['content'][:500]  # 取前500字符比较
        ).first()
        
        if not existing:
            question = Question(
                content=q_data['content'],
                type=q_data['type'],
                difficulty=2,  # 默认中等难度
                score=get_default_score(q_data['type']),
                answer=q_data['answer'],
                analysis=q_data['analysis'],
                source=q_data['source'],
                year=q_data['year'],
                region=q_data['region']
            )
            db.session.add(question)
            imported += 1
    
    db.session.commit()
    return imported


def separate_answer_and_analysis(raw_content):
    """分离题目内容、答案和解析"""
    import re
    
    content = raw_content
    answer = None
    analysis = None
    
    # 常见的答案和解析关键词模式
    answer_patterns = [
        r'(?:^|\n)\s*【?\s*答案\s*】?\s*[:：]?\s*([A-Da-d\u4e00-\u9fa5]+)',
        r'(?:^|\n)\s*【?\s*正确答案\s*】?\s*[:：]?\s*([A-Da-d\u4e00-\u9fa5]+)',
        r'(?:^|\n)\s*【?\s*参考答案\s*】?\s*[:：]?\s*([A-Da-d\u4e00-\u9fa5]+)',
        r'(?:^|\n)\s*答案\s*[:：]\s*([A-Da-d\u4e00-\u9fa5]+)',
    ]
    
    analysis_patterns = [
        r'(?:^|\n)\s*【?\s*解析\s*】?\s*[:：]?\s*([\s\S]*?)(?=(?:$|(?:^|\n)\s*【?\s*(?:答案|正确答案|参考答案|试题解析)\s*】?))',
        r'(?:^|\n)\s*【?\s*试题解析\s*】?\s*[:：]?\s*([\s\S]*?)(?=(?:$|(?:^|\n)\s*【?\s*(?:答案|正确答案|参考答案)\s*】?))',
        r'(?:^|\n)\s*[\(（]?\s*解析\s*[\)）]?\s*[:：]?\s*([\s\S]*?)(?=(?:$|(?:^|\n)\s*【?\s*(?:答案|正确答案|参考答案)\s*】?))',
    ]
    
    # 提取答案
    for pattern in answer_patterns:
        match = re.search(pattern, content, re.MULTILINE | re.IGNORECASE)
        if match:
            answer = match.group(1).strip()
            # 从内容中移除答案部分
            content = re.sub(pattern, '', content, flags=re.MULTILINE | re.IGNORECASE)
            break
    
    # 提取解析
    for pattern in analysis_patterns:
        match = re.search(pattern, content, re.MULTILINE | re.IGNORECASE)
        if match:
            analysis = match.group(1).strip()
            # 从内容中移除解析部分
            content = re.sub(pattern, '', content, flags=re.MULTILINE | re.IGNORECASE)
            break
    
    # 移除MP3相关标注
    content = re.sub(r'\[.*?\.mp3.*?\]', '', content, flags=re.IGNORECASE)
    content = re.sub(r'MP3[：:]\s*\S+', '', content, flags=re.IGNORECASE)
    content = re.sub(r'音频[：:]\s*\S+', '', content, flags=re.IGNORECASE)
    content = re.sub(r'听力材料[：:]\s*\S+', '', content, flags=re.IGNORECASE)
    
    # 清理多余空行
    content = re.sub(r'\n{3,}', '\n\n', content).strip()
    
    return content, answer, analysis


def get_default_score(q_type):
    """获取题型默认分值"""
    scores = {
        'listening': 1.5,
        'reading': 2.5,
        'cloze': 1.0,
        'grammar': 1.5,
        'writing': 20.0
    }
    return scores.get(q_type, 2.0)


def import_student_data():
    """导入学生数据"""
    app = create_app()
    with app.app_context():
        print("\n开始导入学生数据...")
        
        student_data_path = os.path.join(os.path.dirname(__file__), '..', '学生画像库', '学生画像库原始数据.xls')
        
        if not os.path.exists(student_data_path):
            print(f"学生数据文件不存在: {student_data_path}")
            return
        
        try:
            df = pd.read_excel(student_data_path)
        except Exception as e:
            print(f"无法读取学生数据: {e}")
            return
        
        # 跳过标题行
        df = df.iloc[1:]
        df.columns = range(len(df.columns))
        
        imported = 0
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
                        name=str(row[2]).strip() if pd.notna(row[2]) else '未知',
                        class_name=str(row[3]).strip() if pd.notna(row[3]) else None,
                        school=str(row[4]).strip() if pd.notna(row[4]) else None
                    )
                    db.session.add(student)
                    db.session.flush()
                
                # 记录成绩
                total_score = float(row[5]) if pd.notna(row[5]) else 0
                objective_score = float(row[6]) if pd.notna(row[6]) else 0
                subjective_score = float(row[7]) if pd.notna(row[7]) else 0
                
                if total_score > 0:
                    exam_score = ExamScore(
                        student_id=student.id,
                        exam_name='英语考试',
                        total_score=total_score,
                        objective_score=objective_score,
                        subjective_score=subjective_score
                    )
                    db.session.add(exam_score)
                
                imported += 1
                
                if imported % 100 == 0:
                    print(f"已处理 {imported} 条记录...")
                    db.session.commit()
                    
            except Exception as e:
                errors.append(f'第{idx}行: {str(e)}')
        
        db.session.commit()
        print(f"\n学生数据导入完成，共导入 {imported} 条记录")
        
        if errors:
            print(f"错误数: {len(errors)}")
        
        # 构建学生画像
        print("\n开始构建学生画像...")
        students = Student.query.all()
        for i, student in enumerate(students):
            try:
                build_student_profile(student)
                if (i + 1) % 100 == 0:
                    print(f"已构建 {i + 1} 个学生画像...")
            except Exception as e:
                print(f"构建学生 {student.student_no} 画像失败: {e}")
        
        print(f"\n学生画像构建完成")


def main():
    """主函数"""
    print("=" * 60)
    print("一生一卷系统 - 数据导入工具")
    print("=" * 60)
    
    # 导入题库
    import_question_bank()
    
    # 导入学生数据
    import_student_data()
    
    print("\n" + "=" * 60)
    print("数据导入完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()
