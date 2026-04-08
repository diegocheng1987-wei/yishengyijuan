# -*- coding: utf-8 -*-
"""
试卷质量评估服务 - 科学性、针对性、创新性、信效度评估
"""
import json
import math
import numpy as np
from datetime import datetime
from app import db
from app.models import Question, GeneratedPaper, Student, StudentProfile


class PaperEvaluationService:
    """试卷质量评估服务"""
    
    # 高考英语考纲知识点权重
    SYLLABUS_WEIGHTS = {
        'listening': {'weight': 0.20, 'points': ['日常对话', '信息获取', '推理判断', '主旨大意']},
        'reading': {'weight': 0.35, 'points': ['细节理解', '推理判断', '主旨大意', '词义猜测', '观点态度']},
        'cloze': {'weight': 0.20, 'points': ['词汇辨析', '语境理解', '逻辑推理', '固定搭配']},
        'grammar': {'weight': 0.15, 'points': ['时态语态', '非谓语动词', '从句', '特殊句式']},
        'writing': {'weight': 0.10, 'points': ['内容完整', '语言准确', '结构清晰', '表达流畅']}
    }
    
    # 难度等级描述
    DIFFICULTY_LEVELS = {
        1: '简单',
        2: '中等',
        3: '较难',
        4: '困难'
    }
    
    def __init__(self):
        pass
    
    def evaluate_paper(self, paper, student=None):
        """
        评估试卷质量
        返回四个维度的评分和详细分析
        """
        questions = json.loads(paper.questions) if paper.questions else []
        
        if not questions:
            return {
                'error': '试卷无题目',
                'scores': {}
            }
        
        evaluation = {
            'paper_id': paper.id,
            'student_id': student.id if student else None,
            'total_questions': len(questions),
            'evaluation_time': datetime.now().isoformat(),
            'dimensions': {},
            'overall_score': 0,
            'recommendations': []
        }
        
        # 1. 科学性评估（试题符合考纲）
        scientific_result = self._evaluate_scientific(questions)
        evaluation['dimensions']['scientific'] = scientific_result
        
        # 2. 针对性评估（难度匹配学生水平）
        targeted_result = self._evaluate_targeted(questions, student)
        evaluation['dimensions']['targeted'] = targeted_result
        
        # 3. 创新性评估（情境真实度）
        innovation_result = self._evaluate_innovation(questions)
        evaluation['dimensions']['innovation'] = innovation_result
        
        # 4. 信效度评估（测试稳定性）
        reliability_result = self._evaluate_reliability_validity(questions)
        evaluation['dimensions']['reliability_validity'] = reliability_result
        
        # 计算总体评分
        weights = {'scientific': 0.30, 'targeted': 0.30, 'innovation': 0.20, 'reliability_validity': 0.20}
        overall_score = sum(
            evaluation['dimensions'][dim]['score'] * weights[dim]
            for dim in weights
        )
        evaluation['overall_score'] = round(overall_score, 2)
        
        # 生成建议
        evaluation['recommendations'] = self._generate_recommendations(evaluation)
        
        return evaluation
    
    def _evaluate_scientific(self, questions):
        """
        科学性评估 - 试题是否符合高考英语考纲
        
        评估指标：
        1. 题型分布是否符合考纲比例
        2. 知识点覆盖是否全面
        3. 试题格式是否规范
        4. 分值设置是否合理
        """
        result = {
            'name': '科学性',
            'description': '评估试题是否符合高考英语考纲要求',
            'score': 0,
            'details': {},
            'indicators': []
        }
        
        # 1. 题型分布评估
        type_distribution = {}
        for q in questions:
            q_type = q.get('type', 'reading')
            type_distribution[q_type] = type_distribution.get(q_type, 0) + 1
        
        total = len(questions)
        type_score = 0
        type_details = {}
        
        for q_type, expected_weight in TYPE_DISTRIBUTION.items():
            actual_ratio = type_distribution.get(q_type, 0) / total if total > 0 else 0
            deviation = abs(actual_ratio - expected_weight)
            
            # 偏差越小，得分越高
            type_score += max(0, 1 - deviation * 5)  # 偏差20%扣1分
            
            type_details[q_type] = {
                'count': type_distribution.get(q_type, 0),
                'actual_ratio': round(actual_ratio * 100, 1),
                'expected_ratio': round(expected_weight * 100, 1),
                'deviation': round(deviation * 100, 1)
            }
        
        type_score = type_score / len(TYPE_DISTRIBUTION) * 100
        
        # 2. 知识点覆盖评估
        knowledge_coverage = self._check_knowledge_coverage(questions)
        knowledge_score = knowledge_coverage['coverage_rate'] * 100
        
        # 3. 试题格式规范性
        format_score = self._check_format_compliance(questions)
        
        # 4. 分值设置合理性
        score_rationality = self._check_score_rationality(questions)
        
        # 综合科学性得分
        result['score'] = round(type_score * 0.4 + knowledge_score * 0.3 + format_score * 0.15 + score_rationality * 0.15, 2)
        
        result['details'] = {
            'type_distribution': type_details,
            'knowledge_coverage': knowledge_coverage,
            'format_score': round(format_score, 2),
            'score_rationality': round(score_rationality, 2)
        }
        
        # 添加指标说明
        result['indicators'] = [
            f"题型分布符合度: {round(type_score, 1)}分",
            f"知识点覆盖率: {round(knowledge_score, 1)}%",
            f"格式规范性: {round(format_score, 1)}分",
            f"分值合理性: {round(score_rationality, 1)}分"
        ]
        
        return result
    
    def _evaluate_targeted(self, questions, student=None):
        """
        针对性评估 - 难度是否匹配学生水平
        
        评估指标：
        1. 整体难度与学生能力匹配度
        2. 难度梯度设置是否合理
        3. 弱项知识点强化程度
        4. 题目挑战性适中
        """
        result = {
            'name': '针对性',
            'description': '评估试卷难度是否匹配学生实际水平',
            'score': 0,
            'details': {},
            'indicators': []
        }
        
        # 计算试卷整体难度
        difficulties = [q.get('difficulty', 2) for q in questions]
        avg_difficulty = np.mean(difficulties) if difficulties else 2
        difficulty_std = np.std(difficulties) if len(difficulties) > 1 else 0
        
        # 学生水平评估
        student_level = 2  # 默认中等水平
        if student and student.profile:
            student_level = self._get_student_level_from_profile(student.profile)
        
        # 难度匹配度评分
        difficulty_match = 1 - min(abs(avg_difficulty - student_level) / 3, 1)
        match_score = difficulty_match * 100
        
        # 难度梯度评估（难度应该有一定分布）
        gradient_score = self._evaluate_difficulty_gradient(difficulties)
        
        # 弱项针对性评估
        weak_point_score = self._evaluate_weak_point_targeting(questions, student)
        
        # 挑战性评估
        challenge_score = self._evaluate_challenge_level(questions, student_level)
        
        # 综合针对性得分
        result['score'] = round(match_score * 0.4 + gradient_score * 0.2 + weak_point_score * 0.25 + challenge_score * 0.15, 2)
        
        result['details'] = {
            'avg_difficulty': round(avg_difficulty, 2),
            'difficulty_std': round(difficulty_std, 2),
            'student_level': student_level,
            'difficulty_match': round(difficulty_match * 100, 1),
            'difficulty_distribution': {
                'easy': difficulties.count(1),
                'medium': difficulties.count(2),
                'hard': difficulties.count(3),
                'very_hard': difficulties.count(4)
            }
        }
        
        result['indicators'] = [
            f"难度匹配度: {round(match_score, 1)}分",
            f"难度梯度: {round(gradient_score, 1)}分",
            f"弱项针对性: {round(weak_point_score, 1)}分",
            f"挑战性适中: {round(challenge_score, 1)}分"
        ]
        
        return result
    
    def _evaluate_innovation(self, questions):
        """
        创新性评估 - 情境真实度和创新程度
        
        评估指标：
        1. 真实情境占比
        2. 题材新颖度
        3. 设问方式创新性
        4. 跨学科融合程度
        """
        result = {
            'name': '创新性',
            'description': '评估试题情境真实度和创新程度',
            'score': 0,
            'details': {},
            'indicators': []
        }
        
        # 真实情境关键词
        real_context_keywords = [
            '生活', '社会', '科技', '文化', '环境', '经济', '教育', '健康',
            '旅游', '体育', '艺术', '历史', '自然', '国际', '社区'
        ]
        
        # 创新题材关键词
        innovation_keywords = [
            '人工智能', '大数据', '新能源', '生物技术', '太空探索', '量子计算',
            '气候变化', '可持续发展', '元宇宙', '区块链', '自动驾驶', '智慧城市'
        ]
        
        real_context_count = 0
        innovation_count = 0
        
        for q in questions:
            content = q.get('content', '').lower()
            tags = q.get('tags', [])
            
            # 检查真实情境
            if any(kw in content for kw in real_context_keywords):
                real_context_count += 1
            
            # 检查创新题材
            if any(kw in content or kw in str(tags) for kw in innovation_keywords):
                innovation_count += 1
        
        total = len(questions)
        real_context_ratio = real_context_count / total if total > 0 else 0
        innovation_ratio = innovation_count / total if total > 0 else 0
        
        # 设问方式创新性评估
        question_style_score = self._evaluate_question_style(questions)
        
        # 跨学科融合评估
        interdisciplinary_score = self._evaluate_interdisciplinary(questions)
        
        # 综合创新性得分
        real_context_score = real_context_ratio * 100
        innovation_score = innovation_ratio * 100
        
        result['score'] = round(real_context_score * 0.35 + innovation_score * 0.25 + 
                                question_style_score * 0.2 + interdisciplinary_score * 0.2, 2)
        
        result['details'] = {
            'real_context_questions': real_context_count,
            'real_context_ratio': round(real_context_ratio * 100, 1),
            'innovation_questions': innovation_count,
            'innovation_ratio': round(innovation_ratio * 100, 1),
            'question_style_score': round(question_style_score, 2),
            'interdisciplinary_score': round(interdisciplinary_score, 2)
        }
        
        result['indicators'] = [
            f"真实情境占比: {round(real_context_score, 1)}%",
            f"创新题材占比: {round(innovation_score, 1)}%",
            f"设问创新性: {round(question_style_score, 1)}分",
            f"跨学科融合: {round(interdisciplinary_score, 1)}分"
        ]
        
        return result
    
    def _evaluate_reliability_validity(self, questions):
        """
        信效度评估 - 测试稳定性和有效性
        
        评估指标：
        1. 题目区分度
        2. 内容效度
        3. 信度系数（Cronbach's α估计）
        4. 结构效度
        """
        result = {
            'name': '信效度',
            'description': '评估测试的稳定性和有效性',
            'score': 0,
            'details': {},
            'indicators': []
        }
        
        # 1. 题目区分度评估
        discrimination_score = self._evaluate_discrimination(questions)
        
        # 2. 内容效度评估
        content_validity_score = self._evaluate_content_validity(questions)
        
        # 3. 信度估计（基于题目数量和分布）
        reliability_score = self._estimate_reliability(questions)
        
        # 4. 结构效度评估
        construct_validity_score = self._evaluate_construct_validity(questions)
        
        # 综合信效度得分
        result['score'] = round(discrimination_score * 0.25 + content_validity_score * 0.3 + 
                                reliability_score * 0.25 + construct_validity_score * 0.2, 2)
        
        result['details'] = {
            'discrimination_index': round(discrimination_score / 100, 3),
            'content_validity_index': round(content_validity_score / 100, 3),
            'reliability_estimate': round(reliability_score / 100, 3),
            'construct_validity_index': round(construct_validity_score / 100, 3)
        }
        
        result['indicators'] = [
            f"题目区分度: {round(discrimination_score, 1)}分",
            f"内容效度: {round(content_validity_score, 1)}分",
            f"信度系数: {round(reliability_score / 100, 3)}",
            f"结构效度: {round(construct_validity_score, 1)}分"
        ]
        
        return result
    
    # ========== 辅助评估方法 ==========
    
    def _check_knowledge_coverage(self, questions):
        """检查知识点覆盖情况"""
        covered_points = set()
        
        for q in questions:
            tags = q.get('tags', [])
            if isinstance(tags, str):
                tags = json.loads(tags) if tags else []
            covered_points.update(tags)
            
            # 根据题型推断知识点
            q_type = q.get('type', '')
            if q_type in self.SYLLABUS_WEIGHTS:
                covered_points.add(q_type)
        
        # 计算覆盖率
        all_points = set()
        for type_data in self.SYLLABUS_WEIGHTS.values():
            all_points.update(type_data['points'])
        
        coverage_rate = len(covered_points & all_points) / len(all_points) if all_points else 0
        
        return {
            'covered_points': list(covered_points),
            'total_points': len(all_points),
            'coverage_rate': coverage_rate
        }
    
    def _check_format_compliance(self, questions):
        """检查试题格式规范性"""
        score = 100
        
        for q in questions:
            content = q.get('content', '')
            q_type = q.get('type', '')
            
            # 检查是否有完整内容
            if len(content) < 20:
                score -= 5
            
            # 检查是否有必要的题目结构
            if q_type == 'reading' and '阅读' not in content:
                score -= 2
            if q_type == 'cloze' and '完形' not in content:
                score -= 2
            if q_type == 'grammar' and '语法' not in content:
                score -= 2
            if q_type == 'writing' and '书面' not in content:
                score -= 2
        
        return max(0, score)
    
    def _check_score_rationality(self, questions):
        """检查分值设置合理性"""
        expected_scores = {
            'listening': 1.5,
            'reading': 2.5,
            'cloze': 1.5,
            'grammar': 1.5,
            'writing': 20.0
        }
        
        score = 100
        for q in questions:
            q_type = q.get('type', '')
            actual_score = q.get('score', 0)
            expected = expected_scores.get(q_type, 2)
            
            if abs(actual_score - expected) > expected * 0.5:
                score -= 3
        
        return max(0, score)
    
    def _get_student_level_from_profile(self, profile):
        """从学生画像获取学生水平等级"""
        level_mapping = {
            '优秀': 4,
            '良好': 3,
            '中等': 2,
            '待提高': 1
        }
        return level_mapping.get(profile.level, 2)
    
    def _evaluate_difficulty_gradient(self, difficulties):
        """评估难度梯度设置"""
        if not difficulties or len(difficulties) < 3:
            return 70
        
        # 理想的难度分布：简单20%，中等45%，较难25%，困难10%
        ideal_distribution = {1: 0.20, 2: 0.45, 3: 0.25, 4: 0.10}
        
        actual_distribution = {}
        total = len(difficulties)
        for d in [1, 2, 3, 4]:
            actual_distribution[d] = difficulties.count(d) / total
        
        # 计算分布差异
        total_deviation = sum(
            abs(actual_distribution[d] - ideal_distribution[d])
            for d in [1, 2, 3, 4]
        )
        
        # 转换为分数
        score = max(0, 100 - total_deviation * 100)
        return score
    
    def _evaluate_weak_point_targeting(self, questions, student):
        """评估弱项针对性"""
        if not student or not student.profile:
            return 70
        
        # 获取学生弱项
        weak_points = []
        if student.profile.weak_points:
            weak_points = json.loads(student.profile.weak_points) if isinstance(student.profile.weak_points, str) else student.profile.weak_points
        
        if not weak_points:
            return 75
        
        # 检查题目是否覆盖弱项
        covered_weakness = 0
        for q in questions:
            tags = q.get('tags', [])
            if isinstance(tags, str):
                tags = json.loads(tags) if tags else []
            
            for weak in weak_points:
                weak_area = weak.get('area', '') if isinstance(weak, dict) else str(weak)
                if any(weak_area in str(tag) for tag in tags):
                    covered_weakness += 1
                    break
        
        coverage = covered_weakness / len(weak_points) if weak_points else 0
        return coverage * 100
    
    def _evaluate_challenge_level(self, questions, student_level):
        """评估挑战性水平"""
        difficulties = [q.get('difficulty', 2) for q in questions]
        avg_difficulty = np.mean(difficulties) if difficulties else 2
        
        # 理想情况下，试卷难度应略高于学生水平
        ideal_difficulty = student_level + 0.3
        deviation = abs(avg_difficulty - ideal_difficulty)
        
        # 偏差越小，分数越高
        score = max(0, 100 - deviation * 30)
        return score
    
    def _evaluate_question_style(self, questions):
        """评估设问方式创新性"""
        innovative_patterns = [
            '推理', '探究', '分析', '评价', '创造', '综合', '比较', '批判',
            '假设', '预测', '设计', '论证', '推断', '归纳', '演绎'
        ]
        
        innovative_count = 0
        for q in questions:
            content = q.get('content', '')
            if any(pattern in content for pattern in innovative_patterns):
                innovative_count += 1
        
        ratio = innovative_count / len(questions) if questions else 0
        return ratio * 100
    
    def _evaluate_interdisciplinary(self, questions):
        """评估跨学科融合程度"""
        interdisciplinary_keywords = [
            '物理', '化学', '生物', '历史', '地理', '政治', '数学',
            '艺术', '音乐', '体育', '技术', '科学', '社会', '经济'
        ]
        
        interdisciplinary_count = 0
        for q in questions:
            content = q.get('content', '')
            if any(kw in content for kw in interdisciplinary_keywords):
                interdisciplinary_count += 1
        
        ratio = interdisciplinary_count / len(questions) if questions else 0
        return min(ratio * 200, 100)  # 跨学科比例在30%左右最佳
    
    def _evaluate_discrimination(self, questions):
        """评估题目区分度"""
        # 基于难度分布估算区分度
        difficulties = [q.get('difficulty', 2) for q in questions]
        
        if len(set(difficulties)) < 2:
            return 60  # 难度单一，区分度较低
        
        # 有不同难度的题目，区分度较好
        difficulty_variance = np.var(difficulties) if difficulties else 0
        discrimination = min(difficulty_variance * 50 + 60, 100)
        
        return discrimination
    
    def _evaluate_content_validity(self, questions):
        """评估内容效度"""
        # 检查题目是否覆盖了考纲的主要内容领域
        covered_areas = set()
        
        for q in questions:
            q_type = q.get('type', '')
            covered_areas.add(q_type)
        
        # 应该覆盖主要题型
        expected_areas = {'listening', 'reading', 'cloze', 'grammar', 'writing'}
        coverage = len(covered_areas & expected_areas) / len(expected_areas)
        
        return coverage * 100
    
    def _estimate_reliability(self, questions):
        """估计信度系数"""
        # 基于题目数量和一致性估算信度
        n = len(questions)
        
        if n < 10:
            return 60  # 题目太少，信度较低
        elif n < 20:
            return 75
        elif n < 30:
            return 85
        else:
            return 90
        
        # 实际计算需要学生答题数据，这里使用简化估算
    
    def _evaluate_construct_validity(self, questions):
        """评估结构效度"""
        # 检查题目是否测量了预期的能力结构
        type_count = {}
        for q in questions:
            q_type = q.get('type', '')
            type_count[q_type] = type_count.get(q_type, 0) + 1
        
        # 检查各题型是否有足够代表性
        min_questions = {
            'listening': 3,
            'reading': 3,
            'cloze': 2,
            'grammar': 2,
            'writing': 1
        }
        
        valid_types = sum(
            1 for t, min_q in min_questions.items()
            if type_count.get(t, 0) >= min_q
        )
        
        score = valid_types / len(min_questions) * 100
        return score
    
    def _generate_recommendations(self, evaluation):
        """生成改进建议"""
        recommendations = []
        
        # 科学性建议
        scientific = evaluation['dimensions'].get('scientific', {})
        if scientific.get('score', 0) < 80:
            details = scientific.get('details', {})
            type_dist = details.get('type_distribution', {})
            
            for q_type, info in type_dist.items():
                deviation = info.get('deviation', 0)
                if deviation > 10:
                    recommendations.append(
                        f"建议调整{q_type}题型比例，当前{info['actual_ratio']}%，"
                        f"标准{info['expected_ratio']}%"
                    )
        
        # 针对性建议
        targeted = evaluation['dimensions'].get('targeted', {})
        if targeted.get('score', 0) < 80:
            details = targeted.get('details', {})
            match = details.get('difficulty_match', 0)
            
            if match < 70:
                avg_diff = details.get('avg_difficulty', 2)
                student_level = details.get('student_level', 2)
                
                if avg_diff > student_level:
                    recommendations.append("试卷整体难度偏高，建议增加基础题目")
                else:
                    recommendations.append("试卷整体难度偏低，建议增加有挑战性的题目")
        
        # 创新性建议
        innovation = evaluation['dimensions'].get('innovation', {})
        if innovation.get('score', 0) < 70:
            details = innovation.get('details', {})
            real_context = details.get('real_context_ratio', 0)
            
            if real_context < 50:
                recommendations.append("建议增加真实情境题目，贴近实际生活")
            
            innovation_ratio = details.get('innovation_ratio', 0)
            if innovation_ratio < 20:
                recommendations.append("建议融入更多新颖题材，如科技发展、社会热点等")
        
        # 信效度建议
        reliability = evaluation['dimensions'].get('reliability_validity', {})
        if reliability.get('score', 0) < 75:
            recommendations.append("建议增加题目数量，提高测试稳定性")
            recommendations.append("建议优化题目区分度，确保能有效区分不同水平学生")
        
        if not recommendations:
            recommendations.append("试卷整体质量良好，建议保持当前出题策略")
        
        return recommendations[:5]


