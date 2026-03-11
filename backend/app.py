"""
Flask API服务
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import os
import json
from datetime import datetime, timedelta
import config
from scheduler import UpdateScheduler

app = Flask(__name__)
CORS(app)  # 启用跨域

# 初始化调度器
scheduler = UpdateScheduler()


def get_data_file_path(date_str):
    """获取数据文件路径"""
    return os.path.join(config.DATA_DIR, f'{date_str}.json')


def load_data(date_str):
    """加载指定日期的数据"""
    file_path = get_data_file_path(date_str)
    
    if not os.path.exists(file_path):
        return {'date': date_str, 'insights': []}
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"加载数据失败: {e}")
        return {'date': date_str, 'insights': []}


@app.route('/api/data/<date>', methods=['GET'])
def get_data(date):
    """获取指定日期的洞察数据"""
    try:
        data = load_data(date)
        return jsonify({
            'success': True,
            'data': data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/dates', methods=['GET'])
def get_available_dates():
    """获取有数据的日期列表"""
    try:
        dates = []
        if os.path.exists(config.DATA_DIR):
            for filename in os.listdir(config.DATA_DIR):
                if filename.endswith('.json') and filename != 'update_log.json':
                    date_str = filename.replace('.json', '')
                    dates.append(date_str)
        
        dates.sort(reverse=True)
        
        return jsonify({
            'success': True,
            'dates': dates
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/update', methods=['POST'])
def trigger_update():
    """手动触发数据更新"""
    try:
        # 在后台线程执行更新，避免阻塞请求
        from threading import Thread
        thread = Thread(target=scheduler.manual_update)
        thread.start()
        
        return jsonify({
            'success': True,
            'message': '更新任务已启动，请稍后刷新查看结果'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/logs', methods=['GET'])
def get_logs():
    """获取更新日志"""
    try:
        limit = request.args.get('limit', 10, type=int)
        logs = scheduler.get_update_logs(limit)
        
        return jsonify({
            'success': True,
            'logs': logs
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/status', methods=['GET'])
def get_status():
    """获取系统状态"""
    try:
        last_update = scheduler.get_last_update_time()
        
        # 获取今日数据量
        today = datetime.now().strftime('%Y-%m-%d')
        today_data = load_data(today)
        today_count = len(today_data.get('insights', []))
        
        # 获取总数据量
        total_count = 0
        if os.path.exists(config.DATA_DIR):
            for filename in os.listdir(config.DATA_DIR):
                if filename.endswith('.json') and filename != 'update_log.json':
                    file_path = os.path.join(config.DATA_DIR, filename)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            total_count += len(data.get('insights', []))
                    except:
                        pass
        
        return jsonify({
            'success': True,
            'status': {
                'lastUpdate': last_update,
                'todayCount': today_count,
                'totalCount': total_count,
                'schedulerRunning': scheduler.scheduler.running
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/search', methods=['GET'])
def search_insights():
    """全文搜索洞察"""
    try:
        keyword = request.args.get('q', '').lower()
        if not keyword:
            return jsonify({
                'success': True,
                'results': []
            })
        
        results = []
        
        # 搜索所有日期的数据
        if os.path.exists(config.DATA_DIR):
            for filename in os.listdir(config.DATA_DIR):
                if not filename.endswith('.json') or filename == 'update_log.json':
                    continue
                
                file_path = os.path.join(config.DATA_DIR, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        for insight in data.get('insights', []):
                            # 在标题、摘要、标签中搜索
                            text = ' '.join([
                                insight.get('title', ''),
                                insight.get('summary', ''),
                                ' '.join(insight.get('tags', []))
                            ]).lower()
                            
                            if keyword in text:
                                results.append(insight)
                except:
                    continue
        
        # 按日期排序
        results.sort(key=lambda x: x.get('createdAt', ''), reverse=True)
        
        return jsonify({
            'success': True,
            'count': len(results),
            'results': results[:50]  # 最多返回50条
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/categories', methods=['GET'])
def get_categories():
    """获取分类统计"""
    try:
        today = datetime.now().strftime('%Y-%m-%d')
        data = load_data(today)
        insights = data.get('insights', [])
        
        categories = {}
        for insight in insights:
            category = insight.get('category', '未分类')
            categories[category] = categories.get(category, 0) + 1
        
        return jsonify({
            'success': True,
            'categories': categories
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/insights', methods=['POST'])
def add_insight():
    """手动添加洞察"""
    try:
        data = request.json
        
        # 验证必填字段
        if not data.get('title'):
            return jsonify({
                'success': False,
                'error': '标题不能为空'
            }), 400
        
        # 构建洞察对象
        insight = {
            'id': f"manual_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'title': data.get('title'),
            'category': data.get('category', '竞品动态'),
            'subCategory': data.get('subCategory', ''),
            'source': data.get('source', '手动添加'),
            'sourceUrl': data.get('sourceUrl', ''),
            'summary': data.get('summary', ''),
            'importance': data.get('importance', 'medium'),
            'tags': data.get('tags', []),
            'createdAt': datetime.now().isoformat()
        }
        
        # 保存到今日数据
        today = datetime.now().strftime('%Y-%m-%d')
        file_path = get_data_file_path(today)
        
        existing_data = load_data(today)
        existing_data['insights'].append(insight)
        existing_data['updatedAt'] = datetime.now().isoformat()
        
        os.makedirs(config.DATA_DIR, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'success': True,
            'message': '添加成功',
            'insight': insight
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/insights/<insight_id>', methods=['DELETE'])
def delete_insight(insight_id):
    """删除洞察"""
    try:
        today = datetime.now().strftime('%Y-%m-%d')
        file_path = get_data_file_path(today)
        
        data = load_data(today)
        insights = data.get('insights', [])
        
        # 查找并删除
        original_count = len(insights)
        data['insights'] = [i for i in insights if i.get('id') != insight_id]
        
        if len(data['insights']) == original_count:
            return jsonify({
                'success': False,
                'error': '未找到该洞察'
            }), 404
        
        # 保存
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'success': True,
            'message': '删除成功'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/scheduler/start', methods=['POST'])
def start_scheduler():
    """启动定时任务"""
    try:
        scheduler.start()
        return jsonify({
            'success': True,
            'message': '定时任务已启动'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/scheduler/stop', methods=['POST'])
def stop_scheduler():
    """停止定时任务"""
    try:
        scheduler.stop()
        return jsonify({
            'success': True,
            'message': '定时任务已停止'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    # 启动时自动启动定时任务
    scheduler.start()
    
    # 运行Flask应用
    app.run(host='0.0.0.0', port=5000, debug=False)
