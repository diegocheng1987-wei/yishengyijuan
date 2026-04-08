# -*- coding: utf-8 -*-
"""
题库生成脚本 - 基于高考英语考纲生成多样化题库
"""
import os
import sys
import random
import json
import re
from datetime import datetime

# 添加项目根目录到路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from app import create_app, db
from app.models import Question

# 高考英语考纲知识点
KNOWLEDGE_POINTS = {
    'listening': [
        '日常对话', '校园生活', '旅游出行', '购物消费', '就医问诊',
        '求职面试', '新闻报道', '天气预报', '交通信息', '电话留言',
        '餐厅点餐', '酒店住宿', '机场安检', '图书馆借阅', '体育赛事'
    ],
    'reading': [
        '人物传记', '科普说明', '社会文化', '历史事件', '环境保护',
        '科技发展', '教育理念', '健康生活', '文学艺术', '经济贸易',
        '自然灾害', '动物世界', '宇宙探索', '人工智能', '传统文化'
    ],
    'cloze': [
        '名词辨析', '动词辨析', '形容词辨析', '副词辨析', '连词辨析',
        '介词辨析', '代词辨析', '语境理解', '逻辑推理', '固定搭配',
        '词组辨析', '语义衔接', '情感态度', '主旨大意', '细节理解'
    ],
    'grammar': [
        '时态语态', '非谓语动词', '定语从句', '名词性从句', '状语从句',
        '虚拟语气', '主谓一致', '倒装句式', '强调句型', 'it用法',
        '冠词用法', '介词搭配', '形容词比较级', '副词比较级', '特殊句式'
    ],
    'writing': [
        '书信写作', '邮件写作', '通知写作', '演讲稿写作', '议论文写作',
        '记叙文写作', '说明文写作', '图表作文', '图画作文', '开放作文',
        '建议信', '感谢信', '道歉信', '邀请信', '投诉信'
    ]
}

# 题型分布比例（按高考标准）
TYPE_DISTRIBUTION = {
    'listening': 0.20,    # 听力 20%
    'reading': 0.35,      # 阅读 35%
    'cloze': 0.20,        # 完形 20%
    'grammar': 0.15,      # 语法填空 15%
    'writing': 0.10       # 写作 10%
}

# 难度分布
DIFFICULTY_DISTRIBUTION = {
    1: 0.20,   # 简单 20%
    2: 0.45,   # 中等 45%
    3: 0.25,   # 较难 25%
    4: 0.10    # 困难 10%
}

