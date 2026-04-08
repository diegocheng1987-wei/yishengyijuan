# -*- coding: utf-8 -*-
"""
试卷生成服务 - 智能组卷和HTML输出
"""
import json
import random
import os
from datetime import datetime
from app import db
from app.models import Question, Student, GeneratedPaper, PaperQuestion, KnowledgePoint

# HTML输出目录
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output', 'papers')
ANSWER_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output', 'answers')


def generate_personalized_paper(student, config=None):
    """为指定学生生成个性化试卷"""
    config = config or {}
    
    # 获取学生画像
    profile = student.profile
    
    # 确定目标难度
    if profile:
        level = profile.level
        if level == '优秀':
            target_difficulty = random.uniform(0.6, 0.75)
        elif level == '良好':
            target_difficulty = random.uniform(0.5, 0.65)
        elif level == '中等':
            target_difficulty = random.uniform(0.4, 0.55)
        else:
            target_difficulty = random.uniform(0.3, 0.45)
        
        weak_points = json.loads(profile.weak_points) if profile.weak_points else []
    else:
        target_difficulty = 0.5
        weak_points = []
    
    # 试卷配置
    paper_config = {
        'listening': {'count': 20, 'score_per_question': 1.5, 'total': 30},
        'reading': {'count': 20, 'score_per_question': 2.5, 'total': 50},
        'cloze': {'count': 15, 'score_per_question': 1, 'total': 15},
        'grammar': {'count': 10, 'score_per_question': 1.5, 'total': 15},
        'writing': {'count': 2, 'score_per_question': 20, 'total': 40}
    }
    
    # 选择试题
    selected_questions = []
    
    for q_type, cfg in paper_config.items():
        questions = select_questions_for_type(
            q_type=q_type,
            count=cfg['count'],
            target_difficulty=target_difficulty,
            weak_areas=[wp.get('area') for wp in weak_points]
        )
        
        for i, q in enumerate(questions):
            q.score = cfg['score_per_question']
            selected_questions.append({
                'question': q,
                'section': q_type,
                'question_no': len(selected_questions) + 1,
                'score': cfg['score_per_question']
            })
    
    # 创建试卷记录
    paper = GeneratedPaper(
        student_id=student.id,
        paper_name=f'{student.name}个性化试卷_{datetime.now().strftime("%Y%m%d%H%M%S")}',
        target_difficulty=target_difficulty,
        question_types=json.dumps(paper_config),
        questions=json.dumps([{
            'id': sq['question'].id,
            'content': sq['question'].content,
            'type': sq['section'],
            'score': sq['score'],
            'answer': sq['question'].answer
        } for sq in selected_questions]),
        question_count=len(selected_questions)
    )
    
    db.session.add(paper)
    db.session.flush()
    
    # 创建试卷-试题关联
    for sq in selected_questions:
        pq = PaperQuestion(
            paper_id=paper.id,
            question_id=sq['question'].id,
            question_no=sq['question_no'],
            section=sq['section'],
            score=sq['score']
        )
        db.session.add(pq)
    
    # 生成HTML内容
    paper.html_content = generate_paper_html(paper, selected_questions, student)
    paper.answer_content = generate_answer_html(paper, selected_questions)
    
    db.session.commit()
    
    # 保存HTML文件到磁盘
    paper_file_path, answer_file_path = save_paper_html_files(paper, student)
    
    return paper, paper_file_path, answer_file_path


def select_questions_for_type(q_type, count, target_difficulty, weak_areas=None):
    """为特定题型选择试题"""
    query = Question.query.filter(Question.type == q_type)
    
    # 获取所有符合条件的试题
    all_questions = query.all()
    
    if not all_questions:
        # 如果没有该类型的题，返回示例题目
        return generate_sample_questions(q_type, count)
    
    # 计算目标难度等级
    if target_difficulty < 0.35:
        preferred_difficulty = 1
    elif target_difficulty < 0.5:
        preferred_difficulty = 2
    elif target_difficulty < 0.65:
        preferred_difficulty = 3
    else:
        preferred_difficulty = 4
    
    # 按难度排序
    questions_by_difficulty = {1: [], 2: [], 3: [], 4: []}
    for q in all_questions:
        questions_by_difficulty[q.difficulty or 2].append(q)
    
    # 根据学生水平选择试题比例
    if preferred_difficulty == 1:
        distribution = {1: 0.5, 2: 0.35, 3: 0.15, 4: 0}
    elif preferred_difficulty == 2:
        distribution = {1: 0.3, 2: 0.45, 3: 0.2, 4: 0.05}
    elif preferred_difficulty == 3:
        distribution = {1: 0.2, 2: 0.35, 3: 0.35, 4: 0.1}
    else:
        distribution = {1: 0.1, 2: 0.25, 3: 0.4, 4: 0.25}
    
    selected = []
    for diff, ratio in distribution.items():
        n = int(count * ratio)
        available = questions_by_difficulty.get(diff, [])
        if available:
            selected.extend(random.sample(available, min(n, len(available))))
    
    # 如果不够，从其他难度补充
    while len(selected) < count:
        for diff in [2, 1, 3, 4]:
            available = [q for q in questions_by_difficulty.get(diff, []) if q not in selected]
            if available:
                selected.append(random.choice(available))
                break
        else:
            break
    
    return selected[:count]


