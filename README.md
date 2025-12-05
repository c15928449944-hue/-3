# DaiP智能聊天室

## 项目概述

DaiP智能聊天室是一个基于Flask和Socket.IO构建的实时聊天应用，支持多用户实时聊天、AI助手问答和电影分享等功能。该应用采用前后端分离的架构，后端提供WebSocket接口实现实时通信，前端使用HTML、CSS和JavaScript构建用户界面。

## 功能特性

- **实时聊天**：多用户实时消息收发，支持文本消息
- **AI助手集成**：通过`@川小农`命令与AI助手进行对话交互
- **电影分享**：通过`@电影`命令分享和播放电影链接
- **用户在线状态**：显示当前在线用户和人数
- **响应式设计**：适配不同屏幕尺寸的设备
- **消息时间显示**：每条消息显示发送时间

## 技术栈

### 后端
- **Python 3.11**：主要开发语言
- **Flask**：Web框架
- **Flask-SocketIO**：WebSocket实时通信
- **Eventlet**：异步事件处理（注意：Eventlet已被标记为弃用）

### 前端
- **HTML5/CSS3**：页面结构和样式
- **JavaScript**：交互逻辑
- **Socket.IO Client**：WebSocket客户端

## 安装与配置

### 前提条件
- Python 3.11+
- pip包管理工具

### 安装步骤

1. **克隆项目**（如果从代码仓库获取）
   ```bash
   git clone <repository-url>
   cd <repository-directory>
   ```

2. **创建虚拟环境**
   ```bash
   python -m venv venv
   ```

3. **激活虚拟环境**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

### 配置文件

项目使用`config.json`文件进行配置，确保该文件存在于项目根目录。配置项包括：
- 应用密钥
- 数据库连接信息（如需要）
- 其他应用配置参数

## 启动应用

### 开发环境启动

在项目根目录下执行以下命令：

```bash
venv\Scripts\python app.py
```

应用将启动在以下地址：
- 本地地址：http://localhost:5004
- 局域网地址：http://<your-ip-address>:5004

### 生产环境部署

对于生产环境部署，建议使用Gunicorn或uWSGI作为WSGI服务器，并配合Nginx作为反向代理。

1. **安装生产环境依赖**
   ```bash
   pip install gunicorn eventlet
   ```

2. **使用Gunicorn启动**
   ```bash
   gunicorn -k eventlet -w 1 app:app
   ```

3. **配置Nginx**（示例配置）
   ```nginx
   server {
       listen 80;
       server_name chat.example.com;

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection 'upgrade';
           proxy_set_header Host $host;
           proxy_cache_bypass $http_upgrade;
       }
   }
   ```

## 开发指南

### 项目结构

```
├── app.py              # 应用主入口
├── commands/           # 命令处理器目录
│   ├── __pycache__/    # 编译缓存
│   ├── base.py         # 命令基类
│   ├── chuannong.py    # 川小农AI助手命令处理器
│   ├── command_manager.py # 命令管理器
│   └── movie.py        # 电影分享命令处理器
├── config.json         # 配置文件
├── requirements.txt    # 依赖列表
├── static/             # 静态资源目录
├── templates/          # HTML模板目录
│   ├── chat.html       # 聊天页面
│   └── login.html      # 登录页面
└── venv/               # Python虚拟环境
```

### 添加新命令

要添加新的命令处理器，需要：

1. 在`commands`目录下创建新的命令处理器文件
2. 继承`BaseCommandHandler`基类
3. 实现必要的方法：
   - `get_command_name()`: 返回命令名称
   - `validate(message)`: 验证命令是否有效
   - `execute(message)`: 执行命令逻辑

4. 在`app.py`中注册新的命令处理器

### 前端开发

前端主要文件：
- `templates/chat.html`: 聊天页面，包含HTML结构、CSS样式和JavaScript逻辑
- `templates/login.html`: 登录页面

前端开发注意事项：
- 消息显示逻辑位于`addMessage`函数中
- WebSocket连接和事件处理在页面底部的JavaScript代码中
- 样式使用CSS变量定义主题颜色，便于统一修改

## 命令系统

应用支持以下命令：

### @川小农

AI助手命令，支持提问和问答：

```
@川小农 你是谁？
@川小农 四川农业大学在哪里？
```

川小农命令处理器支持通过正则表达式匹配问答对，并能返回相应的回答。

### @电影

电影分享命令，支持分享和播放电影链接：

```
@电影 电影链接
```

系统会解析链接并提供播放按钮。

## 故障排除

### 常见问题

1. **WebSocket连接失败**
   - 检查网络连接
   - 确认服务器正在运行
   - 检查浏览器控制台错误信息

2. **命令不响应**
   - 确保命令格式正确（@命令名 内容）
   - 检查命令处理器是否正确加载（服务器日志会显示"已加载命令处理器"）

3. **Eventlet弃用警告**
   - 当前项目使用的Eventlet已被标记为弃用
   - 未来版本可能迁移到其他异步框架，如asyncio

## 许可证

[MIT License](https://opensource.org/licenses/MIT)

## 联系方式

如有问题或建议，请联系项目维护者。