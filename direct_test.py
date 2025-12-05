#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
直接测试天气和音乐命令处理器的修复效果
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from commands.weather import WeatherCommandHandler
from commands.music import MusicCommandHandler

def test_weather():
    """测试天气功能"""
    print("=== 测试天气功能 ===")
    weather_handler = WeatherCommandHandler()
    
    # 测试雅安天气
    data = {
        'args': '雅安',
        'user': {'nickname': '测试用户'},
        'emit_function': lambda event, data: print(f"天气效果: {event} - {data}")
    }
    
    try:
        result = weather_handler.execute(data)
        print(f"天气查询结果: {'成功' if result['success'] else '失败'}")
        print(f"响应消息: {result['message']}")
        if 'weather_data' in result:
            print(f"获取到{result['weather_data']['actual_city']}的天气数据")
    except Exception as e:
        print(f"测试失败: {str(e)}")
    
    print()

def test_music():
    """测试音乐功能"""
    print("=== 测试音乐功能 ===")
    music_handler = MusicCommandHandler()
    
    # 测试搜索晴天
    data = {
        'args': '晴天',
        'user': {'nickname': '测试用户'},
        'emit_function': lambda event, data: print(f"音乐事件: {event} - {data}")
    }
    
    try:
        # 设置更长的超时时间
        import socket
        socket.setdefaulttimeout(30)  # 设置默认超时为30秒
        
        result = music_handler.execute(data)
        print(f"音乐搜索结果: {'成功' if result['success'] else '失败'}")
        print(f"响应消息: {result['message']}")
    except Exception as e:
        print(f"测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print()

if __name__ == "__main__":
    print("开始测试修复效果...")
    test_weather()
    test_music()
    print("测试完成!")