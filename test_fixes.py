import socketio
import time
import logging

# 启用调试日志
logging.basicConfig(level=logging.DEBUG)

# 创建Socket.IO客户端
sio = socketio.Client(logger=True, engineio_logger=True)

# 连接事件@sio.event
def connect():
    print("已连接到服务器")
    # 加入房间
    sio.emit('join', {'room': 'default'})
    # 等待1秒确保房间加入完成
    time.sleep(1)
    # 测试天气功能
    print("发送天气查询请求: @天气 雅安")
    sio.emit('send_message', {'room': 'default', 'message': '@天气 雅安', 'user': {'nickname': '测试用户'}})
    # 等待5秒后测试音乐功能
    time.sleep(5)
    print("发送音乐搜索请求: @音乐 晴天")
    sio.emit('send_message', {'room': 'default', 'message': '@音乐 晴天', 'user': {'nickname': '测试用户'}})

# 接收消息事件@sio.event
def new_message(data):
    print(f"收到消息: {data['message']}")

# 接收音乐卡片事件@sio.event
def music_card(data):
    print(f"收到音乐卡片: {data['title']} - {data['artist']}")

# 接收天气效果事件@sio.event
def weather_effect(data):
    print(f"收到天气效果: {data['effect']} - {data['city']}")

# 连接错误事件@sio.event
def connect_error(data):
    print(f"连接错误: {data}")

# 断开连接事件@sio.event
def disconnect():
    print("已断开连接")

# 连接到服务器
try:
    print("尝试连接到服务器...")
    sio.connect('http://localhost:5004')
    print("连接成功，等待响应...")
    # 等待15秒后断开连接
    time.sleep(15)
    sio.disconnect()
    print("测试完成")
except Exception as e:
    print(f"连接服务器失败: {e}")
    import traceback
    traceback.print_exc()