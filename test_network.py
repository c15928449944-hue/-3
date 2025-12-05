#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试网络连接和DNS解析
"""

import socket
import requests

def test_dns():
    """测试DNS解析"""
    print("=== 测试DNS解析 ===")
    try:
        # 测试api.uomg.com的DNS解析
        ip_address = socket.gethostbyname('api.uomg.com')
        print(f"api.uomg.com 的IP地址: {ip_address}")
        
        # 测试本地主机名解析
        local_ip = socket.gethostbyname(socket.gethostname())
        print(f"本地主机IP地址: {local_ip}")
        
        return ip_address
    except socket.gaierror as e:
        print(f"DNS解析失败: {str(e)}")
        return None

def test_ping(ip_address):
    """测试ping连接"""
    if not ip_address:
        return
    
    print("\n=== 测试网络连接 ===")
    import subprocess
    try:
        # 使用ping命令测试连接
        result = subprocess.run(
            ["ping", "-n", "3", ip_address],
            capture_output=True,
            text=True,
            timeout=10
        )
        print(f"Ping结果: {result.returncode}")
        print(f"标准输出: {result.stdout}")
        if result.stderr:
            print(f"标准错误: {result.stderr}")
    except subprocess.TimeoutExpired:
        print("Ping超时")
    except Exception as e:
        print(f"Ping测试失败: {str(e)}")

def test_direct_connection():
    """测试直接网络连接"""
    print("\n=== 测试直接网络连接 ===")
    try:
        # 测试连接到8.8.8.8（Google DNS）
        print("测试连接到8.8.8.8...")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5)
            result = s.connect_ex(('8.8.8.8', 53))
            print(f"连接结果: {'成功' if result == 0 else '失败'}")
    except Exception as e:
        print(f"直接连接测试失败: {str(e)}")

if __name__ == "__main__":
    print("开始测试网络连接情况...")
    ip_address = test_dns()
    test_ping(ip_address)
    test_direct_connection()
    print("网络测试完成!")