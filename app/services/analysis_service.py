# -*- coding: utf-8 -*-
"""
试卷分析评估服务 - 数据分析和报告生成
"""
import json
import os
import numpy as np
from datetime import datetime
from app import db
from app.models import (
    GeneratedPaper, Student, PaperAnalysis, 
    QuestionScore, StudentProfile, ExamScore
)

# HTML报告输出目录
REPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output', 'reports')


def calculate_scores(paper, answers):
    """计算试卷得分"""
    questions = json.loads(paper.questions) if paper.questions else []
    
    total_score = 0
    objective_score = 0
    subjective_score = 0
    
    results = []
    
    for i, q in enumerate(questions):
        q_id = q.get('id')
        q_score = q.get('score', 1)
        correct_answer = q.get('answer', '')
        student_answer = answers.get(str(i + 1), '')
        
        is_correct = False
        earned_score = 0
        
        # 客观题判断
        if q.get('type') in ['listening', 'reading', 'cloze']:
            if student_answer.upper() == str(correct_answer).upper():
                is_correct = True
                earned_score = q_score
                objective_score += q_score
        else:
            # 主观题需要人工评分，这里给部分分
            earned_score = q_score * 0.7
            subjective_score += earned_score
        
        total_score += earned_score
        
        results.append({
            'question_no': i + 1,
            'question_id': q_id,
            'score': earned_score,
            'full_score': q_score,
            'is_correct': is_correct,
            'student_answer': student_answer,
            'correct_answer': correct_answer
        })
    
    return {
        'total_score': total_score,
        'objective_score': objective_score,
        'subjective_score': subjective_score,
        'details': results
    }


def analyze_paper_result(paper):
    """分析试卷结果"""
    # 检查是否已有分析
    existing = PaperAnalysis.query.filter_by(paper_id=paper.id).first()
    if existing:
        return existing
    
    analysis = PaperAnalysis(
        paper_id=paper.id,
        student_id=paper.student_id
    )
    
    # 获取试题和答案
    questions = json.loads(paper.questions) if paper.questions else []
    
    # 知识点分析
    knowledge_analysis = analyze_knowledge_distribution(questions)
    analysis.knowledge_analysis = json.dumps(knowledge_analysis, ensure_ascii=False)
    
    # 能力分析
    ability_analysis = analyze_ability_distribution(questions)
    analysis.ability_analysis = json.dumps(ability_analysis, ensure_ascii=False)
    
    # 错误分析
    error_analysis = analyze_error_patterns(questions)
    analysis.error_analysis = json.dumps(error_analysis, ensure_ascii=False)
    
    # 计算指标
    analysis.difficulty_coefficient = calculate_difficulty_coefficient(questions)
    analysis.reliability = 0.85  # 示例值
    analysis.validity = 0.80  # 示例值
    
    # 生成建议
    recommendations = generate_learning_recommendations(knowledge_analysis, ability_analysis)
    analysis.recommendations = json.dumps(recommendations, ensure_ascii=False)
    
    db.session.add(analysis)
    db.session.commit()
    
    return analysis


def analyze_knowledge_distribution(questions):
    """分析知识点分布"""
    knowledge_count = {
        '听力理解': 0,
        '阅读理解': 0,
        '语言知识运用': 0,
        '书面表达': 0
    }
    
    type_mapping = {
        'listening': '听力理解',
        'reading': '阅读理解',
        'cloze': '语言知识运用',
        'grammar': '语言知识运用',
        'writing': '书面表达'
    }
    
    for q in questions:
        q_type = q.get('type', 'reading')
        area = type_mapping.get(q_type, '阅读理解')
        knowledge_count[area] = knowledge_count.get(area, 0) + 1
    
    total = len(questions)
    distribution = {k: round(v / total * 100, 1) if total > 0 else 0 
                   for k, v in knowledge_count.items()}
    
    return {
        'counts': knowledge_count,
        'distribution': distribution,
        'total': total
    }


