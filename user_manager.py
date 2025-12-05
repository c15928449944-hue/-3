import json
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class UserManager:
    """用户管理器，负责用户的注册、登录和密码管理"""
    
    def __init__(self):
        self.users_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'users.json')
        self._ensure_users_file_exists()
    
    def _ensure_users_file_exists(self):
        """确保用户数据文件存在，如果不存在则创建"""
        if not os.path.exists(self.users_file):
            initial_data = {
                "users": [],
                "next_id": 1
            }
            with open(self.users_file, 'w', encoding='utf-8') as f:
                json.dump(initial_data, f, ensure_ascii=False, indent=4)
    
    def _read_users(self):
        """读取用户数据"""
        try:
            with open(self.users_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"读取用户数据失败: {e}")
            return {"users": [], "next_id": 1}
    
    def _write_users(self, data):
        """写入用户数据"""
        try:
            with open(self.users_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"写入用户数据失败: {e}")
            return False
    
    def register_user(self, username, password, nickname):
        """
        注册新用户
        
        Args:
            username: 用户名
            password: 密码
            nickname: 昵称
            
        Returns:
            tuple: (是否成功, 消息)
        """
        if not username or not password or not nickname:
            return False, "用户名、密码和昵称不能为空"
        
        if len(username) < 3 or len(username) > 20:
            return False, "用户名长度必须在3-20个字符之间"
        
        if len(password) < 6:
            return False, "密码长度不能少于6个字符"
        
        if len(nickname) < 2 or len(nickname) > 20:
            return False, "昵称长度必须在2-20个字符之间"
        
        users_data = self._read_users()
        
        # 检查用户名是否已存在
        for user in users_data['users']:
            if user['username'] == username:
                return False, "用户名已存在"
        
        # 检查昵称是否已存在
        for user in users_data['users']:
            if user['nickname'] == nickname:
                return False, "昵称已存在"
        
        # 创建新用户
        new_user = {
            "id": users_data['next_id'],
            "username": username,
            "password": generate_password_hash(password),  # 密码加密
            "nickname": nickname,
            "created_at": datetime.now().isoformat()
        }
        
        users_data['users'].append(new_user)
        users_data['next_id'] += 1
        
        if self._write_users(users_data):
            return True, "注册成功"
        else:
            return False, "注册失败，请稍后重试"
    
    def authenticate_user(self, username, password):
        """
        用户登录验证
        
        Args:
            username: 用户名
            password: 密码
            
        Returns:
            tuple: (是否成功, 用户信息或错误消息)
        """
        users_data = self._read_users()
        
        for user in users_data['users']:
            if user['username'] == username:
                if check_password_hash(user['password'], password):
                    # 不返回密码信息
                    user_info = {
                        "id": user['id'],
                        "username": user['username'],
                        "nickname": user['nickname'],
                        "created_at": user['created_at']
                    }
                    return True, user_info
                else:
                    return False, "密码错误"
        
        return False, "用户名不存在"
    
    def get_user_by_username(self, username):
        """
        根据用户名获取用户信息
        
        Args:
            username: 用户名
            
        Returns:
            dict或None: 用户信息或None
        """
        users_data = self._read_users()
        
        for user in users_data['users']:
            if user['username'] == username:
                # 不返回密码信息
                return {
                    "id": user['id'],
                    "username": user['username'],
                    "nickname": user['nickname'],
                    "created_at": user['created_at']
                }
        
        return None
    
    def get_user_by_id(self, user_id):
        """
        根据用户ID获取用户信息
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict或None: 用户信息或None
        """
        users_data = self._read_users()
        
        for user in users_data['users']:
            if user['id'] == user_id:
                # 不返回密码信息
                return {
                    "id": user['id'],
                    "username": user['username'],
                    "nickname": user['nickname'],
                    "created_at": user['created_at']
                }
        
        return None