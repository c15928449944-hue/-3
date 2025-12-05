#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试音乐API连接情况
"""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def test_music_api():
    """测试音乐API连接"""
    print("=== 测试音乐API连接 ===")
    
    # 测试搜索API
    search_url = 'https://api.uomg.com/api/search.qq'
    params = {
        'keyword': '晴天',
        'limit': 5
    }
    
    try:
        # 创建会话并配置重试机制
        session = requests.Session()
        retry = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
        adapter = HTTPAdapter(max_retries=retry)
        session.mount('https://', adapter)
        session.mount('http://', adapter)
        
        print(f"测试搜索API: {search_url}")
        response = session.get(search_url, params=params, timeout=15, verify=False)
        print(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"响应数据: {data}")
            print("搜索API测试成功!")
        else:
            print(f"搜索API测试失败，状态码: {response.status_code}")
    except Exception as e:
        print(f"搜索API测试失败: {str(e)}")
    
    print()

if __name__ == "__main__":
    print("开始测试音乐API连接...")
    test_music_api()
    print("测试完成!")