def analyze_ability_distribution(questions):
    """分析能力层级分布"""
    ability_count = {
        '记忆': 0,
        '理解': 0,
        '应用': 0,
        '分析': 0,
        '评价': 0,
        '创造': 0
    }
    
    # 根据题型推断能力层级
    for q in questions:
        q_type = q.get('type', 'reading')
        if q_type == 'listening':
            ability_count['理解'] += 1
        elif q_type == 'reading':
            ability_count['分析'] += 1
        elif q_type == 'cloze':
            ability_count['应用'] += 1
        elif q_type == 'grammar':
            ability_count['应用'] += 1
        elif q_type == 'writing':
            ability_count['创造'] += 1
    
    total = len(questions)
    return {
        'counts': ability_count,
        'distribution': {k: round(v / total * 100, 1) if total > 0 else 0 
                        for k, v in ability_count.items()}
    }


def analyze_error_patterns(questions):
    """分析错误模式"""
    return {
        'knowledge_gaps': ['定语从句', '阅读推理'],
        'common_mistakes': [
            {'type': '审题不清', 'count': 3},
            {'type': '词汇量不足', 'count': 2},
            {'type': '语法错误', 'count': 4}
        ],
        'suggestions': ['加强定语从句练习', '扩大词汇量', '多做阅读理解训练']
    }


def calculate_difficulty_coefficient(questions):
    """计算难度系数"""
    if not questions:
        return 0.5
    
    # 基于试题难度计算
    difficulties = [q.get('difficulty', 2) for q in questions]
    avg_difficulty = np.mean(difficulties)
    
    # 归一化到0-1
    coefficient = avg_difficulty / 4
    
    return round(coefficient, 3)


def generate_learning_recommendations(knowledge_analysis, ability_analysis):
    """生成学习建议"""
    recommendations = []
    
    # 基于知识点分析
    counts = knowledge_analysis.get('counts', {})
    weak_areas = [k for k, v in counts.items() if v < 5]
    
    for area in weak_areas:
        recommendations.append(f'建议加强{area}相关练习')
    
    # 基于能力分析
    ability_counts = ability_analysis.get('counts', {})
    weak_abilities = [k for k, v in ability_counts.items() if v < 3]
    
    for ability in weak_abilities:
        recommendations.append(f'建议提升{ability}能力')
    
    return recommendations[:5]


def generate_student_report(student):
    """生成学生分析报告"""
    profile = student.profile
    scores = ExamScore.query.filter_by(student_id=student.id).order_by(ExamScore.created_at.desc()).limit(5).all()
    
    report = {
        'student': {
            'id': student.id,
            'name': student.name,
            'student_no': student.student_no,
            'class_name': student.class_name
        },
        'profile': profile.to_dict() if profile else None,
        'recent_scores': [s.to_dict() for s in scores],
        'trend': [],
        'rankings': {}
    }
    
    # 成绩趋势
    if len(scores) >= 2:
        for i, score in enumerate(reversed(scores)):
            report['trend'].append({
                'exam': score.exam_name or f'考试{i+1}',
                'score': float(score.total_score or 0),
                'date': score.created_at.isoformat() if score.created_at else None
            })
    
    # 排名信息
    if scores:
        latest_score = scores[0]
        report['rankings'] = {
            'total': Student.query.count(),
            'class_rank': latest_score.class_ranking,
            'grade_rank': latest_score.ranking
        }
    
    return report


