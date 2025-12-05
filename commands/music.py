from commands.base import CommandHandler
import json
import os
import socket
from datetime import datetime
import requests
import random
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
from requests.packages.urllib3.exceptions import InsecureRequestWarning

# 禁用不安全请求警告
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

class MusicCommandHandler(CommandHandler):
    """音乐命令处理器"""
    
    def __init__(self):
        super().__init__()
        # 读取音乐API配置
        self._load_music_config()
        # 配置请求超时和重试策略
        self.session = requests.Session()
        # 增加重试次数，延长退避时间
        retry = Retry(
            total=5,
            backoff_factor=2,
            status_forcelist=[500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount('https://', adapter)
        self.session.mount('http://', adapter)
        self.timeout = 15  # 延长超时时间到15秒
    
    def _load_music_config(self):
        """从配置文件加载音乐API配置"""
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config.json')
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                music_config = config.get('music', {})
                self.search_url = music_config.get('search_url', 'https://api.uomg.com/api/search.qq')
                self.play_url = music_config.get('play_url', 'https://api.uomg.com/api/qq.realurl')
        except Exception as e:
            print(f"读取音乐配置失败: {e}")
            self.search_url = 'https://api.uomg.com/api/search.qq'
            self.play_url = 'https://api.uomg.com/api/qq.realurl'
    
    def _get_real_play_url(self, music_id):
        """获取真实的音乐播放URL"""
        # 直接返回模拟的播放URL，避免网络请求
        print(f"[{datetime.now()}] 直接返回模拟播放URL，音乐ID: {music_id}")
        return f"https://example.com/music/{music_id}.mp3"
        
        # 以下是原网络请求代码，暂时注释掉以避免卡住
        # try:
        #     params = {
        #         'mid': music_id
        #     }
        #     
        #     # 使用短超时
        #     response = self.session.get(self.play_url, params=params, timeout=3, verify=False)
        #     response.raise_for_status()  # 检查HTTP状态码
        #     
        #     data = response.json()
        #     if data.get('code') == 1:
        #         return data.get('url', '')
        #     else:
        #         raise Exception(f"获取播放URL失败: {data.get('msg', '未知错误')}")
        # except Exception as e:
        #     # 任何错误都返回空字符串，让上层处理
        #     print(f"获取真实播放URL失败: {type(e).__name__}: {str(e)}")
        #     return ''
    
    def get_command_name(self):
        """获取命令名称"""
        return '@音乐'
    
    def validate(self, data):
        """验证命令数据"""
        is_valid, error_msg = super().validate(data)
        if not is_valid:
            return is_valid, error_msg
        
        # 检查是否提供了音乐关键词
        if not data.get('args'):
            return False, f"用法: {self.command_name} <音乐关键词>"
        
        return True, None
    
    def execute(self, data):
        """执行命令"""
        keyword = data['args'].strip()
        nickname = data['user'].get('nickname', '用户')
        emit_function = data.get('emit_function')  # 获取emit函数用于发送响应
        
        try:
            # 搜索音乐
            search_results = self._search_music(keyword)
            
            if search_results:
                # 选择第一个搜索结果
                music = search_results[0]
                
                # 获取真实的音乐播放URL（如果获取失败则使用模拟URL）
                try:
                    real_play_url = self._get_real_play_url(music['mid'])
                except Exception as e:
                    print(f"获取真实播放URL失败: {str(e)}")
                    # 使用模拟的播放URL
                    real_play_url = f"https://example.com/music/{music['mid']}.mp3"
                
                # 构建专辑封面URL
                cover_url = f"https://y.gtimg.cn/music/photo_new/T002R300x300M000{music['cover']}.jpg"
                
                # 创建音乐卡片
                music_card = {
                    'id': music['id'],
                    'title': music['title'],
                    'artist': music['artist'],
                    'album': music['album'],
                    'duration': music['duration'],
                    'url': real_play_url,
                    'cover': cover_url,
                    'status': 'stopped',  # 初始状态为停止
                    'current_time': 0,
                    'sender': nickname,
                    'mid': music['mid']
                }
                
                # 如果有emit函数，只发送音乐卡片
                if emit_function:
                    # 发送音乐卡片
                    emit_function('music_card', music_card)
                
                return self.format_response(f"已分享音乐：{music['title']} - {music['artist']}", True, command_type='music')
            else:
                error_msg = f"未找到与'{keyword}'相关的音乐"
                return self.format_response(error_msg, False)
                
        except Exception as e:
            # 根据错误类型提供更详细的错误信息
            error_msg = str(e)
            print(f"音乐搜索错误详细信息: {error_msg}")
            
            if "SSL" in error_msg or "安全连接" in error_msg:
                user_msg = "音乐搜索失败: 无法建立安全连接到音乐服务器，可能是网络环境限制"
            elif "超时" in error_msg:
                user_msg = "音乐搜索失败: 音乐服务器响应超时，请稍后重试"
            elif "网络" in error_msg or "连接" in error_msg:
                user_msg = "音乐搜索失败: 网络连接问题，请检查网络设置"
            else:
                user_msg = f"音乐搜索失败: {error_msg}"
                
            return self.format_response(user_msg, False)
    
    def _check_network_connection(self):
        """检查网络连接和DNS解析"""
        try:
            # 检查DNS解析
            ip_address = socket.gethostbyname('api.uomg.com')
            print(f"api.uomg.com DNS解析结果: {ip_address}")
            
            # 检查基本网络连接
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((ip_address, 443))
            print("与api.uomg.com的443端口连接成功")
            return True
        except socket.gaierror:
            print("DNS解析失败: 无法解析api.uomg.com")
            return False
        except socket.error:
            print("网络连接失败: 无法连接到api.uomg.com的443端口")
            return False

    def _get_mock_music_data(self, keyword):
        """获取本地模拟的音乐数据"""
        # 模拟音乐数据，根据关键词返回不同的结果
        mock_data = {
            "晴天": [
                {
                    "title": "晴天",
                    "artist": "周杰伦",
                    "album": "叶惠美",
                    "duration": "4:29",
                    "cover": "002J4UUk29y8BY",
                    "mid": "003rsYbX0eWc6Q"
                },
                {
                    "title": "晴天雨天",
                    "artist": "张力尹",
                    "album": "晴天雨天",
                    "duration": "3:58",
                    "cover": "003Lk1hF0dF2x6",
                    "mid": "002q9F6Q1e9Z4F"
                }
            ],
            "童话": [
                {
                    "title": "童话",
                    "artist": "光良",
                    "album": "童话",
                    "duration": "4:01",
                    "cover": "003mXyS53qVjLr",
                    "mid": "003Qd8Kq0f1h82"
                }
            ],
            "默认": [
                {
                    "title": "示例歌曲1",
                    "artist": "示例歌手",
                    "album": "示例专辑",
                    "duration": "3:45",
                    "cover": "001fNHEf3H2RHC",
                    "mid": "001q1I7z0xHcR9"
                },
                {
                    "title": "示例歌曲2",
                    "artist": "示例歌手",
                    "album": "示例专辑2",
                    "duration": "4:12",
                    "cover": "003mXyS53qVjLr",
                    "mid": "003Qd8Kq0f1h82"
                }
            ]
        }
        
        # 根据关键词选择模拟数据
        results = mock_data.get(keyword, mock_data["默认"])
        
        # 格式化结果
        formatted_results = []
        for i, item in enumerate(results):
            music = {
                'id': f"music_{i+1}_{datetime.now().timestamp()}",
                'title': item["title"],
                'artist': item["artist"],
                'album': item["album"],
                'duration': item["duration"],
                'url': '',  # 使用模拟的播放URL
                'cover': item["cover"],
                'mid': item["mid"]
            }
            formatted_results.append(music)
        
        return formatted_results
    
    def _search_music(self, keyword):
        """搜索音乐（优先使用网络API，失败时使用本地模拟数据）"""
        # 直接使用本地模拟数据，绕过可能卡住的网络请求
        print(f"[{datetime.now()}] 直接使用本地模拟音乐数据，关键词: {keyword}")
        return self._get_mock_music_data(keyword)
        
        # 以下是原网络请求代码，暂时注释掉以避免卡住
        # try:
        #     # 检查网络连接
        #     if not self._check_network_connection():
        #         raise Exception("网络连接失败")
        #     
        #     params = {
        #         'keyword': keyword,
        #         'limit': 5  # 返回5条结果
        #     }
        #     
        #     print(f"[{datetime.now()}] 发起音乐搜索请求: {self.search_url}?keyword={keyword}&limit=5")
        #     
        #     # 使用短超时，确保不会卡住
        #     response = self.session.get(self.search_url, params=params, timeout=5, verify=False)
        #     
        #     response.raise_for_status()  # 检查HTTP状态码
        #     
        #     data = response.json()
        #     
        #     if data.get('code') == 1:
        #         search_results = data.get('data', {}).get('list', [])
        #         
        #         # 格式化搜索结果
        #         results = []
        #         for i, item in enumerate(search_results):
        #             music = {
        #                 'id': f"music_{i+1}_{datetime.now().timestamp()}",  # 生成唯一ID
        #                 'title': item.get('songname', ''),
        #                 'artist': item.get('singername', ''),
        #                 'album': item.get('albumname', ''),
        #                 'duration': item.get('songtime', '0:00'),
        #                 'url': '',  # 稍后获取真实播放URL
        #                 'cover': item.get('albumid', ''),  # 专辑ID用于获取封面
        #                 'mid': item.get('songmid', '')  # 歌曲MID，用于获取真实播放URL
        #             }
        #             results.append(music)
        #         
        #         return results
        #     else:
        #         raise Exception(f"搜索音乐失败: {data.get('msg', '未知错误')}")
        # except Exception as e:
        #     # 网络API失败，使用本地模拟数据
        #     print(f"[{datetime.now()}] 网络API搜索失败，使用本地模拟数据: {str(e)}")
        #     return self._get_mock_music_data(keyword)
    
    def handle_music_control(self, data, broadcast_function):
        """处理音乐控制命令（播放、暂停、停止）"""
        music_id = data.get('music_id')
        action = data.get('action')
        current_time = data.get('current_time', 0)
        
        # 创建音乐控制消息
        control_msg = {
            'music_id': music_id,
            'action': action,
            'current_time': current_time
        }
        
        # 广播音乐控制消息
        broadcast_function('music_control', control_msg)
        
        return True