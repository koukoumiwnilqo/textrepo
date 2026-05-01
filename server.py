#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
贪吃蛇小游戏 - Python HTTP 服务器
功能：启动一个简单的本地Web服务器，用于运行网页版贪吃蛇游戏

使用方法：
1. 运行此脚本：python server.py
2. 在浏览器中访问 http://localhost:8000
"""

import http.server
import socketserver
import os
import sys

# 服务器配置
PORT = 8000
HOST = 'localhost'

# 获取当前脚本所在目录
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))


class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """自定义HTTP请求处理器"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=CURRENT_DIR, **kwargs)
    
    def log_message(self, format, *args):
        """重写日志方法，使输出更友好"""
        print(f"[{self.address_string()}] {args[0]}")


def main():
    """主函数：启动Web服务器"""
    
    # 检查必要的文件是否存在
    required_files = ['index.html', 'style.css', 'game.js']
    all_exists = True
    
    for file in required_files:
        file_path = os.path.join(CURRENT_DIR, file)
        if not os.path.exists(file_path):
            print(f"错误：找不到必要的文件 '{file}'")
            all_exists = False
    
    if not all_exists:
        print("\n请确保以下文件都在当前目录中：")
        for file in required_files:
            print(f"  - {file}")
        sys.exit(1)
    
    try:
        # 创建并启动服务器
        with socketserver.TCPServer((HOST, PORT), MyHTTPRequestHandler) as httpd:
            print("=" * 50)
            print("  贪吃蛇小游戏服务器已启动！")
            print("=" * 50)
            print(f"\n本地访问地址：http://{HOST}:{PORT}")
            print("\n操作说明：")
            print("  - 按方向键 ↑ ↓ ← → 控制蛇的移动")
            print("  - 按空格键 开始/暂停游戏")
            print("  - 吃食物（红色方块）可以变长和加分")
            print("  - 撞墙或撞到自己游戏结束")
            print("\n按 Ctrl+C 停止服务器")
            print("-" * 50)
            
            # 保持服务器运行
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print("\n\n服务器已停止。")
    except OSError as e:
        if e.errno == 10048:  # Windows 端口占用错误
            print(f"\n错误：端口 {PORT} 已被占用！")
            print("请尝试以下方法：")
            print(f"  1. 关闭占用端口 {PORT} 的程序")
            print("  2. 或者修改 server.py 中的 PORT 值为其他端口（如 8080）")
        else:
            print(f"\n错误：{e}")
    except Exception as e:
        print(f"\n发生错误：{e}")


if __name__ == '__main__':
    main()