def generate_class_report(class_id):
    """生成班级分析报告"""
    # 获取班级学生
    students = Student.query.filter_by(class_id=class_id).all()
    
    if not students:
        return {'error': '班级不存在或无学生'}
    
    # 统计信息
    levels = {'优秀': 0, '良好': 0, '中等': 0, '待提高': 0}
    scores = []
    
    for student in students:
        if student.profile:
            levels[student.profile.level] = levels.get(student.profile.level, 0) + 1
            if student.profile.total_avg_score:
                scores.append(float(student.profile.total_avg_score))
    
    avg_score = np.mean(scores) if scores else 0
    std_score = np.std(scores) if scores else 0
    
    report = {
        'class_id': class_id,
        'student_count': len(students),
        'level_distribution': levels,
        'avg_score': round(avg_score, 2),
        'std_score': round(std_score, 2),
        'top_students': [],
        'need_attention': []
    }
    
    # 获取优秀学生
    top_profiles = sorted(
        [s for s in students if s.profile],
        key=lambda x: float(x.profile.total_avg_score or 0),
        reverse=True
    )[:5]
    
    report['top_students'] = [
        {'name': s.name, 'score': float(s.profile.total_avg_score or 0)}
        for s in top_profiles
    ]
    
    # 需要关注的学生
    report['need_attention'] = [
        {'name': s.name, 'level': s.profile.level}
        for s in students
        if s.profile and s.profile.level == '待提高'
    ][:5]
    
    return report


