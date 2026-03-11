"""
新闻爬虫模块
"""
import requests
import time
import random
from bs4 import BeautifulSoup
from datetime import datetime
import config


class NewsScraper:
    """新闻爬虫"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
        self.results = []
    
    def search_all(self):
        """搜索所有关键词"""
        print("开始搜索新闻...")
        
        # 搜索全球AI趋势
        for keyword in config.SEARCH_KEYWORDS["global_ai"]:
            self._search_bing(keyword, "全球AI趋势")
            time.sleep(config.CRAWL_DELAY)
        
        # 搜索竞品动态
        for competitor, keywords in config.SEARCH_KEYWORDS["competitors"].items():
            for keyword in keywords:
                self._search_bing(keyword, "竞品动态", competitor)
                time.sleep(config.CRAWL_DELAY)
        
        # 去重
        self.results = self._deduplicate(self.results)
        print(f"新闻搜索完成，共找到 {len(self.results)} 条")
        return self.results
    
    def _search_bing(self, keyword, category, sub_category=None):
        """使用Bing搜索"""
        try:
            url = f"https://www.bing.com/search?q={keyword}&setmkt=zh-CN&setlang=zh"
            response = self.session.get(url, timeout=config.TIMEOUT)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 解析搜索结果
            results = soup.find_all('li', class_='b_algo')
            
            for result in results[:5]:  # 只取前5条
                try:
                    title_elem = result.find('h2')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    link_elem = title_elem.find('a')
                    url = link_elem['href'] if link_elem else ''
                    
                    # 获取摘要
                    abstract_elem = result.find('p')
                    summary = abstract_elem.get_text(strip=True) if abstract_elem else ''
                    
                    # 过滤无关内容
                    if not self._is_relevant(title, summary):
                        continue
                    
                    insight = {
                        'id': f"news_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
                        'title': title,
                        'category': category,
                        'subCategory': sub_category,
                        'source': 'Bing搜索',
                        'sourceUrl': url,
                        'summary': summary[:300] + '...' if len(summary) > 300 else summary,
                        'importance': self._judge_importance(title),
                        'tags': [keyword],
                        'createdAt': datetime.now().isoformat()
                    }
                    
                    self.results.append(insight)
                    
                except Exception as e:
                    print(f"解析搜索结果出错: {e}")
                    continue
                    
        except Exception as e:
            print(f"Bing搜索出错 ({keyword}): {e}")
    
    def _search_36kr(self, keyword):
        """搜索36氪"""
        try:
            url = f"https://36kr.com/search/articles/{keyword}"
            response = self.session.get(url, timeout=config.TIMEOUT)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            articles = soup.find_all('div', class_='article-item')
            
            for article in articles[:3]:
                try:
                    title_elem = article.find('a', class_='article-title')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    url = 'https://36kr.com' + title_elem['href']
                    
                    summary_elem = article.find('div', class_='article-summary')
                    summary = summary_elem.get_text(strip=True) if summary_elem else ''
                    
                    insight = {
                        'id': f"36kr_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
                        'title': title,
                        'category': '全球AI趋势',
                        'source': '36氪',
                        'sourceUrl': url,
                        'summary': summary[:300] + '...' if len(summary) > 300 else summary,
                        'importance': 'medium',
                        'tags': [keyword, '科技新闻'],
                        'createdAt': datetime.now().isoformat()
                    }
                    
                    self.results.append(insight)
                    
                except Exception as e:
                    print(f"解析36氪文章出错: {e}")
                    continue
                    
        except Exception as e:
            print(f"36氪搜索出错: {e}")
    
    def _is_relevant(self, title, summary):
        """判断内容是否相关"""
        text = (title + summary).lower()
        
        # 必须包含的关键词
        must_keywords = ['财务', '会计', 'ERP', 'AI', '智能', '数字化', 'SAP', 'Oracle', '用友', '金蝶']
        
        # 排除的关键词
        exclude_keywords = ['招聘', '求职', '培训', '课程', '广告', '推广']
        
        # 检查必须关键词
        has_relevant = any(kw in text for kw in must_keywords)
        
        # 检查排除关键词
        has_exclude = any(kw in text for kw in exclude_keywords)
        
        return has_relevant and not has_exclude
    
    def _judge_importance(self, title):
        """判断重要程度"""
        title_lower = title.lower()
        
        for level, keywords in config.IMPORTANCE_KEYWORDS.items():
            if any(kw in title_lower for kw in keywords):
                return level
        
        return 'medium'
    
    def _deduplicate(self, results):
        """去重"""
        seen = set()
        unique_results = []
        
        for result in results:
            key = result['title'][:50]  # 用前50个字符作为去重键
            if key not in seen:
                seen.add(key)
                unique_results.append(result)
        
        return unique_results


if __name__ == '__main__':
    scraper = NewsScraper()
    results = scraper.search_all()
    print(f"\n找到 {len(results)} 条新闻")
    for r in results[:3]:
        print(f"- {r['title']} ({r['category']})")
