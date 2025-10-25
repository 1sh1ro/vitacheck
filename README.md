# AI医疗健康助手系统 (VitaCheck)

一个基于AI的智能医疗健康助手系统，集成了OCR图像识别、智能食品分析、用药管理、健康数据追踪等功能。

## 🌟 主要功能

### 🔍 智能识别
- **食品识别**: 上传食品图片，AI分析成分、营养价值和安全性
- **药品识别**: 识别药品信息，提供用药指导
- **智能分析**: 结合用户健康数据和用药情况，提供个性化建议

### 📊 健康管理
- **健康数据记录**: 血压、血糖、血脂等健康指标管理
- **用药记录**: 用药历史记录和提醒
- **数据可视化**: 健康趋势图表展示
- **AI健康分析**: 基于历史数据的智能健康评估

### 🧠 AI功能
- **OCR识别**: 基于通义千问VL-Plus的图像识别
- **智能分析**: 基于DeepSeek-V3.2-exp的智能健康建议
- **药品知识库**: 集成Bocha API的药品信息查询
- **个性化推荐**: 结合用户健康状况的个性化建议

## 🏗️ 技术架构

### 后端技术栈
- **FastAPI**: 高性能Python Web框架
- **SQLAlchemy**: ORM数据库操作
- **SQLite**: 轻量级数据库
- **JWT**: 用户认证和授权
- **httpx**: 异步HTTP客户端

### 前端技术栈
- **React 18**: 现代化前端框架
- **Ant Design**: 企业级UI组件库
- **Vite**: 快速构建工具
- **Recharts**: 数据可视化图表库
- **Axios**: HTTP请求库

### AI服务集成
- **通义千问VL-Plus**: 图像识别和OCR
- **DeepSeek-V3.2-exp**: 智能分析和建议生成
- **Bocha API**: 药品知识库查询

## 📁 项目结构

```
ai-health-assistant/
├── backend/                 # 后端服务
│   ├── app/
│   │   ├── api/            # API路由
│   │   │   ├── auth.py     # 用户认证
│   │   │   ├── health.py   # 健康数据
│   │   │   ├── medication.py # 用药管理
│   │   │   ├── ocr.py      # OCR识别
│   │   │   ├── health_ocr.py # 健康OCR
│   │   │   └── health_analysis.py # 健康分析
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 业务逻辑
│   │   ├── schemas/        # 数据验证
│   │   ├── core/           # 核心配置
│   │   └── config.py       # 配置文件
│   ├── requirements.txt    # Python依赖
│   └── Dockerfile         # 后端容器化
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── components/     # 组件
│   │   ├── pages/          # 页面
│   │   ├── services/       # API服务
│   │   └── styles/         # 样式
│   ├── package.json        # 前端依赖
│   └── Dockerfile         # 前端容器化
├── docker-compose.yml      # Docker编排
├── nginx.conf             # Nginx配置
└── README.md              # 项目文档
```

## 🚀 快速开始

### 环境要求
- Docker & Docker Compose
- Python 3.9+
- Node.js 18+

### 使用Docker部署（推荐）

1. **克隆项目**
```bash
git clone https://github.com/1sh1ro/vitacheck.git
cd vitacheck
```

2. **配置环境变量**
```bash
# 复制配置文件
cp backend/.env.example backend/.env

# 编辑配置文件，添加API密钥
vim backend/.env
```

3. **启动服务**
```bash
# 构建并启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps
```

4. **访问应用**
- 前端界面: http://localhost
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

### 本地开发

#### 后端开发
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 前端开发
```bash
cd frontend
npm install
npm run dev
```

## 🔧 配置说明

### 环境变量配置
```bash
# 后端配置 (backend/.env)
DASHSCOPE_API_KEY=your_dashscope_api_key
SECRET_KEY=your_secret_key
DATABASE_URL=sqlite:///./health_assistant.db
```

### API密钥获取
1. **通义千问API**: 访问[阿里云DashScope](https://dashscope.aliyun.com/)获取API密钥
2. **DeepSeek API**: 访问[DeepSeek官网](https://platform.deepseek.com/)获取API密钥

## 📖 API文档

### 认证接口
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户信息

### 健康数据接口
- `GET /api/health/records` - 获取健康记录
- `POST /api/health/records` - 添加健康记录
- `GET /api/health/charts` - 获取图表数据

### 用药管理接口
- `GET /api/medication/list` - 获取用药记录
- `POST /api/medication/list` - 添加用药记录
- `GET /api/medication/knowledge/{name}` - 获取药品知识

### OCR识别接口
- `POST /api/ocr/analyze-food` - 食品识别
- `POST /api/ocr/analyze-food-smart` - 智能食品分析
- `POST /api/ocr/analyze-medicine` - 药品识别
- `GET /api/ocr/food-history` - 获取检测历史

### 健康分析接口
- `POST /api/health-analysis/analyze-overview` - AI健康分析
- `GET /api/health-analysis/history` - 获取分析历史

## 🎯 功能特色

### 智能食品分析
- **两步分析流程**: OCR识别 + 智能分析
- **个性化建议**: 结合用户健康状况和用药情况
- **风险评估**: 详细的健康风险评估和建议
- **进度可视化**: 实时显示分析进度

### 健康数据管理
- **多维度记录**: 支持血压、血糖、血脂等多种健康指标
- **趋势分析**: 智能图表展示健康数据趋势
- **AI分析**: 基于历史数据的智能健康评估

### 用药管理
- **用药记录**: 完整的用药历史管理
- **药品知识库**: 自动获取药品详细信息
- **冲突检测**: 智能检测药物相互作用

## 🔒 安全特性

- **JWT认证**: 安全的用户认证机制
- **CORS配置**: 跨域请求安全控制
- **数据加密**: 敏感数据加密存储
- **API限流**: 防止API滥用

## 📊 系统监控

### 服务状态检查
```bash
# 检查所有服务状态
docker-compose ps

# 查看服务日志
docker-compose logs -f [service_name]

# 重启服务
docker-compose restart [service_name]
```

### 健康检查
- 后端健康检查: `GET /health`
- 前端健康检查: 访问主页

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 📞 联系方式

- 项目链接: [https://github.com/1sh1ro/vitacheck](https://github.com/1sh1ro/vitacheck)
- 问题反馈: [Issues](https://github.com/1sh1ro/vitacheck/issues)

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的Python Web框架
- [React](https://reactjs.org/) - 用户界面库
- [Ant Design](https://ant.design/) - 企业级UI设计语言
- [通义千问](https://dashscope.aliyun.com/) - AI图像识别服务
- [DeepSeek](https://platform.deepseek.com/) - AI智能分析服务

---

⭐ 如果这个项目对您有帮助，请给我们一个星标！