from commands.base import CommandHandler
import requests
import json
import os
from datetime import datetime

class WeatherCommandHandler(CommandHandler):
    """天气命令处理器"""
    
    def __init__(self):
        super().__init__()
        # 读取天气API配置
        self._load_weather_config()
    
    def _load_weather_config(self):
        """从配置文件加载天气API配置"""
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config.json')
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                weather_config = config.get('weather', {})
                self.api_key = weather_config.get('api_key', '')
                self.base_url = weather_config.get('base_url', 'https://api.openweathermap.org/data/2.5/weather')
                self.weather_url = weather_config.get('weather_url', 'https://api.open-meteo.com/v1/forecast')
                self.units = weather_config.get('units', 'metric')
                self.lang = weather_config.get('lang', 'zh_cn')
                self.amap_key = weather_config.get('amap_key', '')
        except Exception as e:
            print(f"读取天气配置失败: {e}")
            self.api_key = ''
            self.base_url = 'https://api.openweathermap.org/data/2.5/weather'
            self.weather_url = 'https://api.open-meteo.com/v1/forecast'
            self.units = 'metric'
            self.lang = 'zh_cn'
            self.amap_key = ''
    
    def get_command_name(self):
        """获取命令名称"""
        return '@天气'
    
    def validate(self, data):
        """验证命令数据"""
        is_valid, error_msg = super().validate(data)
        if not is_valid:
            return is_valid, error_msg
        
        # 检查是否提供了城市名称
        if not data.get('args'):
            return False, f"用法: {self.command_name} <城市名称>"
        
        return True, None
    
    def execute(self, data):
        """执行命令"""
        city = data['args'].strip()
        nickname = data['user'].get('nickname', '用户')
        emit_function = data.get('emit_function')  # 获取emit函数用于发送响应
        
        try:
            # 调用天气API获取数据
            weather_data = self._get_weather_data(city)
            
            if weather_data:
                # 格式化天气信息
                response = self._format_weather_response(weather_data, city)
                
                # 获取天气对应的背景效果
                weather_effect = self._get_weather_effect(weather_data)
                
                # 如果有emit函数，发送天气效果通知
                if emit_function:
                    emit_function('weather_effect', {
                        'effect': weather_effect,
                        'city': city
                    })
                
                # 返回响应，由app.py统一发送
                return self.format_response(
                    message=response,
                    success=True,
                    command_type='weather',
                    weather_data=weather_data,
                    weather_effect=weather_effect
                )
            else:
                error_msg = f"无法获取{city}的天气信息，请检查城市名称是否正确"
                return self.format_response(
                    message=error_msg,
                    success=False,
                    command_type='weather'
                )
                
        except Exception as e:
            error_msg = f"获取天气信息失败: {str(e)}"
            return self.format_response(
                message=error_msg,
                success=False,
                command_type='weather'
            )
    
    def _get_coordinates(self, city):
        """
        获取城市经纬度
        :param city: 城市名称
        :return: 经纬度元组 (latitude, longitude) 及城市名称
        """
        # 常用城市经纬度映射表（避免依赖外部地理编码API）
        city_coordinates = {
            '北京': (39.9042, 116.4074, '北京'),
            '上海': (31.2304, 121.4737, '上海'),
            '广州': (23.1291, 113.2644, '广州'),
            '深圳': (22.5431, 114.0579, '深圳'),
            '成都': (30.5728, 104.0668, '成都'),
            '杭州': (30.2741, 120.1551, '杭州'),
            '重庆': (29.5630, 106.5516, '重庆'),
            '西安': (34.2658, 108.9541, '西安'),
            '武汉': (30.5928, 114.3055, '武汉'),
            '南京': (32.0603, 118.7969, '南京'),
            '天津': (39.3434, 117.3616, '天津'),
            '苏州': (31.2989, 120.5853, '苏州'),
            '长沙': (28.1125, 112.9388, '长沙'),
            '郑州': (34.8074, 113.4668, '郑州'),
            '东莞': (23.0458, 113.7478, '东莞'),
            '青岛': (36.0671, 120.3826, '青岛'),
            '沈阳': (41.8057, 123.4315, '沈阳'),
            '济南': (36.6512, 117.1201, '济南'),
            '哈尔滨': (45.8038, 126.5349, '哈尔滨'),
            '福州': (26.0614, 119.2965, '福州'),
            '长春': (43.8256, 125.3245, '长春'),
            '合肥': (31.8206, 117.2272, '合肥'),
            '昆明': (25.0389, 102.7183, '昆明'),
            '南宁': (22.8170, 108.3661, '南宁'),
            '太原': (37.8706, 112.5489, '太原'),
            '南昌': (28.6822, 115.8581, '南昌'),
            '贵阳': (26.5783, 106.7078, '贵阳'),
            '石家庄': (38.0428, 114.5149, '石家庄'),
            '厦门': (24.4798, 118.0894, '厦门'),
            '温州': (28.0104, 120.6511, '温州'),
            '雅安': (30.0094, 103.0000, '雅安')
        }
        
        # 转换为小写进行匹配
        city_lower = city.strip().lower()
        
        # 尝试在映射表中查找
        for city_name, (lat, lon, display_name) in city_coordinates.items():
            if city_name.lower() == city_lower:
                return lat, lon, display_name
        
        # 如果在映射表中未找到，尝试使用外部地理编码API
        try:
            geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
            response = requests.get(
                geocoding_url,
                params={
                    'name': city,
                    'count': 1,
                    'language': 'en',  # 使用英文提高匹配成功率
                    'format': 'json'
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('results'):
                    result = data['results'][0]
                    return result['latitude'], result['longitude'], result['name']
                else:
                    raise Exception(f"未找到城市 '{city}'")
            else:
                raise Exception(f"获取城市经纬度失败，错误码: {response.status_code}")
        except requests.exceptions.RequestException as e:
            raise Exception(f"网络请求失败: {str(e)}")
        except json.JSONDecodeError:
            raise Exception("解析地理编码数据失败")
        except Exception as e:
            # 如果所有方法都失败，尝试使用默认城市（北京）
            print(f"获取城市经纬度失败，使用默认城市: {e}")
            return city_coordinates['北京']
    
    def _get_weather_data(self, city):
        """调用Open-Meteo API获取真实天气数据"""
        try:
            # 先获取经纬度
            latitude, longitude, actual_city = self._get_coordinates(city)
            
            # 使用Open-Meteo的天气API
            weather_url = "https://api.open-meteo.com/v1/forecast"
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'current': 'temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m',
                'hourly': 'temperature_2m,precipitation_probability,weather_code',
                'daily': 'temperature_2m_max,temperature_2m_min,precipitation_probability_max',
                'timezone': 'Asia/Shanghai',
                'forecast_days': 3
            }
            
            # 发送API请求
            response = requests.get(weather_url, params=params, timeout=10)
            
            # 检查响应状态
            if response.status_code == 200:
                weather_data = response.json()
                weather_data['actual_city'] = actual_city  # 添加实际城市名称
                return weather_data
            else:
                raise Exception(f"获取天气数据失败，错误码: {response.status_code}")
        except requests.exceptions.RequestException as e:
            raise Exception(f"网络请求失败: {str(e)}")
        except json.JSONDecodeError:
            raise Exception("解析天气数据失败")
    
    def _format_weather_response(self, weather_data, city):
        """格式化天气响应消息"""
        # 天气代码到描述的映射
        weather_codes = {
            0: '晴朗',
            1: '多云',
            2: '多云',
            3: '阴天',
            45: '雾',
            48: '雾凇',
            51: '小雨',
            53: '小雨',
            55: '小雨',
            56: '冻雨',
            57: '冻雨',
            61: '中雨',
            63: '中雨',
            65: '大雨',
            66: '冻雨',
            67: '冻雨',
            71: '小雪',
            73: '小雪',
            75: '大雪',
            77: '雪粒',
            80: '阵雨',
            81: '阵雨',
            82: '强阵雨',
            85: '阵雪',
            86: '阵雪',
            95: '雷暴',
            96: '雷暴伴冰雹',
            99: '雷暴伴冰雹'
        }
        
        city_name = weather_data.get('actual_city', city)
        current = weather_data.get('current', {})
        daily = weather_data.get('daily', {})
        
        # 获取当前天气信息
        weather_code = current.get('weather_code', 0)
        weather_desc = weather_codes.get(weather_code, '未知')
        temp = current.get('temperature_2m', 0)
        feels_like = current.get('apparent_temperature', 0)
        humidity = current.get('relative_humidity_2m', 0)
        wind_speed = current.get('wind_speed_10m', 0)
        
        # 获取每日天气信息
        temp_max = daily.get('temperature_2m_max', [0])[0]
        temp_min = daily.get('temperature_2m_min', [0])[0]
        
        response = f"{city_name}的天气信息：\n"
        response += f"天气状况：{weather_desc}\n"
        response += f"当前温度：{temp}°C\n"
        response += f"体感温度：{feels_like}°C\n"
        response += f"最高温度：{temp_max}°C\n"
        response += f"最低温度：{temp_min}°C\n"
        response += f"湿度：{humidity}%\n"
        response += f"风速：{wind_speed} m/s"
        
        return response
    
    def _get_weather_effect(self, weather_data):
        """根据天气数据获取对应的背景效果"""
        # 天气代码到效果的映射
        weather_code_effects = {
            0: "sunny",    # 晴朗
            1: "cloudy",   # 多云
            2: "cloudy",   # 多云
            3: "cloudy",   # 阴天
            45: "foggy",   # 雾
            48: "foggy",   # 雾凇
            51: "rainy",   # 小雨
            53: "rainy",   # 小雨
            55: "rainy",   # 小雨
            56: "rainy",   # 冻雨
            57: "rainy",   # 冻雨
            61: "rainy",   # 中雨
            63: "rainy",   # 中雨
            65: "rainy",   # 大雨
            66: "rainy",   # 冻雨
            67: "rainy",   # 冻雨
            71: "snowy",   # 小雪
            73: "snowy",   # 小雪
            75: "snowy",   # 大雪
            77: "snowy",   # 雪粒
            80: "rainy",   # 阵雨
            81: "rainy",   # 阵雨
            82: "rainy",   # 强阵雨
            85: "snowy",   # 阵雪
            86: "snowy",   # 阵雪
            95: "thunder", # 雷暴
            96: "thunder", # 雷暴伴冰雹
            99: "thunder"  # 雷暴伴冰雹
        }
        
        current = weather_data.get('current', {})
        weather_code = current.get('weather_code', 0)
        
        return weather_code_effects.get(weather_code, "normal")