# 题型分布常量
TYPE_DISTRIBUTION = {
    'listening': 0.20,
    'reading': 0.35,
    'cloze': 0.20,
    'grammar': 0.15,
    'writing': 0.10
}


def evaluate_paper_quality(paper, student=None):
    """评估试卷质量的便捷函数"""
    service = PaperEvaluationService()
    return service.evaluate_paper(paper, student)


def generate_evaluation_report(evaluation):
    """生成评估报告文本"""
    report = []
    report.append("=" * 60)
    report.append("试卷质量评估报告")
    report.append("=" * 60)
    report.append(f"\n评估时间: {evaluation.get('evaluation_time', '')}")
    report.append(f"题目总数: {evaluation.get('total_questions', 0)}")
    report.append(f"总体评分: {evaluation.get('overall_score', 0)} 分")
    report.append("\n" + "-" * 60)
    
    for dim_name, dim_data in evaluation.get('dimensions', {}).items():
        report.append(f"\n【{dim_data.get('name', dim_name)}】")
        report.append(f"得分: {dim_data.get('score', 0)} 分")
        report.append("评估指标:")
        for indicator in dim_data.get('indicators', []):
            report.append(f"  - {indicator}")
    
    report.append("\n" + "-" * 60)
    report.append("\n改进建议:")
    for i, rec in enumerate(evaluation.get('recommendations', []), 1):
        report.append(f"{i}. {rec}")
    
    return "\n".join(report)