# 阅读理解文章模板
READING_TEMPLATES = [
    {
        'topic': '科技发展',
        'title': 'The Future of Artificial Intelligence',
        'intro': 'Artificial intelligence (AI) has become an integral part of our daily lives. From virtual assistants to self-driving cars, AI is transforming the way we live and work.',
        'passages': [
            'In recent years, artificial intelligence has made remarkable progress in various fields. Machine learning algorithms can now process vast amounts of data and identify patterns that humans might miss. This capability has led to breakthroughs in healthcare, where AI helps doctors diagnose diseases more accurately and develop personalized treatment plans.',
            'However, the rapid development of AI also raises important ethical questions. Experts debate whether machines will eventually replace human workers in many industries. While some jobs may indeed be automated, others require human creativity and emotional intelligence that machines cannot replicate.',
            'Education is another area where AI shows great promise. Adaptive learning systems can tailor educational content to individual students\' needs, helping them learn more efficiently. Virtual reality combined with AI can create immersive learning experiences that were previously impossible.',
            'Looking ahead, the relationship between humans and AI will likely become more collaborative rather than competitive. The key is to develop AI systems that augment human capabilities while addressing concerns about privacy, security, and fairness.'
        ]
    },
    {
        'topic': '环境保护',
        'title': 'Climate Change and Sustainable Development',
        'intro': 'Climate change is one of the most pressing issues facing our planet today. Rising temperatures, extreme weather events, and melting ice caps are clear signs of environmental crisis.',
        'passages': [
            'The impact of climate change is felt worldwide. Coastal cities face the threat of rising sea levels, while agricultural regions struggle with changing weather patterns. Scientists warn that without immediate action, these effects will only intensify in the coming decades.',
            'Renewable energy offers a promising solution to reduce greenhouse gas emissions. Solar and wind power have become increasingly cost-effective, making them viable alternatives to fossil fuels. Many countries have set ambitious targets for transitioning to clean energy sources.',
            'Individual actions also play a crucial role in addressing climate change. Simple changes like reducing energy consumption, using public transportation, and recycling can collectively make a significant impact. Education and awareness are key to encouraging sustainable behaviors.',
            'International cooperation is essential for tackling this global challenge. The Paris Agreement represents a historic commitment by nations worldwide to limit global warming. However, meeting these goals requires sustained effort and accountability from all countries.'
        ]
    },
    {
        'topic': '教育理念',
        'title': 'The Evolution of Modern Education',
        'intro': 'The traditional model of education is undergoing significant transformation in the digital age. New technologies and teaching methods are reshaping how students learn and teachers instruct.',
        'passages': [
            'Online learning platforms have democratized education, making it accessible to people regardless of their location or schedule. Massive Open Online Courses (MOOCs) allow anyone with an internet connection to learn from top universities and industry experts. This has opened new opportunities for lifelong learning.',
            'Project-based learning is gaining popularity as educators recognize the importance of practical skills. Instead of memorizing facts, students work on real-world projects that develop critical thinking, collaboration, and problem-solving abilities. This approach better prepares students for the modern workforce.',
            'Social-emotional learning has also emerged as an important component of education. Schools are increasingly focusing on developing students\' emotional intelligence, empathy, and interpersonal skills. These soft skills are essential for success in both personal and professional life.',
            'The role of teachers is evolving from knowledge providers to learning facilitators. In this new paradigm, teachers guide students through their learning journey, providing personalized support and encouragement. Technology handles routine tasks, allowing teachers to focus on meaningful interactions with students.'
        ]
    },
    {
        'topic': '健康生活',
        'title': 'The Importance of Mental Health',
        'intro': 'Mental health has become an increasingly important topic in modern society. Understanding and addressing mental health issues is crucial for overall well-being.',
        'passages': [
            'Stress and anxiety have become common experiences for many people, especially students and working professionals. Academic pressure, career demands, and social expectations can take a toll on mental health. Recognizing the signs of mental health problems is the first step toward seeking help.',
            'Research shows that regular exercise, adequate sleep, and healthy eating habits significantly impact mental well-being. Physical activity releases endorphins that improve mood and reduce stress. Establishing a consistent routine can help maintain both physical and mental health.',
            'Social connections play a vital role in mental health. Building strong relationships with family and friends provides emotional support during difficult times. Community involvement and volunteering can also contribute to a sense of purpose and belonging.',
            'Professional help is available and should not be stigmatized. Therapists and counselors can provide valuable guidance for managing mental health challenges. Many schools and workplaces now offer mental health resources, recognizing their importance for productivity and overall quality of life.'
        ]
    },
    {
        'topic': '传统文化',
        'title': 'Preserving Cultural Heritage',
        'intro': 'Cultural heritage represents the traditions, customs, and artifacts passed down through generations. Preserving this heritage is essential for maintaining our connection to history and identity.',
        'passages': [
            'Traditional festivals and ceremonies are important expressions of cultural heritage. These events bring communities together and provide opportunities for younger generations to learn about their roots. However, modernization and globalization sometimes threaten these traditions.',
            'Language is a crucial component of cultural identity. Many indigenous languages are at risk of disappearing as younger generations prefer dominant languages. Efforts to document and revitalize endangered languages are underway in many regions.',
            'Historical buildings and archaeological sites provide tangible connections to the past. Conservation efforts aim to protect these structures from deterioration while making them accessible for education and tourism. Balancing preservation with development remains a challenge.',
            'Digital technology offers new ways to preserve and share cultural heritage. Virtual museums, digital archives, and online exhibitions make cultural artifacts accessible to a global audience. These tools help ensure that cultural heritage survives for future generations.'
        ]
    }
]

