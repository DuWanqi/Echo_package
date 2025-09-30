# AI异世界冒险游戏

一款基于AI大模型的角色养成类文字冒险游戏。玩家可以上传自定义角色图片，创建专属角色设定，进入哈利波特魔法世界进行冒险，通过AI生成的任务和决策来"唤醒"角色记忆，最终收集和培养专属的AI角色库。

## 🎮 游戏特色

- **AI驱动的动态剧情**：所有任务和剧情通过OpenRouter API实时生成
- **角色个性化养成**：玩家自定义角色背景，AI判断行为一致性
- **沉浸式魔法世界**：基于哈利波特世界观的冒险体验
- **角色收集与互动**：成功唤醒的角色可进行对话和对战

## 🚀 快速开始

### 系统要求

- Python 3.8+
- Windows 10+ / macOS 10.14+ / Linux
- 至少 2GB 可用磁盘空间

### 安装步骤

1. **克隆项目**
```bash
cd d:\deepseekGame\new_world
```

2. **创建虚拟环境（推荐）**
```bash
python -m venv new_world

# Windows
new_world\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **启动游戏**
```bash
python run_game.py
```

4. **访问游戏**
   - 打开浏览器访问：http://localhost:5000

### API配置

游戏需要OpenRouter API才能正常工作：

1. 访问 [OpenRouter官网](https://openrouter.ai) 注册账号
2. 生成API密钥
3. 在游戏设置页面配置API密钥

## 📖 游戏玩法

### 1. 创建角色
- 上传角色图片
- 设定角色背景故事和性格特征
- 选择AI生成立绘或手动上传

### 2. 开始冒险
- 选择哈利波特魔法世界
- 从九又四分之三站台开始冒险
- 完成15个关卡的挑战

### 3. 角色觉醒
- AI根据你的决策判断是否符合角色设定
- 觉醒成功的角色将加入角色库
- 可以与觉醒的角色对话

### 4. 角色互动
- 与觉醒角色进行对话
- 让两个角色进行对战
- 收集和管理你的角色库

## 🛠️ 技术架构

- **后端框架**：Python Flask
- **前端技术**：HTML5 + CSS3 + JavaScript + Bootstrap
- **AI服务**：OpenRouter API
- **数据存储**：SQLite数据库
- **部署环境**：本地部署

## 📁 项目结构

```
异世界冒险/
├── app.py                    # Flask应用入口
├── config.py                 # 配置管理
├── run_game.py              # 游戏启动脚本
├── requirements.txt          # 依赖包列表
│
├── models/                   # 数据模型
│   ├── character.py         # 角色模型
│   ├── adventure.py        # 冒险记录模型
│   └── battle.py           # 对战记录模型
│
├── services/               # 业务服务层
│   ├── ai_service.py       # AI服务接口
│   ├── character_service.py # 角色管理服务
│   ├── adventure_service.py # 冒险流程服务
│   └── battle_service.py    # 对战系统服务
│
├── routes/                 # 路由控制器
│   ├── main.py            # 主页路由
│   ├── character.py       # 角色管理路由
│   ├── adventure.py       # 冒险系统路由
│   └── settings.py        # 设置页面路由
│
├── templates/             # HTML模板
│   ├── base.html         # 基础模板
│   ├── index.html        # 主页模板
│   ├── character/        # 角色相关模板
│   ├── adventure/        # 冒险相关模板
│   └── settings/         # 设置相关模板
│
├── static/               # 静态资源
│   ├── css/             # 样式文件
│   ├── js/              # JavaScript文件
│   ├── images/          # 图片资源
│   └── uploads/         # 用户上传文件
│
└── data/                # 数据文件
    └── game.db         # SQLite数据库
```

## ⚙️ 配置说明

### API模型选择

支持多种AI模型：

- **Claude 3 Haiku**（推荐）：性价比最高
- **Claude 3 Sonnet**：平衡的选择
- **GPT-3.5 Turbo**：快速响应
- **GPT-4**：最高质量
- **deepseek/deepseek-chat-v3.1:free**：免费
### 游戏设置

- 界面主题：魔法主题
- 难度设置：简单/普通/困难
- 语言设置：中文

## 🔧 开发说明

### 添加新世界

1. 在 `services/adventure_service.py` 中添加世界配置
2. 创建对应的Prompt模板
3. 更新前端世界选择页面

### 自定义AI模型

1. 在 `services/ai_service.py` 中添加新模型
2. 更新设置页面的模型选项
3. 测试模型兼容性

## 📝 更新日志

### v1.0.0 (2024-09-06)
- 初始版本发布
- 支持角色创建和冒险系统
- 实现哈利波特世界冒险
- 角色库和对战功能
- OpenRouter API集成

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork项目
2. 创建特性分支
3. 提交更改
4. 发起Pull Request

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🎯 常见问题

### Q: API调用失败怎么办？
A: 检查API密钥是否正确，网络连接是否正常。

### Q: 角色觉醒失败的原因？
A: 确保决策符合角色背景设定，AI会根据一致性判断觉醒结果。

### Q: 如何备份游戏数据？
A: 复制 `data/game.db` 文件即可备份所有游戏数据。

### Q: 支持哪些图片格式？
A: 支持 PNG、JPG、JPEG、GIF 格式，最大16MB。

## 📞 联系我们

- 项目主页：[GitHub Repository]
- 问题反馈：[GitHub Issues]
- 邮箱：your-email@example.com

---

🌟 如果你喜欢这个项目，请给我们一个Star！