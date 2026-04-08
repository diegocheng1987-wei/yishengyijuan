# -*- coding: utf-8 -*-
"""
试卷分析评估API
"""
from flask import Blueprint, request, render_template, make_response
from app.api import api_response, handle_errors
from app.models import GeneratedPaper, Student, PaperAnalysis, QuestionScore
from app import db
import json

analysis_bp = Blueprint('analysis', __name__)


@analysis_bp.route('/submit', methods=['POST'])
@handle_errors
def submit_answers():
    """提交学生答卷"""
    data = request.get_json()
    paper_id = data.get('paper_id')
    student_id = data.get('student_id')
    answers = data.get('answers', {})
    
    paper = GeneratedPaper.query.get_or_404(paper_id)
    
    # 计算得分
    from app.services.analysis_service import calculate_scores
    result = calculate_scores(paper, answers)
    
    # 更新试卷状态
    paper.status = 'submitted'
    paper.is_submitted = True
    db.session.commit()
    
    return api_response(result, '答卷提交成功')


@analysis_bp.route('/papers/<int:paper_id>', methods=['GET'])
@handle_errors
def analyze_paper(paper_id):
    """获取试卷分析结果"""
    paper = GeneratedPaper.query.get_or_404(paper_id)
    
    # 检查是否已有分析结果
    analysis = PaperAnalysis.query.filter_by(paper_id=paper_id).first()
    
    if not analysis:
        # 执行分析
        from app.services.analysis_service import analyze_paper_result
        analysis = analyze_paper_result(paper)
    
    return api_response(analysis.to_dict())


@analysis_bp.route('/students/<int:student_id>', methods=['GET'])
@handle_errors
def analyze_student(student_id):
    """获取学生分析报告"""
    student = Student.query.get_or_404(student_id)
    
    from app.services.analysis_service import generate_student_report
    report = generate_student_report(student)
    
    return api_response(report)


@analysis_bp.route('/students/<int:student_id>/report-html', methods=['GET'])
@handle_errors
def export_student_report_html(student_id):
    """导出学生学情分析报告HTML文件"""
    student = Student.query.get_or_404(student_id)
    
    from app.services.analysis_service import generate_student_report_html
    file_path = generate_student_report_html(student)
    
    return api_response({
        'file_path': file_path,
        'message': f'{student.name}的学情分析报告已生成'
    })


@analysis_bp.route('/classes/<class_name>/report-html', methods=['GET'])
@handle_errors
def export_class_report_html(class_name):
    """导出班级学情分析报告HTML文件"""
    from app.services.analysis_service import generate_class_report_html
    file_path = generate_class_report_html(class_name)
    
    if file_path:
        return api_response({
            'file_path': file_path,
            'message': f'{class_name}班级学情分析报告已生成'
        })
    else:
        return api_response(None, '班级不存在或无学生数据', 404)


@analysis_bp.route('/classes/<int:class_id>', methods=['GET'])
@handle_errors
def analyze_class(class_id):
    """获取班级分析报告"""
    from app.services.analysis_service import generate_class_report
    report = generate_class_report(class_id)
    
    return api_response(report)


@analysis_bp.route('/report/<int:paper_id>/export', methods=['GET'])
@handle_errors
def export_analysis_html(paper_id):
    """导出试卷分析报告HTML文件"""
    paper = GeneratedPaper.query.get_or_404(paper_id)
    analysis = PaperAnalysis.query.filter_by(paper_id=paper_id).first()
    
    if not analysis:
        from app.services.analysis_service import analyze_paper_result
        analysis = analyze_paper_result(paper)
    
    # 保存HTML文件
    from app.services.analysis_service import save_analysis_html_file
    student = Student.query.get(paper.student_id)
    file_path = save_analysis_html_file(analysis, student)
    
    return api_response({
        'file_path': file_path,
        'message': '试卷分析报告已导出'
    })


@analysis_bp.route('/errors', methods=['GET'])
@handle_errors
def get_error_statistics():
    """获取错题统计"""
    student_id = request.args.get('student_id', type=int)
    knowledge_id = request.args.get('knowledge_id', type=int)
    
    query = QuestionScore.query.filter(QuestionScore.is_correct == False)
    
    if student_id:
        query = query.filter(QuestionScore.student_id == student_id)
    
    errors = query.limit(100).all()
    
    # 统计错误类型
    from app.services.analysis_service import categorize_errors
    error_stats = categorize_errors(errors)
    
    return api_response(error_stats)


@analysis_bp.route('/report/<int:paper_id>', methods=['GET'])
@handle_errors
def get_report_html(paper_id):
    """获取分析报告HTML"""
    paper = GeneratedPaper.query.get_or_404(paper_id)
    analysis = PaperAnalysis.query.filter_by(paper_id=paper_id).first()
    
    if not analysis:
        from app.services.analysis_service import analyze_paper_result
        analysis = analyze_paper_result(paper)
    
    # 生成HTML报告
    from app.services.analysis_service import generate_analysis_html
    html = generate_analysis_html(analysis)
    
    return html


