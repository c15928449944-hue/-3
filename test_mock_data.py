#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试本地模拟音乐数据是否正常工作
"""

import sys
import os
import threading
import time

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from commands.music import MusicCommandHandler

def test_mock_data_fallback():
    """测试网络请求失败时是否回退到本地模拟数据"""
    print("开始测试本地模拟数据回退功能...")
    
    # 创建音乐命令处理器实例
    music_handler = MusicCommandHandler()
    
    # 测试1: 使用"晴天"关键词
    print("\n1. 测试关键词: 晴天")
    start_time = time.time()
    try:
        results = music_handler._search_music("晴天")
        print(f"   搜索耗时: {time.time() - start_time:.2f}秒")
        print(f"   搜索结果数量: {len(results) if results else 0}")
        if results:
            for i, result in enumerate(results[:2]):
                print(f"   结果{i+1}: {result['title']} - {result['artist']} ({result['album']})")
    except Exception as e:
        print(f"   搜索错误: {type(e).__name__}: {str(e)}")
    
    # 测试2: 使用"童话"关键词
    print("\n2. 测试关键词: 童话")
    start_time = time.time()
    try:
        results = music_handler._search_music("童话")
        print(f"   搜索耗时: {time.time() - start_time:.2f}秒")
        print(f"   搜索结果数量: {len(results) if results else 0}")
        if results:
            for i, result in enumerate(results[:2]):
                print(f"   结果{i+1}: {result['title']} - {result['artist']} ({result['album']})")
    except Exception as e:
        print(f"   搜索错误: {type(e).__name__}: {str(e)}")
    
    # 测试3: 使用默认关键词
    print("\n3. 测试默认关键词")
    start_time = time.time()
    try:
        results = music_handler._search_music("不存在的关键词")
        print(f"   搜索耗时: {time.time() - start_time:.2f}秒")
        print(f"   搜索结果数量: {len(results) if results else 0}")
        if results:
            for i, result in enumerate(results[:2]):
                print(f"   结果{i+1}: {result['title']} - {result['artist']} ({result['album']})")
    except Exception as e:
        print(f"   搜索错误: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    # 设置一个全局超时，防止程序卡住
    def timeout_handler():
        print("\n全局超时！程序可能卡住了。")
        os._exit(1)
    
    # 设置10秒全局超时
    timeout_thread = threading.Timer(10.0, timeout_handler)
    timeout_thread.daemon = True
    timeout_thread.start()
    
    try:
        test_mock_data_fallback()
        print("\n测试完成！")
    except KeyboardInterrupt:
        print("\n测试被用户中断！")
    finally:
        timeout_thread.cancel()