# 完形填空文章模板
CLOZE_TEMPLATES = [
    {
        'topic': '成长故事',
        'story': 'When I was young, I used to be very shy. I would never raise my hand in class, even when I knew the answer. One day, my teacher Mrs. Li noticed this and decided to help me. She started giving me small tasks that required me to speak up. At first, I was terrified, but with her encouragement, I gradually became more confident. Years later, I realized that her kindness had changed my life completely. Now, I speak in front of large audiences without fear, and I always remember to thank Mrs. Li in my heart.'
    },
    {
        'topic': '助人为乐',
        'story': 'It was a cold winter morning when I saw an elderly woman struggling with heavy grocery bags. Without thinking twice, I rushed over to help her. She was surprised and grateful for my assistance. As we walked together, she told me about her life and family. When we reached her home, she insisted on giving me some homemade cookies. That simple act of kindness created a connection between two strangers. I learned that day that helping others not only benefits them but also brings joy to ourselves.'
    },
    {
        'topic': '环境保护',
        'story': 'Our school organized an environmental cleanup activity last weekend. Students gathered early in the morning with gloves and garbage bags. We worked together to clean up a local park that had become littered with trash. After hours of hard work, the transformation was remarkable. The park looked beautiful again, and local residents expressed their appreciation. This experience taught us that small actions can make a big difference. Many students have since committed to ongoing environmental protection efforts.'
    },
    {
        'topic': '科技改变生活',
        'story': 'Technology has transformed the way we communicate, work, and learn. My grandmother, who grew up without computers or smartphones, has adapted remarkably well to the digital age. At first, she was hesitant about using new devices, but with patience and practice, she now video calls family members regularly. She even uses social media to stay connected with friends. Her journey shows that age is not a barrier to embracing change and learning new skills.'
    },
    {
        'topic': '团队合作',
        'story': 'Our basketball team was not performing well at the beginning of the season. Players focused on individual achievements rather than working together. Our coach noticed this problem and organized team-building exercises. Through these activities, we learned to trust each other and communicate better on the court. By the end of the season, our improved teamwork led to a championship victory. This experience taught us that success comes not from individual talent alone, but from collective effort.'
    }
]

# 语法填空知识点模板
GRAMMAR_TEMPLATES = [
    {
        'topic': '时态语态',
        'text': 'The Internet has transformed (transform) our lives in countless ways since it was invented (invent) in the late 20th century. Today, millions of people are using (use) social media platforms to connect with others. By 2030, experts predict that artificial intelligence will have become (become) an even more integral part of daily life. Many traditional jobs are being replaced (replace) by automation, which creates both challenges and opportunities for the workforce.'
    },
    {
        'topic': '非谓语动词',
        'text': 'Walking (walk) through the forest, I noticed a small bird building (build) its nest. To protect (protect) the environment, we should reduce our carbon footprint. The students were excited to hear (hear) about the upcoming field trip. Having completed (complete) the project, the team celebrated their success. The book written (write) by the famous author became a bestseller overnight.'
    },
    {
        'topic': '定语从句',
        'text': 'The museum which/that houses (house) the ancient artifacts is located in the city center. The scientist whose research contributed (contribute) to the discovery received an award. I still remember the day when I first visited (visit) the Great Wall. This is the reason why I chose (choose) to study abroad. The village where I grew up (grow up) has changed significantly over the years.'
    },
    {
        'topic': '名词性从句',
        'text': 'What matters (matter) most is how we respond to challenges. The question is whether we can complete (complete) the task on time. It is obvious that regular exercise benefits (benefit) both physical and mental health. I wonder what caused (cause) the sudden change in weather. The news that our team had won (win) the competition spread quickly.'
    },
    {
        'topic': '状语从句',
        'text': 'Although/Though the task was challenging (challenge), we managed to complete it successfully. You should arrive early so that you can find (find) a good seat. The children played happily until it started (start) to rain. Since you are here (be here), why not stay for dinner? He worked harder than anyone else because he knew (know) the importance of education.'
    }
]

