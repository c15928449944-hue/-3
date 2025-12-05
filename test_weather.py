import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from commands.weather import WeatherCommandHandler

# 创建一个模拟的emit函数
class MockEmit:
    def __call__(self, event_name, *args, **kwargs):
        print(f"[EMIT] {event_name}: {args}, {kwargs}")

# 测试天气功能
def test_weather_command():
    print("开始测试天气功能...")
    
    try:
        # 创建命令处理器实例（不需要参数）
        command_handler = WeatherCommandHandler()
        
        # 测试城市天气查询
        city = "成都"
        print(f"\n测试查询城市: {city}")
        
        # 执行命令
        result = command_handler.execute({
            "command": "天气",
            "args": city,
            "user": {"nickname": "测试用户"},
            "emit_function": MockEmit()
        })
        
        print(f"\n执行结果:")
        print(f"状态: {'成功' if result['success'] else '失败'}")
        print(f"消息: {result['message']}")
        
        if 'data' in result:
            print(f"数据: {result['data']}")
        
        print("\n天气功能测试完成!")
        return True
        
    except Exception as e:
        print(f"\n测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_weather_command()