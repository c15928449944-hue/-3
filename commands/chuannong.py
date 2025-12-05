from commands.base import CommandHandler
import re
import openai
from datetime import datetime

class ChuannongCommandHandler(CommandHandler):
    """川小农命令处理器"""
    
    def __init__(self):
        super().__init__()
        # 配置OpenAI客户端对接SiliconFlow（兼容0.28.0版本）
        openai.api_key = "sk-jasogcbwqnrvkatjsljgnzjwnruqjygzksxvlznwlgbjbowp"
        openai.api_base = "https://api.siliconflow.cn/v1/"
        self.model_name = "Qwen/Qwen2.5-7B-Instruct"
    
    def get_command_name(self):
        """获取命令名称"""
        return '@川小农'
    
    def validate(self, data):
        """验证命令数据"""
        is_valid, error_msg = super().validate(data)
        if not is_valid:
            return is_valid, error_msg
        
        # 检查是否提供了提问内容
        if not data.get('args'):
            return False, f"用法: {self.command_name} <你的问题>"
        
        return True, None
    
    def execute(self, data):
        """执行命令"""
        question = data['args'].strip()
        nickname = data['user'].get('nickname', '用户')
        emit_function = data.get('emit_function')  # 获取emit函数用于流式发送
        
        # 初始化回复
        full_reply = ""
        
        # 调用SiliconFlow的AI大模型
        if emit_function:
            # 如果提供了emit函数，使用流式响应实时发送
            self._get_ai_reply_stream(question, nickname, emit_function)
            # 由于使用了流式发送，这里返回None，不再返回完整结果
            return None
        else:
            # 如果没有提供emit函数，使用普通方式获取完整回复
            full_reply = self._get_ai_reply(question)
            
        # 返回AI回复，包含command_type以便前端正确识别
        return {
            'message': f'{nickname} 向川小农提问：{question}',
            'reply': full_reply,
            'command_name': self.command_name,
            'user_question': question,
            'command_type': 'chuannong',  # 添加command_type字段
            'nickname': nickname  # 确保返回发送者昵称
        }
    
    def _get_ai_reply(self, question):
        """调用AI大模型获取回复"""
        try:
            # 使用OpenAI SDK调用SiliconFlow的接口，支持流式响应（兼容0.28.0版本）
            response = openai.ChatCompletion.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "你是四川农业大学的智能助手川小农，负责回答关于学校和学习的各种问题，回答要友好、准确。"},
                    {"role": "user", "content": question}
                ],
                temperature=0.7,
                max_tokens=500,
                stream=True  # 启用流式响应
            )
            
            # 收集流式响应
            reply = ""
            for chunk in response:
                if chunk.choices[0].delta.content:
                    reply += chunk.choices[0].delta.content
            
            return reply.strip()
        except Exception as e:
            print(f"调用AI大模型失败: {e}")
            return "抱歉，我现在暂时无法回答您的问题，请稍后再试。"
    
    def _get_ai_reply_stream(self, question, nickname, emit_function):
        """调用AI大模型获取回复并流式发送给客户端"""
        try:
            # 使用OpenAI SDK调用SiliconFlow的接口，支持流式响应（兼容0.28.0版本）
            response = openai.ChatCompletion.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "你是四川农业大学的智能助手川小农，负责回答关于学校和学习的各种问题，回答要友好、准确。"},
                    {"role": "user", "content": question}
                ],
                temperature=0.7,
                max_tokens=500,
                stream=True  # 启用流式响应
            )
            
            # 初始化流式回复
            full_reply = ""
            
            # 不再发送重复的提问消息，由app.py统一处理用户消息的发送
            
            # 收集并流式发送响应
            for chunk in response:
                if chunk.choices[0].delta.content:
                    full_reply += chunk.choices[0].delta.content
                    # 通过Socket.IO实时发送最新的回复片段
                    emit_function('new_message', {
                        'nickname': '川小农',
                        'message': '',
                        'timestamp': datetime.now().strftime('%H:%M:%S'),
                        'is_command': True,
                        'command_type': 'chuannong',
                        'user_question': question,
                        'reply': full_reply,
                        'is_stream_ongoing': True
                    })
            
            # 发送最终的完整回复
            emit_function('new_message', {
                'nickname': '川小农',
                'message': '',
                'timestamp': datetime.now().strftime('%H:%M:%S'),
                'is_command': True,
                'command_type': 'chuannong',
                'user_question': question,
                'reply': full_reply.strip(),
                'is_stream_end': True
            })
            
        except Exception as e:
            print(f"调用AI大模型失败: {e}")
            # 发送错误消息
            emit_function('new_message', {
                'nickname': '川小农',
                'message': '',
                'timestamp': datetime.now().strftime('%H:%M:%S'),
                'is_command': True,
                'command_type': 'chuannong',
                'user_question': question,
                'reply': "抱歉，我现在暂时无法回答您的问题，请稍后再试。",
                'is_stream_end': True
            })
    

    
    def format_response(self, message, success=True, **kwargs):
        """格式化响应"""
        response = super().format_response(message, success)
        # 添加川小农特定的响应字段
        if success and 'reply' in kwargs:
            response['reply'] = kwargs['reply']
            response['user_question'] = kwargs.get('user_question', '')
            response['command_type'] = kwargs.get('command_type', 'chuannong')
            response['nickname'] = kwargs.get('nickname', '')
        return response