def generate_sample_questions(q_type, count):
    """生成示例题目（当题库为空时）"""
    samples = []
    
    # 听力题
    if q_type == 'listening':
        for i in range(count):
            q = Question(
                content=f'听力理解第{i+1}题：请听录音，选择正确答案。\n\nA. 选项A\nB. 选项B\nC. 选项C\nD. 选项D',
                type='listening',
                difficulty=2,
                answer='A',
                score=1.5,
                source='示例题库'
            )
            db.session.add(q)
            samples.append(q)
    
    # 阅读题
    elif q_type == 'reading':
        for i in range(count):
            q = Question(
                content=f'''阅读理解第{i+1}题

阅读下面的短文，从每题所给的A、B、C、D四个选项中选出最佳选项。

示例短文内容...

{i+1}. 根据短文内容，选择正确答案。
A. 选项A
B. 选项B  
C. 选项C
D. 选项D''',
                type='reading',
                difficulty=2,
                answer='B',
                score=2.5,
                source='示例题库'
            )
            db.session.add(q)
            samples.append(q)
    
    # 完形填空
    elif q_type == 'cloze':
        for i in range(count):
            q = Question(
                content=f'完形填空第{i+1}题：选择最佳选项填入空白处。\n\nA. 选项A\nB. 选项B\nC. 选项C\nD. 选项D',
                type='cloze',
                difficulty=2,
                answer='C',
                score=1,
                source='示例题库'
            )
            db.session.add(q)
            samples.append(q)
    
    # 语法填空
    elif q_type == 'grammar':
        for i in range(count):
            q = Question(
                content=f'语法填空第{i+1}题：在空白处填入适当的词。\n\n示例句子：The student ___ (be) very hardworking.',
                type='grammar',
                difficulty=2,
                answer='is',
                score=1.5,
                source='示例题库'
            )
            db.session.add(q)
            samples.append(q)
    
    # 写作
    elif q_type == 'writing':
        for i in range(2):
            q = Question(
                content=f'''书面表达第{i+1}题

请根据以下提示，写一篇100词左右的英语短文。

提示：介绍你的学校生活，包括你最喜欢的科目、课外活动等。

要求：
1. 词数100左右
2. 可以适当增加细节，使行文连贯
3. 开头已给出，不计入总词数

My School Life

My school life is very colorful and meaningful...''',
                type='writing',
                difficulty=2,
                score=20,
                source='示例题库'
            )
            db.session.add(q)
            samples.append(q)
    
    db.session.commit()
    return samples[:count]


