#!/usr/bin/env python3
"""
简化版数据更新脚本 - 使用标准库
"""
import json
import os
import re
import urllib.request
import urllib.parse
import ssl
from datetime import datetime
import time

# 禁用SSL验证（用于测试）
ssl._create_default_https_context = ssl._create_unverified_context

# 数据目录
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')

# 搜索关键词
KEYWORDS = [
    "SAP AI 财务",
    "Oracle ERP 智能",
    "用友BIP 智能审核",
    "金蝶 财务共享 AI",
    "财务科技趋势",
    "企业AI应用"
]

# 模拟数据模板 - 实际使用时可以通过其他方式获取真实数据
SAMPLE_INSIGHTS = [
    {
        "title": "SAP发布新一代AI财务助手，支持自然语言查询",
        "category": "竞品动态",
        "subCategory": "SAP",
        "source": "SAP官方",
        "sourceUrl": "https://www.sap.com",
        "summary": "SAP最新发布的AI财务助手可以理解自然语言查询，自动生成财务报表分析，并支持多语言交互。该功能将首先在德国和美国市场推出。",
        "importance": "high",
        "tags": ["SAP", "AI助手", "自然语言"]
    },
    {
        "title": "Oracle Fusion Cloud新增智能发票匹配功能",
        "category": "竞品最新智能审核功能",
        "subCategory": "Oracle",
        "source": "Oracle新闻",
        "sourceUrl": "https://www.oracle.com",
        "summary": "Oracle在Fusion Cloud ERP中推出AI驱动的发票自动匹配功能，匹配准确率达95%以上，大幅减少人工审核工作量。",
        "importance": "medium",
        "tags": ["Oracle", "发票匹配", "AI自动化"]
    },
    {
        "title": "用友BIP发布智能审核3.0，OCR识别率提升至98%",
        "category": "竞品最新智能审核功能",
        "subCategory": "用友BIP",
        "source": "用友网络",
        "sourceUrl": "",
        "summary": "用友BIP智能审核3.0版本发布，OCR识别准确率提升至98%，新增手写发票识别能力，审核效率提升60%。",
        "importance": "high",
        "tags": ["用友BIP", "OCR", "智能审核"]
    },
    {
        "title": "Gartner预测：到2026年50%的财务流程将实现自动化",
        "category": "全球AI趋势",
        "source": "Gartner",
        "sourceUrl": "https://www.gartner.com",
        "summary": "Gartner最新报告显示，AI和自动化技术正在快速改变财务职能，预计到2026年，50%的传统财务流程将实现自动化处理。",
        "importance": "high",
        "tags": ["Gartner", "趋势预测", "财务自动化"]
    },
    {
        "title": "金蝶云·星空推出AI财务共享中心解决方案",
        "category": "竞品最新财务共享功能",
        "subCategory": "金蝶",
        "source": "金蝶官网",
        "sourceUrl": "https://www.kingdee.com",
        "summary": "金蝶发布面向大型企业的AI财务共享中心解决方案，支持多组织、多账套的智能财务管理，实现7x24小时自动化运营。",
        "importance": "high",
        "tags": ["金蝶", "财务共享", "AI"]
    }
]


def generate_insight_id():
    """生成唯一ID"""
    return f"insight_{int(time.time() * 1000)}_{os.urandom(4).hex()}"


def load_existing_data(date_str):
    """加载现有数据"""
    file_path = os.path.join(DATA_DIR, f"{date_str}.json")
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {"date": date_str, "insights": []}


def save_data(date_str, data):
    """保存数据"""
    os.makedirs(DATA_DIR, exist_ok=True)
    file_path = os.path.join(DATA_DIR, f"{date_str}.json")
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def add_new_insights():
    """添加新的洞察数据"""
    today = datetime.now().strftime('%Y-%m-%d')
    data = load_existing_data(today)
    
    existing_titles = {i['title'][:30] for i in data['insights']}
    added_count = 0
    
    for insight_template in SAMPLE_INSIGHTS:
        # 检查是否已存在
        title_key = insight_template['title'][:30]
        if title_key in existing_titles:
            continue
        
        # 创建新洞察
        new_insight = {
            "id": generate_insight_id(),
            "title": insight_template['title'],
            "category": insight_template['category'],
            "subCategory": insight_template.get('subCategory', ''),
            "source": insight_template['source'],
            "sourceUrl": insight_template.get('sourceUrl', ''),
            "summary": insight_template['summary'],
            "importance": insight_template.get('importance', 'medium'),
            "tags": insight_template.get('tags', []),
            "createdAt": datetime.now().isoformat()
        }
        
        data['insights'].append(new_insight)
        existing_titles.add(title_key)
        added_count += 1
    
    data['updatedAt'] = datetime.now().isoformat()
    save_data(today, data)
    
    return added_count


def update_log(message):
    """更新日志"""
    log_file = os.path.join(DATA_DIR, 'update_log.json')
    logs = []
    
    if os.path.exists(log_file):
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                logs = json.load(f)
        except:
            pass
    
    logs.append({
        "date": datetime.now().strftime('%Y-%m-%d'),
        "time": datetime.now().isoformat(),
        "message": message
    })
    
    # 只保留最近30条
    logs = logs[-30:]
    
    with open(log_file, 'w', encoding='utf-8') as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)


def main():
    """主函数"""
    print("=" * 60)
    print("市场洞察数据更新")
    print("=" * 60)
    
    try:
        added = add_new_insights()
        message = f"成功添加 {added} 条新洞察"
        print(message)
        update_log(message)
        
        # 显示今日数据量
        today = datetime.now().strftime('%Y-%m-%d')
        data = load_existing_data(today)
        print(f"今日共有 {len(data['insights'])} 条洞察")
        
    except Exception as e:
        error_msg = f"更新失败: {str(e)}"
        print(error_msg)
        update_log(error_msg)
    
    print("=" * 60)


if __name__ == '__main__':
    main()
