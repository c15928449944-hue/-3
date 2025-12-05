#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全面测试音乐功能的错误处理机制
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from commands.music import MusicCommandHandler

def test_music_error_handling():
    """测试音乐功能的错误处理"""
    print("开始测试音乐功能错误处理...")
    
    # 创建音乐命令处理器实例
    music_handler = MusicCommandHandler()
    
    # 测试1: 网络连接检查
    print("\n测试1: 网络连接检查")
    try:
        result = music_handler._check_network_connection()
        print(f"网络连接检查结果: {'成功' if result else '失败'}")
    except Exception as e:
        print(f"网络连接检查错误: {str(e)}")
    
    # 测试2: 音乐搜索功能
    print("\n测试2: 音乐搜索功能")
    test_keyword = "晴天"
    data = {
        'args': test_keyword,
        'user': {'nickname': '测试用户'}
    }
    
    print("开始执行音乐搜索命令...")
    try:
        response = music_handler.execute(data)
        print(f"搜索结果类型: {type(response)}")
        print(f"搜索结果完整内容: {response}")
    except Exception as e:
        print(f"执行错误类型: {type(e).__name__}")
        print(f"执行错误完整信息: {str(e)}")
        import traceback
        print(f"错误堆栈信息: {traceback.format_exc()}")
    
    print("\n音乐功能错误处理测试完成！")

if __name__ == "__main__":
    test_music_error_handling()