def generate_paper_html(paper, selected_questions, student):
    """生成试卷HTML"""
    sections = {
        'listening': '第一部分 听力理解（共两节，满分30分）',
        'reading': '第二部分 阅读理解（共两节，满分50分）',
        'cloze': '第三部分 语言知识运用（完形填空，满分15分）',
        'grammar': '第三部分 语言知识运用（语法填空，满分15分）',
        'writing': '第四部分 书面表达（满分40分）'
    }
    
    def clean_question_content(content, q_type):
        """清理题目内容，移除答案、解析和MP3标注"""
        if not content:
            return content
        
        import re
        
        # 移除MP3相关标注
        content = re.sub(r'\[.*?\.mp3.*?\]', '', content, flags=re.IGNORECASE)
        content = re.sub(r'MP3[：:]\s*\S+', '', content, flags=re.IGNORECASE)
        content = re.sub(r'音频[：:]\s*\S+', '', content, flags=re.IGNORECASE)
        content = re.sub(r'听力材料[：:]\s*\S+', '', content, flags=re.IGNORECASE)
        content = re.sub(r'【\s*此处可播放相关音频[^】]*】', '', content, flags=re.IGNORECASE)
        
        # 移除所有包含"答案"的行（各种格式）
        # 格式1: 答案是X / 答案：X / 答案:X
        content = re.sub(r'\n?[^\n]*答案\s*[是为：:]\s*[A-Da-d\u4e00-\u9fa5]+[^\n]*', '', content)
        # 格式2: 【答案】X / 【答案：X】
        content = re.sub(r'\n?\s*【\s*答案[^】]*】[^\n]*', '', content)
        # 格式3: 正确答案/参考答案
        content = re.sub(r'\n?[^\n]*正确答案[^\n]*', '', content)
        content = re.sub(r'\n?[^\n]*参考答案[^\n]*', '', content)
        # 格式4: Answer: X (英文)
        content = re.sub(r'\n?[^\n]*Answer\s*[:：]\s*[A-Da-d][^\n]*', '', content, flags=re.IGNORECASE)
        
        # 移除所有包含"解析"、"详解"、"解释"、"分析"的行和段落
        # 这些词汇通常后面跟着详细解析内容
        answer_keywords = ['解析', '详解', '解释', '分析', '解题思路', '思路点拨', '答案解析', '试题分析', '题目分析']
        for keyword in answer_keywords:
            # 移除【关键词】开头的段落
            content = re.sub(r'\n?\s*【\s*' + keyword + r'[^】]*】[\s\S]*?(?=\n\s*【|\n\s*\d+\.|\n\s*第|\Z)', '', content)
            # 移除"关键词："开头的段落
            content = re.sub(r'\n?\s*' + keyword + r'\s*[：:][\s\S]*?(?=\n\s*【|\n\s*\d+\.|\n\s*第|\Z)', '', content)
            # 移除包含关键词的单独行
            content = re.sub(r'\n?[^\n]*' + keyword + r'[^\n]*', '', content)
        
        # 移除答案与解析合并格式
        content = re.sub(r'\n?\s*【\s*答案与解析[^】]*】[\s\S]*?(?=\n\s*【|\n\s*\d+\.|\n\s*第|\Z)', '', content)
        content = re.sub(r'\n?\s*答案与解析[\s\S]*?(?=\n\s*【|\n\s*\d+\.|\n\s*第|\Z)', '', content)
        
        # 移除带括号的解析格式 (解析)、（解析）
        content = re.sub(r'\n?\s*[\(（]解析[\)）][：:]?[\s\S]*?(?=\n\s*【|\n\s*\d+\.|\n\s*第|\Z)', '', content)
        
        # 移除"见解析"、"详见解析"等引用
        content = re.sub(r'\n?[^\n]*(见|详见|参见|参考)[^\n]*解析[^\n]*', '', content)
        
        # 清理多余空行
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        return content.strip()
    
    def format_question_content(content, q_type, question_no):
        """格式化题目内容"""
        # 清理内容
        content = clean_question_content(content, q_type)
        
        # 如果是写作题，添加答题区域
        if q_type == 'writing':
            return f'''        <div class="question writing-question">
            <div class="question-content">{content}</div>
            <div class="writing-area"></div>
        </div>
'''
        
        # 其他题型正常显示
        return f'''        <div class="question">
            <span class="question-no">{question_no}.</span>
            <div class="question-content">{content.replace(chr(10), '<br>')}</div>
        </div>
'''
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{paper.paper_name}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: 'SimSun', '宋体', serif; 
            line-height: 1.8; 
            padding: 40px;
            max-width: 800px;
            margin: 0 auto;
            color: #333;
        }}
        .paper-header {{
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 2px solid #333;
        }}
        .paper-title {{ font-size: 22px; font-weight: bold; margin-bottom: 10px; }}
        .paper-info {{ font-size: 14px; color: #666; }}
        .student-info {{
            margin: 20px 0;
            padding: 15px;
            background: #f5f5f5;
            border-radius: 5px;
        }}
        .student-info span {{ margin-right: 30px; }}
        .section {{
            margin: 30px 0;
            page-break-inside: avoid;
        }}
        .section-title {{
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 15px;
            padding: 10px;
            background: #e8e8e8;
        }}
        .section-notice {{
            font-size: 13px;
            color: #666;
            margin-bottom: 15px;
            padding: 8px;
            background: #fffbe6;
            border-left: 3px solid #faad14;
        }}
        .question {{
            margin: 15px 0;
            padding: 12px 0;
            border-bottom: 1px dashed #ddd;
        }}
        .question-no {{ font-weight: bold; margin-right: 5px; }}
        .question-content {{ margin: 8px 0; line-height: 1.9; }}
        .question-options {{ margin-left: 25px; }}
        .writing-question {{ margin: 20px 0; }}
        .writing-area {{
            width: 100%;
            min-height: 250px;
            border: 1px solid #ccc;
            margin-top: 15px;
            padding: 10px;
            background: #fefefe;
        }}
        .notice {{
            font-size: 12px;
            color: #666;
            margin: 20px 0;
            padding: 10px;
            background: #fffbe6;
            border: 1px solid #ffe58f;
        }}
        .score-info {{
            text-align: right;
            font-size: 14px;
            color: #666;
            margin-top: 5px;
        }}
        @media print {{
            body {{ padding: 20px; }}
            .section {{ page-break-inside: avoid; }}
            .writing-area {{ border: 1px solid #999; }}
        }}
    </style>
</head>
<body>
    <div class="paper-header">
        <div class="paper-title">高中英语个性化测评试卷</div>
        <div class="paper-info">一生一卷系统 | 自动生成</div>
    </div>
    
    <div class="student-info">
        <span>姓名：<u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u></span>
        <span>班级：<u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u></span>
        <span>考试时间：120分钟</span>
        <span>满分：150分</span>
    </div>
    
    <div class="notice">
        <strong>注意事项：</strong><br>
        1. 本试卷由系统根据您的学习情况智能生成。<br>
        2. 请在答题卡上作答，考试结束后只交答题卡。<br>
        3. 本试卷专为{student.name}同学定制，请勿与他人交换。
    </div>
'''
    
    # 按部分组织题目
    current_section = None
    section_question_no = 0
    listening_notice = '''    <div class="section-notice">
        做题时，先将答案标在试卷上。录音内容结束后，你将有两分钟的时间将试卷上的答案转涂到答题卡上。
    </div>
'''
    
    for sq in selected_questions:
        section = sq['section']
        if section != current_section:
            if current_section is not None:
                html += '    </div>\n'
            html += f'    <div class="section">\n'
            html += f'        <div class="section-title">{sections.get(section, section)}</div>\n'
            # 听力部分添加提示
            if section == 'listening':
                html += listening_notice
            current_section = section
            section_question_no = 0
        
        section_question_no += 1
        q = sq['question']
        html += format_question_content(q.content, section, sq['question_no'])
    
    html += '''    </div>
</body>
</html>'''
    
    return html


def generate_answer_html(paper, selected_questions):
    """生成答案解析HTML"""
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>{paper.paper_name} - 答案解析</title>
    <style>
        body {{ 
            font-family: 'SimSun', serif; 
            line-height: 1.8; 
            padding: 40px;
            max-width: 800px;
            margin: 0 auto;
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 2px solid #333;
        }}
        .section {{ margin: 20px 0; }}
        .section-title {{
            font-weight: bold;
            font-size: 16px;
            margin: 15px 0;
            padding: 8px;
            background: #f0f0f0;
        }}
        .answer-item {{
            margin: 10px 0;
            padding: 10px;
            background: #fafafa;
            border-left: 3px solid #1890ff;
        }}
        .answer-label {{ font-weight: bold; color: #1890ff; }}
        .analysis {{ margin-top: 5px; color: #666; font-size: 14px; }}
    </style>
</head>
<body>
    <div class="header">
        <h2>参考答案与解析</h2>
    </div>
'''
    
    for sq in selected_questions:
        q = sq['question']
        html += f'''    <div class="answer-item">
        <span class="answer-label">第{sq["question_no"]}题答案：</span>{q.answer or '略'}
        <div class="analysis">解析：{q.analysis or '略'}</div>
    </div>
'''
    
    html += '''</body>
</html>'''
    
    return html


def generate_paper_preview_html(paper):
    """生成试卷预览HTML"""
    questions = json.loads(paper.questions) if paper.questions else []
    
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>试卷预览</title>
    <style>
        body {{ 
            font-family: 'SimSun', serif; 
            line-height: 1.8; 
            padding: 20px;
            background: #f5f5f5;
        }}
        .paper-container {{
            max-width: 800px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        .header {{ text-align: center; margin-bottom: 30px; }}
        .question {{ margin: 15px 0; padding: 10px; border-bottom: 1px dashed #ddd; }}
    </style>
</head>
<body>
    <div class="paper-container">
        <div class="header">
            <h1>{paper.paper_name}</h1>
            <p>题目数量：{paper.question_count} | 目标难度：{float(paper.target_difficulty):.2f}</p>
        </div>
        <div class="content">
            {paper.html_content}
        </div>
    </div>
</body>
</html>'''


def save_paper_html_files(paper, student):
    """保存试卷和答案HTML文件到磁盘"""
    # 确保输出目录存在
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(ANSWER_DIR, exist_ok=True)
    
    # 生成文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = student.name.replace(' ', '_') if student else 'unknown'
    paper_filename = f'{safe_name}_个性化试卷_{timestamp}.html'
    answer_filename = f'{safe_name}_答案解析_{timestamp}.html'
    
    # 保存试卷HTML
    paper_path = os.path.join(OUTPUT_DIR, paper_filename)
    with open(paper_path, 'w', encoding='utf-8') as f:
        f.write(paper.html_content)
    
    # 保存答案HTML
    answer_path = os.path.join(ANSWER_DIR, answer_filename)
    with open(answer_path, 'w', encoding='utf-8') as f:
        f.write(paper.answer_content)
    
    return paper_path, answer_path