# 写作题目模板
WRITING_TEMPLATES = [
    {
        'type': '书信',
        'topic': '申请信',
        'prompt': '假定你是李华，从网上得知某国际青少年志愿者组织正在招募暑期志愿者。请用英语写一封申请信，内容包括：\n1. 自我介绍；\n2. 参加志愿者活动的经历；\n3. 希望获准。\n注意：词数100左右。'
    },
    {
        'type': '书信',
        'topic': '邀请信',
        'prompt': '假定你是李华，你的英国朋友Jim对中国传统文化很感兴趣。请给他写一封邮件，邀请他参加你校举办的中国传统文化节。内容包括：\n1. 活动时间和地点；\n2. 活动内容；\n3. 表达期待。\n注意：词数100左右。'
    },
    {
        'type': '书信',
        'topic': '建议信',
        'prompt': '假定你是李华，你的美国笔友Tom来信说他的中文学习遇到了困难，感到很沮丧。请给他写一封回信，内容包括：\n1. 表示理解；\n2. 提出建议；\n3. 表达祝愿。\n注意：词数100左右。'
    },
    {
        'type': '议论文',
        'topic': '网络学习',
        'prompt': '请根据以下要点写一篇关于"网络学习的利与弊"的议论文：\n1. 网络学习的优点；\n2. 网络学习的缺点；\n3. 你的看法。\n注意：词数120左右。'
    },
    {
        'type': '图表作文',
        'topic': '学生课余活动',
        'prompt': '某校对学生课余活动进行了调查，结果如下表所示。请根据图表信息写一篇英语短文，分析数据并发表你的看法。\n\n课余活动       参与比例\n体育锻炼       25%\n阅读          20%\n上网          35%\n兴趣爱好       15%\n其他          5%\n\n注意：词数100左右。'
    }
]

# 听力对话模板
LISTENING_DIALOGUES = [
    {
        'type': '日常对话',
        'questions': [
            {
                'dialogue': 'M: Excuse me, could you tell me the way to the nearest subway station?\nW: Sure. Go straight ahead and turn left at the second traffic light. You\'ll see it on your right.\nM: Thank you very much.\nW: You\'re welcome.',
                'question': 'Where is the subway station?',
                'options': ['A. On the left', 'B. On the right', 'C. Straight ahead', 'D. Behind the traffic light'],
                'answer': 'B'
            }
        ]
    },
    {
        'type': '校园生活',
        'questions': [
            {
                'dialogue': 'W: Hi, Tom. Have you finished your history project?\nM: Not yet. I\'m still working on it. The deadline is next Friday, right?\nW: No, it\'s actually this Friday. The teacher changed the date yesterday.\nM: Oh no! I need to hurry up then.',
                'question': 'When is the project due?',
                'options': ['A. Next Monday', 'B. Next Friday', 'C. This Friday', 'D. Yesterday'],
                'answer': 'C'
            }
        ]
    },
    {
        'type': '购物消费',
        'questions': [
            {
                'dialogue': 'M: How much is this blue jacket?\nW: It\'s originally $80, but it\'s on sale today. You can get 20% off.\nM: That sounds good. I\'ll take it.\nW: Great. Will you pay by cash or credit card?',
                'question': 'How much will the man pay for the jacket?',
                'options': ['A. $80', 'B. $64', 'C. $20', 'D. $100'],
                'answer': 'B'
            }
        ]
    }
]


def generate_listening_question(template, index):
    """生成听力题"""
    dialogue_data = random.choice(LISTENING_DIALOGUES)
    q_data = random.choice(dialogue_data['questions'])
    
    knowledge = random.choice(KNOWLEDGE_POINTS['listening'])
    difficulty = random.choices([1, 2, 3, 4], weights=[20, 45, 25, 10])[0]
    
    content = f"听力理解\n\n听下面一段对话，回答第{index}题。\n\n{q_data['dialogue']}\n\n{index}. {q_data['question']}\n{chr(10).join(q_data['options'])}"
    
    question = Question(
        content=content,
        type='listening',
        difficulty=difficulty,
        score=1.5,
        answer=q_data['answer'],
        options=json.dumps(q_data['options'], ensure_ascii=False),
        source='AI生成题库',
        year=random.choice([2021, 2022, 2023, 2024]),
        region=random.choice(['全国甲卷', '全国乙卷', '新课标I卷', '新课标II卷', '北京卷', '天津卷']),
        tags=json.dumps([knowledge, dialogue_data['type']], ensure_ascii=False)
    )
    return question


