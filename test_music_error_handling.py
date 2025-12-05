#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试音乐功能的错误处理
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from commands.music import MusicCommandHandler


def test_music_command_handler():
    """测试音乐命令处理器的错误处理"""
    print("=== 测试音乐命令处理器 ===")
    
    try:
        # 创建音乐命令处理器实例
        handler = MusicCommandHandler()
        print("✓ 创建音乐命令处理器成功")
        
        # 测试命令验证
        data = {
            'args': '晴天',
            'user': {'nickname': '测试用户'}
        }
        is_valid, error_msg = handler.validate(data)
        if is_valid:
            print("✓ 命令验证成功")
        else:
            print(f"✗ 命令验证失败: {error_msg}")
        
        # 测试执行命令（可能会超时，但错误处理应该正常工作）
        print("\n开始测试命令执行（可能会超时，请耐心等待）...")
        result = handler.execute(data)
        print(f"✓ 命令执行完成")
        print(f"结果: {result}")
        
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print("\n=== 测试完成 ===")


if __name__ == "__main__":
    test_music_command_handler()