import requests
import json
import time
import socketio

# 创建一个Socket.IO客户端
sio = socketio.Client()

test_passed = False

sio.on('connect', lambda: print('连接到服务器成功'))

@sio.event
def connect_error(data):
    print(f'连接错误: {data}')

@sio.event
def new_message(data):
    global test_passed
    print(f'收到新消息: {data}')
    if '已分享音乐' in data['message']:
        print('音乐功能测试成功!')
        test_passed = True
        sio.disconnect()
    elif '搜索音乐失败' in data['message']:
        print('音乐功能测试失败!')
        test_passed = False
        sio.disconnect()

@sio.event
def music_card(data):
    print(f'收到音乐卡片: {data}')

@sio.event
def disconnect():
    print('已断开与服务器的连接')

# 连接到服务器
try:
    # 使用与前端相同的连接方式，提供用户名参数
    sio.connect('http://localhost:5004', auth={'username': 'test_user', 'nickname': '测试用户'})
    
    # 等待连接建立
    time.sleep(2)
    
    # 发送音乐搜索命令
    test_music = '晴天'
    print(f'发送音乐搜索命令: @音乐 {test_music}')
    sio.emit('send_message', {
        'message': f'@音乐 {test_music}',
        'user': {'nickname': '测试用户'}
    })
    
    # 等待测试结果
    sio.wait()
    
    if test_passed:
        print('音乐功能修复成功！')
        exit(0)
    else:
        print('音乐功能修复失败！')
        exit(1)
        
except Exception as e:
    print(f'测试过程中发生错误: {str(e)}')
    exit(1)