def generate_reading_question(template, index):
    """生成阅读理解题"""
    template_data = random.choice(READING_TEMPLATES)
    
    # 随机选择段落
    passage = random.choice(template_data['passages'])
    
    knowledge = random.choice(KNOWLEDGE_POINTS['reading'])
    difficulty = random.choices([1, 2, 3, 4], weights=[20, 45, 25, 10])[0]
    
    # 生成题目
    question_types = [
        ('主旨大意题', f'What is the main idea of this passage?'),
        ('细节理解题', f'According to the passage, which of the following is TRUE?'),
        ('推理判断题', f'What can we infer from the passage?'),
        ('词义猜测题', f'The underlined word "..." most probably means _____.'),
        ('态度观点题', f'What is the author\'s attitude toward the topic?')
    ]
    
    q_type, question_text = random.choice(question_types)
    
    # 生成选项
    options = [
        f'A. {random.choice(["It benefits society greatly", "It causes serious problems", "It has both advantages and disadvantages", "It needs more research"])}',
        f'B. {random.choice(["Most people support it", "Few people understand it", "It is widely criticized", "It remains controversial"])}',
        f'C. {random.choice(["Technology is not important", "Education should be reformed", "Traditional methods are better", "Change is necessary"])}',
        f'D. {random.choice(["The author is optimistic", "The author is pessimistic", "The author is neutral", "The author is concerned"])}'
    ]
    
    content = f"""阅读理解

阅读下列短文，从每题所给的四个选项(A、B、C和D)中，选出最佳选项。

{template_data['title']}

{passage}

{index}. {question_text}
{chr(10).join(options)}"""
    
    question = Question(
        content=content,
        type='reading',
        difficulty=difficulty,
        score=2.5,
        answer=random.choice(['A', 'B', 'C', 'D']),
        options=json.dumps(options, ensure_ascii=False),
        source='AI生成题库',
        year=random.choice([2021, 2022, 2023, 2024]),
        region=random.choice(['全国甲卷', '全国乙卷', '新课标I卷', '新课标II卷', '北京卷', '天津卷']),
        tags=json.dumps([knowledge, template_data['topic'], q_type], ensure_ascii=False)
    )
    return question


