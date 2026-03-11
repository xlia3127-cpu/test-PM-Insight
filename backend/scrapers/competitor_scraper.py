"""
竞品官网爬虫模块
"""
import requests
import time
import random
from bs4 import BeautifulSoup
from datetime import datetime
import config


class CompetitorScraper:
    """竞品官网爬虫"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        })
        self.results = []
    
    def crawl_all(self):
        """爬取所有竞品官网"""
        print("开始爬取竞品官网...")
        
        for competitor, urls in config.COMPETITOR_URLS.items():
            try:
                self._crawl_competitor(competitor, urls)
                time.sleep(config.CRAWL_DELAY * 2)  # 官网爬取间隔更长
            except Exception as e:
                print(f"爬取 {competitor} 出错: {e}")
        
        # 去重
        self.results = self._deduplicate(self.results)
        print(f"竞品官网爬取完成，共找到 {len(self.results)} 条")
        return self.results
    
    def _crawl_competitor(self, competitor, urls):
        """爬取单个竞品"""
        print(f"正在爬取 {competitor}...")
        
        # 爬取新闻页面
        if 'news' in urls:
            self._crawl_news_page(competitor, urls['news'])
        
        # 爬取产品页面
        if 'products' in urls or 'erp' in urls:
            product_url = urls.get('products') or urls.get('erp')
            self._crawl_product_page(competitor, product_url)
    
    def _crawl_news_page(self, competitor, url):
        """爬取新闻页面"""
        try:
            response = self.session.get(url, timeout=config.TIMEOUT)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 根据不同网站结构解析
            if 'sap.com' in url:
                self._parse_sap_news(soup, competitor)
            elif 'oracle.com' in url:
                self._parse_oracle_news(soup, competitor)
            elif 'yonyou.com' in url:
                self._parse_yonyou_news(soup, competitor)
            elif 'kingdee.com' in url:
                self._parse_kingdee_news(soup, competitor)
            else:
                self._parse_generic_news(soup, competitor, url)
                
        except Exception as e:
            print(f"爬取新闻页面出错 ({competitor}): {e}")
    
    def _crawl_product_page(self, competitor, url):
        """爬取产品页面"""
        try:
            response = self.session.get(url, timeout=config.TIMEOUT)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 提取产品特性信息
            features = self._extract_features(soup, competitor)
            
            for feature in features[:3]:  # 只取前3个特性
                insight = {
                    'id': f"{competitor.lower()}_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
                    'title': f"{competitor} - {feature['title']}",
                    'category': self._classify_product_feature(feature['title'], feature['desc']),
                    'subCategory': competitor,
                    'source': f'{competitor}官网',
                    'sourceUrl': url,
                    'summary': feature['desc'],
                    'importance': 'medium',
                    'tags': [competitor, '产品功能'],
                    'createdAt': datetime.now().isoformat()
                }
                self.results.append(insight)
                
        except Exception as e:
            print(f"爬取产品页面出错 ({competitor}): {e}")
    
    def _parse_sap_news(self, soup, competitor):
        """解析SAP新闻"""
        articles = soup.find_all('article', limit=5)
        for article in articles:
            try:
                title_elem = article.find('h2') or article.find('h3')
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                link_elem = article.find('a')
                url = link_elem['href'] if link_elem else ''
                if url and not url.startswith('http'):
                    url = 'https://news.sap.com' + url
                
                summary_elem = article.find('p')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                if self._is_product_update(title, summary):
                    insight = {
                        'id': f"sap_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
                        'title': title,
                        'category': '竞品动态',
                        'subCategory': 'SAP',
                        'source': 'SAP官网',
                        'sourceUrl': url,
                        'summary': summary[:300] + '...' if len(summary) > 300 else summary,
                        'importance': self._judge_importance(title),
                        'tags': ['SAP', '产品更新'],
                        'createdAt': datetime.now().isoformat()
                    }
                    self.results.append(insight)
                    
            except Exception as e:
                print(f"解析SAP新闻出错: {e}")
    
    def _parse_oracle_news(self, soup, competitor):
        """解析Oracle新闻"""
        # Oracle网站结构变化较大，使用通用解析
        self._parse_generic_news(soup, competitor, 'https://www.oracle.com/news/')
    
    def _parse_yonyou_news(self, soup, competitor):
        """解析用友新闻"""
        items = soup.find_all('div', class_=['news-item', 'article-item'], limit=5)
        for item in items:
            try:
                title_elem = item.find('h3') or item.find('a')
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                url = title_elem.get('href', '')
                if url and not url.startswith('http'):
                    url = 'https://www.yonyou.com' + url
                
                insight = {
                    'id': f"yonyou_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
                    'title': title,
                    'category': '竞品动态',
                    'subCategory': '用友BIP',
                    'source': '用友官网',
                    'sourceUrl': url,
                    'summary': '',
                    'importance': 'medium',
                    'tags': ['用友BIP', '产品动态'],
                    'createdAt': datetime.now().isoformat()
                }
                self.results.append(insight)
                
            except Exception as e:
                print(f"解析用友新闻出错: {e}")
    
    def _parse_kingdee_news(self, soup, competitor):
        """解析金蝶新闻"""
        self._parse_generic_news(soup, competitor, 'https://www.kingdee.com/news/')
    
    def _parse_generic_news(self, soup, competitor, base_url):
        """通用新闻解析"""
        # 尝试多种常见的文章选择器
        selectors = [
            'article', '.news-item', '.article-item', '.post',
            '.news-list li', '.article-list li', '.list-item'
        ]
        
        articles = []
        for selector in selectors:
            articles = soup.select(selector)
            if articles:
                break
        
        for article in articles[:5]:
            try:
                title_elem = article.find('h2') or article.find('h3') or article.find('a')
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                if len(title) < 10:  # 标题太短可能是导航链接
                    continue
                
                url = title_elem.get('href', '')
                if url and not url.startswith('http'):
                    url = base_url + url
                
                summary_elem = article.find('p') or article.find('div', class_='summary')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                insight = {
                    'id': f"{competitor.lower()}_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
                    'title': title,
                    'category': '竞品动态',
                    'subCategory': competitor,
                    'source': f'{competitor}官网',
                    'sourceUrl': url,
                    'summary': summary[:300] + '...' if len(summary) > 300 else summary,
                    'importance': 'medium',
                    'tags': [competitor, '官网动态'],
                    'createdAt': datetime.now().isoformat()
                }
                self.results.append(insight)
                
            except Exception as e:
                continue
    
    def _extract_features(self, soup, competitor):
        """提取产品特性"""
        features = []
        
        # 尝试多种常见的特性展示方式
        feature_sections = soup.find_all(['section', 'div'], class_=lambda x: x and any(
            kw in str(x).lower() for kw in ['feature', 'function', 'capability', 'product']
        ))
        
        for section in feature_sections[:3]:
            try:
                title_elem = section.find(['h2', 'h3', 'h4']) or section.find(class_=lambda x: x and 'title' in str(x).lower())
                desc_elem = section.find('p') or section.find(class_=lambda x: x and 'desc' in str(x).lower())
                
                if title_elem:
                    features.append({
                        'title': title_elem.get_text(strip=True),
                        'desc': desc_elem.get_text(strip=True) if desc_elem else ''
                    })
            except:
                continue
        
        return features
    
    def _is_product_update(self, title, summary):
        """判断是否为产品更新"""
        keywords = ['发布', '推出', '更新', '升级', '新增', '支持', '优化', '改进']
        text = (title + summary).lower()
        return any(kw in text for kw in keywords)
    
    def _classify_product_feature(self, title, desc):
        """分类产品功能"""
        text = (title + desc).lower()
        
        if any(kw in text for kw in ['共享', '共享中心', '财务共享']):
            return '竞品最新财务共享功能'
        elif any(kw in text for kw in ['审核', '审批', '发票', 'OCR', '识别']):
            return '竞品最新智能审核功能'
        elif any(kw in text for kw in ['AI', '智能', '机器学习', '自动化', '机器人']):
            return '竞品最新AI相关功能'
        else:
            return '竞品动态'
    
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
            key = result['title'][:50]
            if key not in seen:
                seen.add(key)
                unique_results.append(result)
        
        return unique_results


if __name__ == '__main__':
    scraper = CompetitorScraper()
    results = scraper.crawl_all()
    print(f"\n找到 {len(results)} 条竞品信息")
    for r in results[:3]:
        print(f"- {r['title']} ({r['category']})")
