#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试完整的音乐功能执行流程
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from commands.music import MusicCommandHandler

def test_complete_music_flow():
    """测试完整的音乐功能执行流程"""
    print("开始测试完整的音乐功能执行流程...")
    
    # 创建音乐命令处理器实例
    print("1. 创建音乐命令处理器实例")
    music_handler = MusicCommandHandler()
    
    # 测试命令验证
    print("\n2. 测试命令验证")
    data = {
        'args': '晴天'
    }
    is_valid, error_msg = music_handler.validate(data)
    print(f"   验证结果: {'成功' if is_valid else '失败'}")
    if not is_valid:
        print(f"   错误信息: {error_msg}")
    
    # 测试执行命令
    print("\n3. 测试执行命令")
    try:
        data = {
            'args': '晴天',
            'user': {'nickname': '测试用户'}
        }
        print("   执行execute方法...")
        result = music_handler.execute(data)
        print(f"   执行结果类型: {type(result)}")
        print(f"   执行结果: {'成功' if result['success'] else '失败'}")
        print(f"   结果消息: {result['message']}")
    except Exception as e:
        print(f"   执行错误: {type(e).__name__}: {str(e)}")
        import traceback
        print(f"   错误堆栈: {traceback.format_exc()}")
    
    print("\n完整测试完成！")

if __name__ == "__main__":
    test_complete_music_flow()
