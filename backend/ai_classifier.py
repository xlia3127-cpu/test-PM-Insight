"""
AI分类器模块 - 使用OpenAI API或规则引擎自动分类洞察
"""
import json
import re
import config


class AIClassifier:
    """洞察分类器"""
    
    def __init__(self):
        self.use_openai = bool(config.OPENAI_API_KEY)
        if self.use_openai:
            try:
                import openai
                self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
            except Exception as e:
                print(f"OpenAI初始化失败: {e}")
                self.use_openai = False
    
    def classify(self, title, summary, source=''):
        """
        分类洞察
        返回: {"category": "", "subCategory": "", "importance": ""}
        """
        if self.use_openai:
            try:
                return self._classify_with_openai(title, summary)
            except Exception as e:
                print(f"OpenAI分类失败，使用规则分类: {e}")
                return self._classify_with_rules(title, summary, source)
        else:
            return self._classify_with_rules(title, summary, source)
    
    def _classify_with_openai(self, title, summary):
        """使用OpenAI API分类"""
        prompt = f"""请分析以下市场洞察，选择最合适的分类：

标题: {title}
摘要: {summary}

可选分类:
1. 全球AI趋势 - 全球AI技术趋势、行业报告、技术突破
2. 竞品动态 - 具体竞品公司的产品新闻(需指定子分类)
3. 竞品最新财务共享功能 - 财务共享中心相关功能
4. 竞品最新智能审核功能 - 智能审核、OCR、发票识别相关
5. 竞品最新AI相关功能 - 其他AI相关功能
6. 带来的启示 - 行业分析、趋势总结、战略建议

竞品子分类(仅竞品动态需要): SAP, Oracle, 用友BIP, 金蝶, 中兴新云, 元年, 浪潮海岳

重要程度判断:
- high: 重大发布、突破性产品、战略级更新
- medium: 常规功能更新、优化改进
- low: 小修复、细节调整

请返回JSON格式(不要包含其他内容):
{{"category": "分类名称", "subCategory": "子分类或空字符串", "importance": "high/medium/low"}}
"""
        
        response = self.client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "你是一个专业的市场分析助手，擅长对财务科技领域的信息进行分类。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=150
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # 提取JSON
        try:
            # 尝试直接解析
            result = json.loads(result_text)
        except:
            # 尝试从文本中提取JSON
            json_match = re.search(r'\{[^}]+\}', result_text)
            if json_match:
                result = json.loads(json_match.group())
            else:
                raise ValueError("无法解析AI返回结果")
        
        # 验证结果
        valid_categories = ['全球AI趋势', '竞品动态', '竞品最新财务共享功能', 
                          '竞品最新智能审核功能', '竞品最新AI相关功能', '带来的启示']
        
        if result.get('category') not in valid_categories:
            result['category'] = '竞品动态'
        
        if result.get('importance') not in ['high', 'medium', 'low']:
            result['importance'] = 'medium'
        
        return result
    
    def _classify_with_rules(self, title, summary, source=''):
        """使用规则引擎分类"""
        text = (title + ' ' + summary).lower()
        
        # 1. 判断是否为全球AI趋势
        if self._is_global_ai_trend(text, source):
            return {
                'category': '全球AI趋势',
                'subCategory': '',
                'importance': self._judge_importance(title)
            }
        
        # 2. 判断是否为带来的启示
        if self._is_insight(text):
            return {
                'category': '带来的启示',
                'subCategory': '',
                'importance': 'high'
            }
        
        # 3. 判断竞品及子分类
        competitor = self._identify_competitor(text, source)
        
        # 4. 判断功能类型
        if self._is_finance_shared_service(text):
            return {
                'category': '竞品最新财务共享功能',
                'subCategory': competitor,
                'importance': self._judge_importance(title)
            }
        
        if self._is_intelligent_audit(text):
            return {
                'category': '竞品最新智能审核功能',
                'subCategory': competitor,
                'importance': self._judge_importance(title)
            }
        
        if self._is_ai_feature(text):
            return {
                'category': '竞品最新AI相关功能',
                'subCategory': competitor,
                'importance': self._judge_importance(title)
            }
        
        # 默认为竞品动态
        return {
            'category': '竞品动态',
            'subCategory': competitor,
            'importance': self._judge_importance(title)
        }
    
    def _is_global_ai_trend(self, text, source):
        """判断是否为全球AI趋势"""
        # 来源判断
        global_sources = ['gartner', 'idc', 'forrester', 'openai', 'google', 'microsoft', '麦肯锡']
        if any(s in source.lower() for s in global_sources):
            return True
        
        # 内容判断
        global_keywords = ['行业报告', '趋势报告', '市场研究', '技术趋势', '全球AI', 'AI发展']
        if any(kw in text for kw in global_keywords):
            return True
        
        # 如果提到多个竞品，可能是趋势分析
        competitors = ['sap', 'oracle', '用友', '金蝶', '中兴', '元年', '浪潮']
        mentioned = sum(1 for c in competitors if c in text)
        if mentioned >= 3:
            return True
        
        return False
    
    def _is_insight(self, text):
        """判断是否为启示/分析"""
        insight_keywords = ['启示', '分析', '趋势', '建议', '策略', '思考', '总结', '展望']
        return any(kw in text for kw in insight_keywords)
    
    def _identify_competitor(self, text, source):
        """识别竞品"""
        competitor_map = {
            'sap': 'SAP',
            'oracle': 'Oracle',
            '用友': '用友BIP',
            'yonyou': '用友BIP',
            '金蝶': '金蝶',
            'kingdee': '金蝶',
            '中兴新云': '中兴新云',
            'ztccloud': '中兴新云',
            '元年': '元年',
            'yuannian': '元年',
            '浪潮': '浪潮海岳',
            'inspur': '浪潮海岳'
        }
        
        # 优先从来源判断
        source_lower = source.lower()
        for key, value in competitor_map.items():
            if key in source_lower:
                return value
        
        # 从内容判断
        for key, value in competitor_map.items():
            if key in text:
                return value
        
        return ''
    
    def _is_finance_shared_service(self, text):
        """判断是否为财务共享功能"""
        keywords = ['财务共享', '共享中心', '共享服务', '共享平台', '集中核算', '共享运营']
        return any(kw in text for kw in keywords)
    
    def _is_intelligent_audit(self, text):
        """判断是否为智能审核功能"""
        keywords = ['智能审核', '发票审核', 'OCR', '票据识别', '自动审核', '合规检查', '风险识别']
        return any(kw in text for kw in keywords)
    
    def _is_ai_feature(self, text):
        """判断是否为AI相关功能"""
        keywords = ['AI', '人工智能', '机器学习', '深度学习', '智能助手', 'chatbot', '机器人', '自动化', 'NLP', '大模型']
        return any(kw in text for kw in keywords)
    
    def _judge_importance(self, title):
        """判断重要程度"""
        title_lower = title.lower()
        
        for level, keywords in config.IMPORTANCE_KEYWORDS.items():
            if any(kw in title_lower for kw in keywords):
                return level
        
        return 'medium'
    
    def batch_classify(self, insights):
        """批量分类"""
        classified = []
        for insight in insights:
            result = self.classify(
                insight.get('title', ''),
                insight.get('summary', ''),
                insight.get('source', '')
            )
            insight['category'] = result['category']
            insight['subCategory'] = result['subCategory']
            insight['importance'] = result['importance']
            classified.append(insight)
        
        return classified


if __name__ == '__main__':
    classifier = AIClassifier()
    
    # 测试
    test_cases = [
        {
            'title': 'SAP推出AI驱动的智能财务分析助手',
            'summary': 'SAP发布Joule智能助手，可自动分析财务报表',
            'source': 'SAP官网'
        },
        {
            'title': 'Gartner发布2025年财务科技趋势报告',
            'summary': '报告分析了AI在财务领域的应用趋势',
            'source': 'Gartner'
        }
    ]
    
    for case in test_cases:
        result = classifier.classify(case['title'], case['summary'], case['source'])
        print(f"\n标题: {case['title']}")
        print(f"分类: {result}")
