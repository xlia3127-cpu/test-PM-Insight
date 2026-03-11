#!/usr/bin/env python3
"""
市场洞察自动搜集系统启动脚本
"""
import os
import sys
import subprocess
import time
import signal
from threading import Thread

# 配置
BACKEND_PORT = 5000
FRONTEND_PORT = 8080


def start_backend():
    """启动后端服务"""
    print("=" * 60)
    print("启动后端服务...")
    print("=" * 60)
    
    backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
    
    # 检查依赖
    try:
        import flask
        import flask_cors
        import requests
        import bs4
        import apscheduler
    except ImportError:
        print("正在安装依赖...")
        subprocess.run([
            sys.executable, '-m', 'pip', 'install', '-r', 
            os.path.join(backend_dir, 'requirements.txt')
        ], check=True)
        print("依赖安装完成\n")
    
    # 启动Flask服务
    sys.path.insert(0, backend_dir)
    from app import app, scheduler
    
    print(f"后端服务地址: http://localhost:{BACKEND_PORT}")
    print(f"API文档:")
    print(f"  - 获取数据: GET http://localhost:{BACKEND_PORT}/api/data/2025-03-11")
    print(f"  - 触发更新: POST http://localhost:{BACKEND_PORT}/api/update")
    print(f"  - 查看日志: GET http://localhost:{BACKEND_PORT}/api/logs")
    print(f"  - 系统状态: GET http://localhost:{BACKEND_PORT}/api/status")
    print("=" * 60 + "\n")
    
    app.run(host='0.0.0.0', port=BACKEND_PORT, debug=False, use_reloader=False)


def start_frontend():
    """启动前端服务"""
    print("=" * 60)
    print("启动前端服务...")
    print("=" * 60)
    
    frontend_dir = os.path.dirname(__file__)
    
    print(f"前端服务地址: http://localhost:{FRONTEND_PORT}")
    print("=" * 60 + "\n")
    
    # 使用Python的http.server
    import http.server
    import socketserver
    
    os.chdir(frontend_dir)
    
    Handler = http.server.SimpleHTTPRequestHandler
    
    with socketserver.TCPServer(("", FRONTEND_PORT), Handler) as httpd:
        print(f"前端服务运行在 http://localhost:{FRONTEND_PORT}")
        httpd.serve_forever()


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("  市场洞察自动搜集系统")
    print("=" * 60 + "\n")
    
    # 启动后端服务（在子线程中）
    backend_thread = Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # 等待后端启动
    time.sleep(2)
    
    # 启动前端服务（在主线程中）
    try:
        start_frontend()
    except KeyboardInterrupt:
        print("\n\n正在关闭服务...")
        sys.exit(0)


if __name__ == '__main__':
    main()