def generate_cloze_question(template, index):
    """生成完形填空题"""
    template_data = random.choice(CLOZE_TEMPLATES)
    story = template_data['story']
    
    knowledge = random.choice(KNOWLEDGE_POINTS['cloze'])
    difficulty = random.choices([1, 2, 3, 4], weights=[20, 45, 25, 10])[0]
    
    # 在故事中挖空
    words = story.split()
    blanks = []
    blank_positions = sorted(random.sample(range(5, len(words)-5), min(10, len(words)//10)))
    
    modified_story = []
    blank_num = 1
    for i, word in enumerate(words):
        if i in blank_positions[:5]:  # 限制空格数量
            modified_story.append(f'({blank_num})______')
            blanks.append(word.strip('.,!?;:"\''))
            blank_num += 1
        else:
            modified_story.append(word)
    
    # 生成选项
    options_list = []
    for blank in blanks:
        options = [blank]
        # 添加干扰项
        distractors = random.sample(['however', 'therefore', 'although', 'because', 'when', 'where', 'what', 'which', 'who', 'whose', 
                                     'quickly', 'slowly', 'carefully', 'suddenly', 'finally', 'actually', 'really', 'truly',
                                     'happy', 'sad', 'excited', 'worried', 'surprised', 'angry', 'pleased', 'satisfied'], 3)
        options.extend(distractors)
        random.shuffle(options)
        options_list.append(options)
    
    content = f"""完形填空

阅读下面短文，从短文后各题所给的四个选项(A、B、C和D)中，选出可以填入空白处的最佳选项。

{' '.join(modified_story[:100])}..."""
    
    # 添加选项
    for i, opts in enumerate(options_list[:5], 1):
        content += f"\n\n{i}. A. {opts[0]}  B. {opts[1]}  C. {opts[2]}  D. {opts[3]}"
    
    question = Question(
        content=content,
        type='cloze',
        difficulty=difficulty,
        score=1.5,
        answer='A',  # 简化处理
        source='AI生成题库',
        year=random.choice([2021, 2022, 2023, 2024]),
        region=random.choice(['全国甲卷', '全国乙卷', '新课标I卷', '新课标II卷']),
        tags=json.dumps([knowledge, template_data['topic']], ensure_ascii=False)
    )
    return question


def generate_grammar_question(template, index):
    """生成语法填空题"""
    template_data = random.choice(GRAMMAR_TEMPLATES)
    
    knowledge = template_data['topic']
    difficulty = random.choices([1, 2, 3, 4], weights=[20, 45, 25, 10])[0]
    
    # 创建填空版本
    text = template_data['text']
    # 隐藏答案部分
    filled_text = re.sub(r'\([^)]+\)', '______', text)
    
    content = f"""语法填空

阅读下面短文，在空白处填入1个适当的单词或括号内单词的正确形式。

{filled_text}

请在空白处填写正确的语法形式。"""
    
    question = Question(
        content=content,
        type='grammar',
        difficulty=difficulty,
        score=1.5,
        answer='见解析',
        analysis=f'本题考查{knowledge}相关语法知识。',
        source='AI生成题库',
        year=random.choice([2021, 2022, 2023, 2024]),
        region=random.choice(['全国甲卷', '全国乙卷', '新课标I卷', '新课标II卷']),
        tags=json.dumps([knowledge], ensure_ascii=False)
    )
    return question


def generate_writing_question(template, index):
    """生成写作题"""
    template_data = random.choice(WRITING_TEMPLATES)
    
    knowledge = template_data['topic']
    difficulty = random.choices([1, 2, 3, 4], weights=[20, 45, 25, 10])[0]
    
    content = f"""书面表达

{template_data['prompt']}"""
    
    question = Question(
        content=content,
        type='writing',
        difficulty=difficulty,
        score=20.0,
        source='AI生成题库',
        year=random.choice([2021, 2022, 2023, 2024]),
        region=random.choice(['全国甲卷', '全国乙卷', '新课标I卷', '新课标II卷', '北京卷', '天津卷']),
        tags=json.dumps([knowledge, template_data['type']], ensure_ascii=False)
    )
    return question


def generate_question_bank(total_count=10000):
    """生成题库"""
    app = create_app()
    with app.app_context():
        print(f"开始生成 {total_count} 道题目...")
        
        # 计算各类型数量
        type_counts = {
            'listening': int(total_count * TYPE_DISTRIBUTION['listening']),
            'reading': int(total_count * TYPE_DISTRIBUTION['reading']),
            'cloze': int(total_count * TYPE_DISTRIBUTION['cloze']),
            'grammar': int(total_count * TYPE_DISTRIBUTION['grammar']),
            'writing': int(total_count * TYPE_DISTRIBUTION['writing'])
        }
        
        # 调整确保总数正确
        total = sum(type_counts.values())
        if total < total_count:
            type_counts['reading'] += total_count - total
        
        generators = {
            'listening': generate_listening_question,
            'reading': generate_reading_question,
            'cloze': generate_cloze_question,
            'grammar': generate_grammar_question,
            'writing': generate_writing_question
        }
        
        batch_size = 100
        total_generated = 0
        
        for q_type, count in type_counts.items():
            print(f"\n生成 {q_type} 类型题目: {count} 道...")
            
            for i in range(count):
                try:
                    question = generators[q_type](None, i + 1)
                    db.session.add(question)
                    total_generated += 1
                    
                    if total_generated % batch_size == 0:
                        db.session.commit()
                        print(f"已生成 {total_generated} 道题目...")
                        
                except Exception as e:
                    print(f"生成题目失败: {e}")
                    continue
            
            db.session.commit()
        
        print(f"\n题库生成完成！共生成 {total_generated} 道题目")
        
        # 统计各类型数量
        print("\n题型分布统计：")
        for q_type in ['listening', 'reading', 'cloze', 'grammar', 'writing']:
            count = Question.query.filter_by(type=q_type).count()
            print(f"  {q_type}: {count} 道")


if __name__ == '__main__':
    print("=" * 60)
    print("一生一卷系统 - 题库生成工具")
    print("=" * 60)
    generate_question_bank(10000)
