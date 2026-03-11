"""
市场洞察自动搜集系统配置
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 数据目录
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')

# 搜索关键词配置
SEARCH_KEYWORDS = {
    "global_ai": [
        "AI财务",
        "企业AI应用",
        "财务科技趋势",
        "财务智能化",
        "AI代理 财务",
        "大模型 企业应用"
    ],
    "competitors": {
        "SAP": ["SAP AI", "SAP Joule", "SAP S/4HANA 财务", "SAP 智能"],
        "Oracle": ["Oracle ERP", "Oracle AI", "Oracle Fusion Cloud", "Oracle 财务"],
        "用友BIP": ["用友BIP", "用友智能审核", "用友 财务共享", "用友 AI"],
        "金蝶": ["金蝶云", "金蝶财务共享", "金蝶 AI", "金蝶 智能"],
        "中兴新云": ["中兴新云", "智能审核平台", "中兴新云 财务"],
        "元年": ["元年科技", "元年智答", "元年 财务", "元年 AI"],
        "浪潮海岳": ["浪潮海岳", "浪潮财务机器人", "浪潮 智能财务"]
    }
}

# 新闻源RSS/网站
NEWS_SOURCES = {
    "36氪": "https://36kr.com/search/articles/",
    "虎嗅": "https://www.huxiu.com/search?keyword=",
    "钛媒体": "https://www.tmtpost.com/search?q=",
    "新浪财经": "https://search.sina.com.cn/?q=",
}

# 竞品官网新闻页面
COMPETITOR_URLS = {
    "SAP": {
        "news": "https://news.sap.com/",
        "products": "https://www.sap.com/products/erp.html"
    },
    "Oracle": {
        "news": "https://www.oracle.com/news/",
        "erp": "https://www.oracle.com/erp/"
    },
    "用友": {
        "news": "https://www.yonyou.com/news/",
        "products": "https://www.yonyou.com/products/"
    },
    "金蝶": {
        "news": "https://www.kingdee.com/news/",
        "products": "https://www.kingdee.com/products/"
    },
    "中兴新云": {
        "news": "https://www.ztccloud.com/news/",
        "products": "https://www.ztccloud.com/products/"
    },
    "元年": {
        "news": "https://www.yuannian.com.cn/news/",
        "products": "https://www.yuannian.com.cn/products/"
    },
    "浪潮": {
        "news": "https://www.inspur.com/lcjtww/wzxw/",
        "products": "https://www.inspur.com/lcjtww/cpzx/"
    }
}

# API配置
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
NEWS_API_KEY = os.getenv('NEWS_API_KEY', '')

# 定时配置
UPDATE_HOUR = 9
UPDATE_MINUTE = 0

# 爬虫配置
CRAWL_DELAY = 2  # 请求间隔(秒)
MAX_RETRIES = 3
TIMEOUT = 10

# 分类映射
CATEGORY_MAPPING = {
    "全球AI趋势": ["全球AI趋势", "AI趋势", "技术趋势", "行业趋势"],
    "竞品动态": ["竞品动态", "竞品新闻", "产品发布"],
    "竞品最新财务共享功能": ["财务共享", "共享中心", "共享服务"],
    "竞品最新智能审核功能": ["智能审核", "发票审核", "OCR", "票据识别"],
    "竞品最新AI相关功能": ["AI功能", "智能助手", "机器学习", "自动化"],
    "带来的启示": ["启示", "分析", "趋势分析", "战略"]
}

# 重要程度判断关键词
IMPORTANCE_KEYWORDS = {
    "high": ["发布", "推出", "全新", "重大", "突破", "革命", "首发", "领先"],
    "medium": ["更新", "升级", "优化", "增强", "新增", "支持"],
    "low": ["修复", "调整", "改进", "完善"]
}