@analysis_bp.route('/dashboard', methods=['GET'])
@handle_errors
def get_dashboard():
    """获取分析仪表盘数据"""
    # 学生总数
    student_count = Student.query.count()
    
    # 试卷总数
    paper_count = GeneratedPaper.query.count()
    
    # 已提交试卷
    submitted_count = GeneratedPaper.query.filter(GeneratedPaper.is_submitted == True).count()
    
    # 平均分统计
    avg_score = db.session.query(
        db.func.avg(PaperAnalysis.total_score)
    ).scalar() or 0
    
    # 各能力层级平均得分
    from app.services.analysis_service import get_ability_statistics
    ability_stats = get_ability_statistics()
    
    return api_response({
        'student_count': student_count,
        'paper_count': paper_count,
        'submitted_count': submitted_count,
        'avg_score': float(avg_score),
        'ability_stats': ability_stats
    })


# ============ 试卷质量评估API ============

@analysis_bp.route('/quality/<int:paper_id>', methods=['GET'])
@handle_errors
def evaluate_paper_quality(paper_id):
    """评估试卷质量 - 科学性、针对性、创新性、信效度"""
    paper = GeneratedPaper.query.get_or_404(paper_id)
    
    # 获取学生信息（如果有的话）
    student = None
    if paper.student_id:
        student = Student.query.get(paper.student_id)
    
    # 执行评估
    from app.services.paper_evaluation_service import evaluate_paper_quality
    evaluation = evaluate_paper_quality(paper, student)
    
    return api_response(evaluation)


@analysis_bp.route('/quality/<int:paper_id>/report', methods=['GET'])
@handle_errors
def get_quality_report_page(paper_id):
    """获取试卷质量评估报告页面"""
    paper = GeneratedPaper.query.get_or_404(paper_id)
    
    # 获取学生信息
    student = None
    if paper.student_id:
        student = Student.query.get(paper.student_id)
    
    # 执行评估
    from app.services.paper_evaluation_service import evaluate_paper_quality
    evaluation = evaluate_paper_quality(paper, student)
    
    return render_template('paper_quality_report.html', 
                          paper=paper, 
                          student=student,
                          evaluation=evaluation)


