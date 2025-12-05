#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单测试音乐功能的错误处理机制
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from commands.music import MusicCommandHandler

def test_music_error_handling():
    """测试音乐功能的错误处理"""
    print("开始简单测试音乐功能错误处理...")
    
    # 创建音乐命令处理器实例
    print("1. 创建音乐命令处理器实例")
    music_handler = MusicCommandHandler()
    
    # 测试网络连接检查
    print("\n2. 测试网络连接检查")
    try:
        result = music_handler._check_network_connection()
        print(f"网络连接检查结果: {'成功' if result else '失败'}")
    except Exception as e:
        print(f"网络连接检查错误: {str(e)}")
    
    # 测试音乐搜索
    print("\n3. 测试音乐搜索")
    try:
        # 直接调用_search_music方法，这样可以看到更详细的错误
        print("   调用_search_music方法...")
        results = music_handler._search_music("晴天")
        print(f"   搜索结果数量: {len(results) if results else 0}")
        if results:
            print(f"   第一个结果: {results[0]['title']} - {results[0]['artist']}")
    except Exception as e:
        print(f"   搜索错误: {type(e).__name__}: {str(e)}")
        import traceback
        print(f"   错误堆栈: {traceback.format_exc()}")
    
    print("\n简单测试完成！")

if __name__ == "__main__":
    test_music_error_handling()