def generate_analysis_html(analysis):
    """生成分析报告HTML"""
    knowledge = json.loads(analysis.knowledge_analysis) if analysis.knowledge_analysis else {}
    ability = json.loads(analysis.ability_analysis) if analysis.ability_analysis else {}
    recommendations = json.loads(analysis.recommendations) if analysis.recommendations else []
    
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>试卷分析报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: 'Microsoft YaHei', sans-serif; 
            line-height: 1.8; 
            padding: 20px;
            background: #f5f5f5;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 2px solid #1890ff;
        }}
        .header h1 {{ color: #333; font-size: 24px; }}
        .header p {{ color: #666; margin-top: 10px; }}
        .section {{
            margin: 25px 0;
            padding: 20px;
            background: #fafafa;
            border-radius: 5px;
        }}
        .section-title {{
            font-size: 18px;
            font-weight: bold;
            color: #1890ff;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 1px solid #e8e8e8;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 15px;
            margin: 15px 0;
        }}
        .stat-card {{
            background: white;
            padding: 15px;
            border-radius: 5px;
            text-align: center;
            border: 1px solid #e8e8e8;
        }}
        .stat-value {{
            font-size: 24px;
            font-weight: bold;
            color: #1890ff;
        }}
        .stat-label {{
            color: #666;
            font-size: 14px;
        }}
        .progress-bar {{
            height: 20px;
            background: #e8e8e8;
            border-radius: 10px;
            overflow: hidden;
            margin: 10px 0;
        }}
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #1890ff, #52c41a);
            border-radius: 10px;
        }}
        .recommendation-list {{
            list-style: none;
        }}
        .recommendation-list li {{
            padding: 10px;
            margin: 5px 0;
            background: white;
            border-left: 3px solid #52c41a;
            border-radius: 3px;
        }}
        .chart-placeholder {{
            height: 200px;
            background: #f0f0f0;
            border-radius: 5px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #999;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 试卷分析报告</h1>
            <p>生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="section">
            <div class="section-title">📈 总体成绩</div>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">{float(analysis.total_score or 0):.1f}</div>
                    <div class="stat-label">总分</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{float(analysis.objective_score or 0):.1f}</div>
                    <div class="stat-label">客观题得分</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{float(analysis.subjective_score or 0):.1f}</div>
                    <div class="stat-label">主观题得分</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{float(analysis.difficulty_coefficient or 0.5):.2f}</div>
                    <div class="stat-label">难度系数</div>
                </div>
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">📚 知识点分析</div>
            <div class="chart-placeholder">
                知识点掌握雷达图
            </div>
            <p style="margin-top: 15px;">
                {json.dumps(knowledge.get('distribution', {}), ensure_ascii=False)}
            </p>
        </div>
        
        <div class="section">
            <div class="section-title">💡 能力层级评估</div>
            <div class="chart-placeholder">
                能力层级分布图
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">📝 学习建议</div>
            <ul class="recommendation-list">
                {''.join(f'<li>{r}</li>' for r in recommendations)}
            </ul>
        </div>
    </div>
</body>
</html>'''


def get_ability_statistics():
    """获取能力层级统计"""
    profiles = StudentProfile.query.all()
    
    stats = {
        '记忆': [],
        '理解': [],
        '应用': [],
        '分析': [],
        '评价': [],
        '创造': []
    }
    
    for profile in profiles:
        if profile.ability_level:
            ability = json.loads(profile.ability_level)
            for key in stats:
                if key in ability:
                    stats[key].append(ability[key])
    
    return {
        key: round(np.mean(values), 3) if values else 0
        for key, values in stats.items()
    }


def categorize_errors(errors):
    """分类统计错误"""
    categories = {
        '知识缺失': 0,
        '审题失误': 0,
        '计算错误': 0,
        '时间不足': 0,
        '其他': 0
    }
    
    for error in errors:
        # 简单分类逻辑
        categories['其他'] += 1
    
    return categories


def save_analysis_html_file(analysis, student=None):
    """保存分析报告HTML文件到磁盘"""
    os.makedirs(REPORT_DIR, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    if student:
        safe_name = student.name.replace(' ', '_')
        filename = f'{safe_name}_学情分析报告_{timestamp}.html'
    else:
        filename = f'试卷分析报告_{timestamp}.html'
    
    file_path = os.path.join(REPORT_DIR, filename)
    html_content = generate_analysis_html(analysis)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return file_path


def generate_student_report_html(student):
    """生成学生学情分析报告HTML文件"""
    profile = student.profile
    scores = ExamScore.query.filter_by(student_id=student.id).order_by(ExamScore.created_at.desc()).limit(10).all()
    
    # 计算统计数据
    score_list = [float(s.total_score or 0) for s in scores if s.total_score]
    avg_score = np.mean(score_list) if score_list else 0
    max_score = max(score_list) if score_list else 0
    min_score = min(score_list) if score_list else 0
    trend = 'up' if len(score_list) >= 2 and score_list[0] > score_list[-1] else 'down' if len(score_list) >= 2 else 'stable'
    
    # 能力分析
    ability_data = {}
    if profile and profile.ability_level:
        ability_data = json.loads(profile.ability_level)
    
    # 弱项分析
    weak_points = []
    if profile and profile.weak_points:
        weak_points = json.loads(profile.weak_points)
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{student.name} - 学情分析报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: 'Microsoft YaHei', 'SimHei', sans-serif; 
            line-height: 1.8; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{ font-size: 28px; margin-bottom: 10px; }}
        .header .subtitle {{ opacity: 0.9; font-size: 14px; }}
        .student-card {{
            display: flex;
            justify-content: center;
            gap: 40px;
            padding: 20px;
            background: #f0f5ff;
        }}
        .student-info {{ text-align: center; }}
        .student-info .label {{ font-size: 12px; color: #666; }}
        .student-info .value {{ font-size: 18px; font-weight: bold; color: #333; }}
        .section {{
            padding: 25px;
            border-bottom: 1px solid #f0f0f0;
        }}
        .section:last-child {{ border-bottom: none; }}
        .section-title {{
            font-size: 18px;
            font-weight: bold;
            color: #333;
            margin-bottom: 20px;
            padding-left: 10px;
            border-left: 4px solid #1890ff;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 15px;
        }}
        .stat-card {{
            background: linear-gradient(135deg, #f6f8fc 0%, #e9ecef 100%);
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        .stat-value {{
            font-size: 28px;
            font-weight: bold;
            color: #1890ff;
        }}
        .stat-label {{
            font-size: 13px;
            color: #666;
            margin-top: 5px;
        }}
        .level-badge {{
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 14px;
        }}
        .level-excellent {{ background: #d4edda; color: #155724; }}
        .level-good {{ background: #cce5ff; color: #004085; }}
        .level-medium {{ background: #fff3cd; color: #856404; }}
        .level-need-improve {{ background: #f8d7da; color: #721c24; }}
        .ability-chart {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 15px;
        }}
        .ability-item {{
            flex: 1;
            min-width: 120px;
            background: #f5f5f5;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
        }}
        .ability-name {{ font-size: 13px; color: #666; margin-bottom: 8px; }}
        .ability-bar {{
            height: 8px;
            background: #e8e8e8;
            border-radius: 4px;
            overflow: hidden;
        }}
        .ability-fill {{
            height: 100%;
            background: linear-gradient(90deg, #1890ff, #52c41a);
            border-radius: 4px;
        }}
        .ability-value {{ font-size: 16px; font-weight: bold; color: #333; margin-top: 5px; }}
        .trend-chart {{
            height: 200px;
            background: #fafafa;
            border-radius: 8px;
            padding: 20px;
            position: relative;
        }}
        .trend-line {{
            display: flex;
            align-items: flex-end;
            height: 150px;
            gap: 20px;
            justify-content: center;
        }}
        .trend-bar {{
            width: 40px;
            background: linear-gradient(180deg, #1890ff, #69c0ff);
            border-radius: 5px 5px 0 0;
            position: relative;
        }}
        .trend-bar::after {{
            content: attr(data-score);
            position: absolute;
            top: -25px;
            left: 50%;
            transform: translateX(-50%);
            font-size: 12px;
            font-weight: bold;
            color: #1890ff;
        }}
        .recommendations {{
            list-style: none;
        }}
        .recommendations li {{
            padding: 12px 15px;
            margin: 8px 0;
            background: #f6ffed;
            border-left: 3px solid #52c41a;
            border-radius: 0 8px 8px 0;
            font-size: 14px;
        }}
        .weak-points {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }}
        .weak-point-tag {{
            background: #fff2e8;
            color: #d4380d;
            padding: 6px 15px;
            border-radius: 15px;
            font-size: 13px;
        }}
        .footer {{
            text-align: center;
            padding: 20px;
            background: #f5f5f5;
            color: #666;
            font-size: 12px;
        }}
        @media print {{
            body {{ background: white; padding: 0; }}
            .container {{ box-shadow: none; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 学情分析报告</h1>
            <div class="subtitle">一生一卷系统 | 自动生成 | {datetime.now().strftime('%Y年%m月%d日 %H:%M')}</div>
        </div>
        
        <div class="student-card">
            <div class="student-info">
                <div class="label">姓名</div>
                <div class="value">{student.name}</div>
            </div>
            <div class="student-info">
                <div class="label">学号</div>
                <div class="value">{student.student_no}</div>
            </div>
            <div class="student-info">
                <div class="label">班级</div>
                <div class="value">{student.class_name or '-'}</div>
            </div>
            <div class="student-info">
                <div class="label">等级</div>
                <div class="value">
                    <span class="level-badge level-{'excellent' if profile and profile.level == '优秀' else 'good' if profile and profile.level == '良好' else 'medium' if profile and profile.level == '中等' else 'need-improve'}">
                        {profile.level if profile and profile.level else '未评定'}
                    </span>
                </div>
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">📈 成绩概览</div>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">{avg_score:.1f}</div>
                    <div class="stat-label">平均分</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{max_score:.0f}</div>
                    <div class="stat-label">最高分</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{min_score:.0f}</div>
                    <div class="stat-label">最低分</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{len(scores)}</div>
                    <div class="stat-label">考试次数</div>
                </div>
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">📉 成绩趋势</div>
            <div class="trend-chart">
                <div class="trend-line">
                    {''.join([f'<div class="trend-bar" style="height: {min(float(s.total_score or 0) / 150 * 100, 100)}%" data-score="{float(s.total_score or 0):.0f}"></div>' for s in reversed(scores[:8])])}
                </div>
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">🎯 能力分析</div>
            <div class="ability-chart">
                <div class="ability-item">
                    <div class="ability-name">听力</div>
                    <div class="ability-bar"><div class="ability-fill" style="width: {ability_data.get('听力', 60)}%"></div></div>
                    <div class="ability-value">{ability_data.get('听力', 60)}%</div>
                </div>
                <div class="ability-item">
                    <div class="ability-name">阅读</div>
                    <div class="ability-bar"><div class="ability-fill" style="width: {ability_data.get('阅读', 60)}%"></div></div>
                    <div class="ability-value">{ability_data.get('阅读', 60)}%</div>
                </div>
                <div class="ability-item">
                    <div class="ability-name">语法</div>
                    <div class="ability-bar"><div class="ability-fill" style="width: {ability_data.get('语法', 60)}%"></div></div>
                    <div class="ability-value">{ability_data.get('语法', 60)}%</div>
                </div>
                <div class="ability-item">
                    <div class="ability-name">写作</div>
                    <div class="ability-bar"><div class="ability-fill" style="width: {ability_data.get('写作', 60)}%"></div></div>
                    <div class="ability-value">{ability_data.get('写作', 60)}%</div>
                </div>
                <div class="ability-item">
                    <div class="ability-name">词汇</div>
                    <div class="ability-bar"><div class="ability-fill" style="width: {ability_data.get('词汇', 60)}%"></div></div>
                    <div class="ability-value">{ability_data.get('词汇', 60)}%</div>
                </div>
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">⚠️ 薄弱环节</div>
            <div class="weak-points">
                {''.join([f'<span class="weak-point-tag">{wp.get("area", "未知")}</span>' for wp in weak_points[:6]])}
                {'' if weak_points else '<span style="color: #52c41a;">暂无明显薄弱项，继续保持！</span>'}
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">💡 学习建议</div>
            <ul class="recommendations">
                <li>建议每天坚持30分钟英语听力训练，可选用高考真题听力材料</li>
                <li>扩大词汇量，重点掌握高频词汇的用法和搭配</li>
                <li>多做阅读理解练习，培养快速定位信息的能力</li>
                <li>加强语法基础，重点复习定语从句、名词性从句等难点</li>
                <li>每周练习一篇书面表达，注意文章结构和语言规范性</li>
            </ul>
        </div>
        
        <div class="footer">
            <p>本报告由"一生一卷系统"自动生成，仅供学习参考</p>
            <p>生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    </div>
</body>
</html>'''
    
    # 保存到文件
    os.makedirs(REPORT_DIR, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = student.name.replace(' ', '_')
    filename = f'{safe_name}_学情分析报告_{timestamp}.html'
    file_path = os.path.join(REPORT_DIR, filename)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    return file_path


def generate_class_report_html(class_name):
    """生成班级学情分析报告HTML文件"""
    students = Student.query.filter_by(class_name=class_name).all()
    
    if not students:
        return None
    
    # 统计数据
    levels = {'优秀': 0, '良好': 0, '中等': 0, '待提高': 0}
    scores = []
    for student in students:
        if student.profile:
            levels[student.profile.level] = levels.get(student.profile.level, 0) + 1
            if student.profile.total_avg_score:
                scores.append(float(student.profile.total_avg_score))
    
    avg_score = np.mean(scores) if scores else 0
    
    # 排序学生
    sorted_students = sorted(
        [s for s in students if s.profile],
        key=lambda x: float(x.profile.total_avg_score or 0),
        reverse=True
    )
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{class_name} - 班级学情报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Microsoft YaHei', sans-serif; background: #f0f2f5; padding: 20px; }}
        .container {{ max-width: 1000px; margin: 0 auto; background: white; border-radius: 10px; overflow: hidden; }}
        .header {{ background: linear-gradient(135deg, #722ed1 0%, #1890ff 100%); color: white; padding: 30px; text-align: center; }}
        .header h1 {{ font-size: 26px; }}
        .section {{ padding: 25px; border-bottom: 1px solid #f0f0f0; }}
        .section-title {{ font-size: 18px; font-weight: bold; color: #333; margin-bottom: 20px; border-left: 4px solid #722ed1; padding-left: 10px; }}
        .stats-row {{ display: flex; gap: 20px; flex-wrap: wrap; }}
        .stat-box {{ flex: 1; min-width: 150px; background: #f5f5f5; padding: 20px; border-radius: 8px; text-align: center; }}
        .stat-value {{ font-size: 32px; font-weight: bold; color: #1890ff; }}
        .stat-label {{ color: #666; margin-top: 5px; }}
        .level-distribution {{ display: flex; gap: 10px; margin-top: 15px; }}
        .level-item {{ flex: 1; padding: 15px; border-radius: 8px; text-align: center; }}
        .level-excellent {{ background: #d4edda; color: #155724; }}
        .level-good {{ background: #cce5ff; color: #004085; }}
        .level-medium {{ background: #fff3cd; color: #856404; }}
        .level-need {{ background: #f8d7da; color: #721c24; }}
        .student-table {{ width: 100%; border-collapse: collapse; }}
        .student-table th, .student-table td {{ padding: 12px; text-align: left; border-bottom: 1px solid #f0f0f0; }}
        .student-table th {{ background: #fafafa; font-weight: bold; }}
        .student-table tr:hover {{ background: #f5f5f5; }}
        .footer {{ text-align: center; padding: 20px; background: #f5f5f5; color: #666; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 {class_name} 班级学情报告</h1>
            <p style="margin-top: 10px; opacity: 0.9;">生成时间：{datetime.now().strftime('%Y年%m月%d日 %H:%M')}</p>
        </div>
        
        <div class="section">
            <div class="section-title">📈 班级概况</div>
            <div class="stats-row">
                <div class="stat-box">
                    <div class="stat-value">{len(students)}</div>
                    <div class="stat-label">学生人数</div>
                </div>
                <div class="stat-box">
                    <div class="stat-value">{avg_score:.1f}</div>
                    <div class="stat-label">班级平均分</div>
                </div>
                <div class="stat-box">
                    <div class="stat-value">{max(scores) if scores else 0:.0f}</div>
                    <div class="stat-label">最高分</div>
                </div>
                <div class="stat-box">
                    <div class="stat-value">{min(scores) if scores else 0:.0f}</div>
                    <div class="stat-label">最低分</div>
                </div>
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">📊 等级分布</div>
            <div class="level-distribution">
                <div class="level-item level-excellent">
                    <div style="font-size: 24px; font-weight: bold;">{levels['优秀']}</div>
                    <div>优秀</div>
                </div>
                <div class="level-item level-good">
                    <div style="font-size: 24px; font-weight: bold;">{levels['良好']}</div>
                    <div>良好</div>
                </div>
                <div class="level-item level-medium">
                    <div style="font-size: 24px; font-weight: bold;">{levels['中等']}</div>
                    <div>中等</div>
                </div>
                <div class="level-item level-need">
                    <div style="font-size: 24px; font-weight: bold;">{levels['待提高']}</div>
                    <div>待提高</div>
                </div>
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">🏆 学生成绩排名（前20名）</div>
            <table class="student-table">
                <thead>
                    <tr>
                        <th>排名</th>
                        <th>姓名</th>
                        <th>学号</th>
                        <th>等级</th>
                        <th>平均分</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join([f'<tr><td>{i+1}</td><td>{s.name}</td><td>{s.student_no}</td><td>{s.profile.level}</td><td>{float(s.profile.total_avg_score or 0):.1f}</td></tr>' for i, s in enumerate(sorted_students[:20])])}
                </tbody>
            </table>
        </div>
        
        <div class="footer">
            <p>本报告由"一生一卷系统"自动生成</p>
        </div>
    </div>
</body>
</html>'''
    
    # 保存到文件
    os.makedirs(REPORT_DIR, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_class_name = class_name.replace(' ', '_').replace('/', '_')
    filename = f'{safe_class_name}_班级学情报告_{timestamp}.html'
    file_path = os.path.join(REPORT_DIR, filename)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    return file_path
