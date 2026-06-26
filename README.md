# CatAI Studio (猫眼 AI 创作工作室) 🐱

**CatAI Studio** 是一款专为小猫短视频创作者量身定制的 AI 辅助工作站。它能够自动化追踪全网（抖音、今日头条）热门猫咪视频，利用 MiniMax 多模态大模型进行深度内容拆解，并生成可直接用于创作的 AI 视频提示词和分镜脚本。

---

## 🌟 核心功能

- **🔥 爆款趋势雷达 (Trending Radar)**
  - 自动化采集抖音、今日头条上的热门萌宠视频。
  - 实时分析热度增量，筛选最具参考价值的爆款素材。
- **👁️ AI 像素级解剖 (AI Deep Analysis)**
  - **多模态理解**：通过视频关键帧抽帧技术，识别猫咪动作、环境风格及光影细节。
  - **情绪洞察**：分析爆款背后的情绪价值（治愈、反差萌、沙雕等）。
  - **结构拆解**：自动切分视频节奏轴（黄金3秒、主体内容、互动结尾）。
- **🧪 AI 创作实验室 (Creation Lab)**
  - **智能提示词**：自动生成适配 Kling (可灵)、Veo (Google)、SeedDance 的专业 AI 视频提示词。
  - **方案重构**：基于爆款逻辑，提供 3 套不同的 AI 创作衍生方案。
  - **一键管理**：支持提示词在线编辑、保存及一键复制。

---

## 🛠️ 技术架构

### 后端 (Backend)
- **框架**: [FastAPI](https://fastapi.tiangolo.com/) (Python 3.10+)
- **AI 大脑**: [MiniMax-Text-01 (MiniMax 2.7)](https://www.minimaxi.com/) (多模态理解)
- **数据采集**: [DrissionPage](https://drissionpage.cn/) (轻量级自动化采集)
- **视频处理**: [OpenCV](https://opencv.org/) (智能抽帧)
- **数据库**: SQLite + SQLAlchemy (本地持久化)

### 前端 (Frontend)
- **框架**: React 18 + TypeScript
- **构建工具**: Vite
- **样式**: TailwindCSS
- **图标**: Lucide Icons
- **状态/请求**: Axios

---

## 🚀 快速开始

### 1. 准备环境

确保您的系统中已安装 **Python 3.10+** 和 **Node.js 18+**。

#### 克隆与依赖安装
```bash
# 安装后端依赖
pip install fastapi uvicorn sqlalchemy pydantic-settings httpx DrissionPage opencv-python pytest pytest-asyncio anyio

# 安装前端依赖
cd client
npm install
```

### 2. 配置 API 密钥

在项目根目录下创建一个 `.env` 文件（已为您创建好模板）：

```text
MINIMAX_API_KEY=您的_MiniMax_API_Key
MINIMAX_GROUP_ID=您的_Group_ID
MINIMAX_MODEL=Minimax-Text-01
```

### 3. 启动服务

您可以开启两个终端窗口分别启动前后端：

#### 启动后端 (API Server)
```bash
# 在项目根目录下执行
PYTHONPATH=. uvicorn server.main:app --reload --port 8000
```
- 访问 `http://localhost:8000/health` 检查后端状态。
- 访问 `http://localhost:8000/docs` 查看 Swagger API 文档。

#### 启动前端 (Workbench UI)
```bash
# 进入 client 目录执行
cd client
npm run dev
```
- 访问 `http://localhost:5173` 进入 CatAI Studio 工作台。

---

## 💡 常见问题 (FAQ)

- **Q: 为什么视频无法播放？**
  - A: 目前预览窗主要用于路径展示。由于抖音/头条的防盗链机制，直接播放需要处理 Header 转发。本工具核心在于 **AI 抽帧分析**，不依赖浏览器实时播放。
- **Q: 爬虫采集失败怎么办？**
  - A: 爬虫依赖网页结构。如果采集失效，您可以手动粘贴视频链接到顶部的“一键解析”框中进行深度分析。
- **Q: 如何修改抽帧数量？**
  - A: 在 `server/app/services/analyzer_service.py` 中修改 `count` 参数即可。

---

## 📁 项目结构

```text
.
├── server/
│   ├── main.py              # 应用入口 (FastAPI)
│   ├── app/
│   │   ├── core/            # 核心配置 (Config/Settings)
│   │   ├── db/              # 数据库模型 (SQLAlchemy Models)
│   │   ├── api/             # API 路由 (Analyze/Trends)
│   │   └── services/        # 业务逻辑 (Video/MiniMax/Crawler/Ingestion)
├── client/                  # 前端 React 项目
│   ├── src/
│   │   ├── components/      # UI 组件 (Sidebar/AnalysisPanel/Editor)
│   │   ├── api.ts           # 后端对接
│   │   └── App.tsx          # 界面逻辑组装
├── docs/                    # 项目文档 & 设计全案
└── tests/                   # 后端自动化测试套件
```

---

## 📝 创作建议使用流程

1. **同步热点**：在工作台左侧点击“刷新”按钮，获取当前抖音/头条上的热门猫咪视频。
2. **选择分析**：选中一个视频，点击“开始 AI 深度拆解”。
3. **获取方案**：在中间区域查看 AI 生成的内容分析，包括视觉特征和脚本建议。
4. **生成创作**：在右侧编辑器中获取生成的 AI 提示词，复制到 Kling/Veo 等平台开始生成您的新视频。

---

## ⚖️ 免责声明
本工具仅用于创作辅助和灵感参考，请在遵守相关平台（抖音、今日头条、MiniMax）服务条款的前提下使用。
