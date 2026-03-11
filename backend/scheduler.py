"""
定时任务调度器
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import json
import os
import config
from scrapers import NewsScraper, CompetitorScraper
from ai_classifier import AIClassifier


class UpdateScheduler:
    """更新调度器"""
    
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.classifier = AIClassifier()
        self.is_running = False
        
        # 添加定时任务 - 每天早上9点
        self.scheduler.add_job(
            self.daily_update,
            CronTrigger(hour=config.UPDATE_HOUR, minute=config.UPDATE_MINUTE),
            id='daily_update',
            replace_existing=True
        )
    
    def start(self):
        """启动调度器"""
        self.scheduler.start()
        print(f"定时任务已启动，每天 {config.UPDATE_HOUR}:{config.UPDATE_MINUTE:02d} 自动更新")
    
    def stop(self):
        """停止调度器"""
        self.scheduler.shutdown()
        print("定时任务已停止")
    
    def daily_update(self):
        """每日更新任务"""
        if self.is_running:
            print("更新任务正在运行中，跳过本次执行")
            return
        
        self.is_running = True
        start_time = datetime.now()
        
        try:
            print(f"\n{'='*50}")
            print(f"开始每日更新任务 - {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'='*50}\n")
            
            # 1. 爬取新闻
            print("[1/4] 正在爬取新闻...")
            news_scraper = NewsScraper()
            news_results = news_scraper.search_all()
            print(f"      找到 {len(news_results)} 条新闻\n")
            
            # 2. 爬取竞品官网
            print("[2/4] 正在爬取竞品官网...")
            competitor_scraper = CompetitorScraper()
            competitor_results = competitor_scraper.crawl_all()
            print(f"      找到 {len(competitor_results)} 条竞品信息\n")
            
            # 3. 合并并分类
            print("[3/4] 正在分类处理...")
            all_results = news_results + competitor_results
            classified_results = self.classifier.batch_classify(all_results)
            print(f"      共处理 {len(classified_results)} 条数据\n")
            
            # 4. 保存数据
            print("[4/4] 正在保存数据...")
            saved_count = self._save_insights(classified_results)
            print(f"      新增 {saved_count} 条洞察\n")
            
            # 5. 记录日志
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            self._log_update({
                'date': end_time.strftime('%Y-%m-%d'),
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration': duration,
                'total_found': len(all_results),
                'new_saved': saved_count,
                'status': 'success'
            })
            
            print(f"{'='*50}")
            print(f"更新任务完成 - 耗时 {duration:.1f} 秒")
            print(f"{'='*50}\n")
            
        except Exception as e:
            print(f"更新任务出错: {e}")
            self._log_update({
                'date': datetime.now().strftime('%Y-%m-%d'),
                'start_time': start_time.isoformat(),
                'end_time': datetime.now().isoformat(),
                'status': 'error',
                'error': str(e)
            })
        finally:
            self.is_running = False
    
    def manual_update(self):
        """手动触发更新"""
        print("手动触发更新...")
        self.daily_update()
    
    def _save_insights(self, insights):
        """保存洞察到JSON文件"""
        today = datetime.now().strftime('%Y-%m-%d')
        file_path = os.path.join(config.DATA_DIR, f'{today}.json')
        
        # 读取现有数据
        existing_insights = []
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    existing_insights = data.get('insights', [])
            except:
                pass
        
        # 去重并合并
        existing_titles = {i['title'][:50] for i in existing_insights}
        new_insights = []
        
        for insight in insights:
            title_key = insight['title'][:50]
            if title_key not in existing_titles:
                new_insights.append(insight)
                existing_titles.add(title_key)
        
        # 合并数据
        all_insights = existing_insights + new_insights
        
        # 保存
        data = {
            'date': today,
            'insights': all_insights,
            'updatedAt': datetime.now().isoformat()
        }
        
        os.makedirs(config.DATA_DIR, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return len(new_insights)
    
    def _log_update(self, log_entry):
        """记录更新日志"""
        log_file = os.path.join(config.DATA_DIR, 'update_log.json')
        
        logs = []
        if os.path.exists(log_file):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
            except:
                pass
        
        logs.append(log_entry)
        
        # 只保留最近30条日志
        logs = logs[-30:]
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(logs, f, ensure_ascii=False, indent=2)
    
    def get_update_logs(self, limit=10):
        """获取更新日志"""
        log_file = os.path.join(config.DATA_DIR, 'update_log.json')
        
        if not os.path.exists(log_file):
            return []
        
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                logs = json.load(f)
            return logs[-limit:][::-1]  # 返回最近的，倒序排列
        except:
            return []
    
    def get_last_update_time(self):
        """获取上次更新时间"""
        logs = self.get_update_logs(1)
        if logs:
            return logs[0].get('end_time')
        return None


if __name__ == '__main__':
    scheduler = UpdateScheduler()
    
    # 测试手动更新
    scheduler.manual_update()
    
    # 启动定时任务
    # scheduler.start()
    
    # 保持运行
    # try:
    #     while True:
    #         pass
    # except KeyboardInterrupt:
    #     scheduler.stop()
