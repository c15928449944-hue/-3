#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
单独测试天气功能
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from commands.weather import WeatherCommandHandler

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

if __name__ == "__main__":
    print("开始测试天气功能修复效果...")
    test_weather()
    print("天气功能测试完成!")