@analysis_bp.route('/quality/<int:paper_id>/export', methods=['GET'])
@handle_errors
def export_quality_report_html(paper_id):
    """导出试卷质量评估报告HTML文件"""
    paper = GeneratedPaper.query.get_or_404(paper_id)
    
    # 获取学生信息
    student = None
    if paper.student_id:
        student = Student.query.get(paper.student_id)
    
    # 执行评估
    from app.services.paper_evaluation_service import evaluate_paper_quality, generate_evaluation_report
    evaluation = evaluate_paper_quality(paper, student)
    
    # 生成HTML报告
    html_content = generate_quality_report_html(paper, student, evaluation)
    
    # 保存文件
    import os
    from datetime import datetime
    report_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output', 'reports')
    os.makedirs(report_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'试卷质量评估报告_{paper_id}_{timestamp}.html'
    file_path = os.path.join(report_dir, filename)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return api_response({
        'file_path': file_path,
        'message': '试卷质量评估报告已导出'
    })


def generate_quality_report_html(paper, student, evaluation):
    """生成试卷质量评估报告HTML"""
    from datetime import datetime
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>试卷质量评估报告</title>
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
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        .header h1 {{ font-size: 28px; margin-bottom: 10px; }}
        .header .subtitle {{ opacity: 0.9; font-size: 14px; }}
        .overall-score {{
            background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .overall-score .score {{
            font-size: 72px;
            font-weight: bold;
        }}
        .overall-score .label {{
            font-size: 18px;
            opacity: 0.9;
        }}
        .dimensions {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
            padding: 30px;
        }}
        .dimension-card {{
            background: #f8f9fa;
            border-radius: 10px;
            padding: 25px;
            border-left: 4px solid #1890ff;
        }}
        .dimension-card.excellent {{ border-left-color: #52c41a; }}
        .dimension-card.good {{ border-left-color: #1890ff; }}
        .dimension-card.medium {{ border-left-color: #faad14; }}
        .dimension-card.need-improve {{ border-left-color: #ff4d4f; }}
        .dimension-title {{
            font-size: 18px;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }}
        .dimension-score {{
            font-size: 36px;
            font-weight: bold;
            color: #1890ff;
            margin-bottom: 15px;
        }}
        .dimension-desc {{
            font-size: 13px;
            color: #666;
            margin-bottom: 15px;
        }}
        .indicator-list {{
            list-style: none;
            padding: 0;
        }}
        .indicator-list li {{
            padding: 8px 0;
            border-bottom: 1px solid #e8e8e8;
            font-size: 14px;
            color: #555;
        }}
        .indicator-list li:last-child {{ border-bottom: none; }}
        .progress-bar {{
            height: 8px;
            background: #e8e8e8;
            border-radius: 4px;
            overflow: hidden;
            margin-top: 10px;
        }}
        .progress-fill {{
            height: 100%;
            border-radius: 4px;
            transition: width 0.3s ease;
        }}
        .progress-fill.excellent {{ background: linear-gradient(90deg, #52c41a, #73d13d); }}
        .progress-fill.good {{ background: linear-gradient(90deg, #1890ff, #40a9ff); }}
        .progress-fill.medium {{ background: linear-gradient(90deg, #faad14, #ffc53d); }}
        .progress-fill.need-improve {{ background: linear-gradient(90deg, #ff4d4f, #ff7875); }}
        .recommendations {{
            padding: 30px;
            background: #fafafa;
        }}
        .recommendations-title {{
            font-size: 18px;
            font-weight: bold;
            color: #333;
            margin-bottom: 20px;
            padding-left: 10px;
            border-left: 4px solid #722ed1;
        }}
        .recommendation-list {{
            list-style: none;
        }}
        .recommendation-list li {{
            padding: 15px;
            margin: 10px 0;
            background: white;
            border-radius: 8px;
            border-left: 3px solid #52c41a;
            font-size: 14px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        }}
        .footer {{
            text-align: center;
            padding: 20px;
            background: #f5f5f5;
            color: #666;
            font-size: 12px;
        }}
        .radar-chart {{
            width: 100%;
            height: 300px;
            margin: 20px auto;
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
            <h1>📊 试卷质量评估报告</h1>
            <div class="subtitle">科学性 · 针对性 · 创新性 · 信效度</div>
            <div class="subtitle" style="margin-top: 10px;">生成时间：{datetime.now().strftime('%Y年%m月%d日 %H:%M')}</div>
        </div>
        
        <div class="overall-score">
            <div class="label">综合评分</div>
            <div class="score">{evaluation.get('overall_score', 0)}</div>
            <div class="label">满分100分</div>
        </div>
        
        <div class="dimensions">
            {generate_dimension_cards(evaluation)}
        </div>
        
        <div class="recommendations">
            <div class="recommendations-title">💡 改进建议</div>
            <ul class="recommendation-list">
                {''.join([f'<li>{rec}</li>' for rec in evaluation.get('recommendations', ['暂无建议'])])}
            </ul>
        </div>
        
        <div class="footer">
            <p>本报告由"一生一卷系统"自动生成</p>
            <p>试卷ID: {paper.id} | 题目数量: {evaluation.get('total_questions', 0)}道</p>
        </div>
    </div>
    
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <script>
        // 渲染雷达图
        var chartDom = document.getElementById('radar-chart');
        if (chartDom) {{
            var myChart = echarts.init(chartDom);
            var option = {{
                title: {{ text: '四维评估雷达图' }},
                radar: {{
                    indicator: [
                        {{ name: '科学性', max: 100 }},
                        {{ name: '针对性', max: 100 }},
                        {{ name: '创新性', max: 100 }},
                        {{ name: '信效度', max: 100 }}
                    ]
                }},
                series: [{{
                    type: 'radar',
                    data: [{{
                        value: [
                            {evaluation['dimensions'].get('scientific', {}).get('score', 0)},
                            {evaluation['dimensions'].get('targeted', {}).get('score', 0)},
                            {evaluation['dimensions'].get('innovation', {}).get('score', 0)},
                            {evaluation['dimensions'].get('reliability_validity', {}).get('score', 0)}
                        ],
                        name: '评估得分'
                    }}]
                }}]
            }};
            myChart.setOption(option);
        }}
    </script>
</body>
</html>'''
    return html


def get_score_class(score):
    """根据分数获取样式类名"""
    if score >= 85:
        return 'excellent'
    elif score >= 70:
        return 'good'
    elif score >= 60:
        return 'medium'
    else:
        return 'need-improve'


def generate_dimension_cards(evaluation):
    """生成维度卡片HTML"""
    dimensions = evaluation.get('dimensions', {})
    cards_html = ''
    
    dimension_info = {
        'scientific': {'icon': '📚', 'name': '科学性', 'desc': '评估试题是否符合高考英语考纲要求'},
        'targeted': {'icon': '🎯', 'name': '针对性', 'desc': '评估试卷难度是否匹配学生实际水平'},
        'innovation': {'icon': '💡', 'name': '创新性', 'desc': '评估试题情境真实度和创新程度'},
        'reliability_validity': {'icon': '📊', 'name': '信效度', 'desc': '评估测试的稳定性和有效性'}
    }
    
    for dim_key, info in dimension_info.items():
        dim_data = dimensions.get(dim_key, {})
        score = dim_data.get('score', 0)
        score_class = get_score_class(score)
        
        indicators_html = '\n'.join([
            f'<li>{indicator}</li>' 
            for indicator in dim_data.get('indicators', [])
        ])
        
        cards_html += f'''
        <div class="dimension-card {score_class}">
            <div class="dimension-title">{info['icon']} {info['name']}</div>
            <div class="dimension-desc">{info['desc']}</div>
            <div class="dimension-score">{score}</div>
            <div class="progress-bar">
                <div class="progress-fill {score_class}" style="width: {score}%"></div>
            </div>
            <ul class="indicator-list">
                {indicators_html}
            </ul>
        </div>
        '''
    
    return cards_html
