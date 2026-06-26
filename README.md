# Universal Video Deconstructor (通用视频解构工作台) 🎥

**Universal Video Deconstructor** 是一款视频多模态分析与 AI 辅助创作工具。它能够解析网络视频直链（如抖音、今日头条）或接收本地上传的视频，利用 MiniMax 多模态大模型进行深度内容拆解，并生成可直接用于创作的 AI 视频提示词和分镜脚本。

---

## 🌟 核心功能

- **👁️ AI 像素级解剖 (AI Deep Analysis)**
  - **多模态理解**：通过视频关键帧抽帧技术，识别画面主体、动作、环境风格及光影细节。
  - **内容拆解**：自动拆解视频的黄金卖点、视觉特征，并输出全新的视频创作建议。
- **🧪 AI 提示词实验室 (Creation Lab)**
  - **智能提示词**：自动生成适配 Kling (可灵)、Veo (Google) 等平台的专业 AI 视频提示词。
  - **一键管理**：支持提示词在线编辑、保存及一键复制。
- **💾 数据库缓存 (DB Cache)**
  - **秒级响应**：在数据库中对已解析的直链进行持久化，二次请求同一视频直接命中缓存返回，避免重复耗费大模型 API 额度。
- **🛡️ 防盗链代理 (CORS Proxy)**
  - **跨域播放**：内置 Range-aware 分流代理，支持前端播放器进行防盗链绕过与进度条拖动播放。

---

## 🛠️ 技术架构

### 后端 (Backend)
- **框架**: [FastAPI](https://fastapi.tiangolo.com/) (Python 3.10+)
- **AI 大脑**: [MiniMax-Text-01 (MiniMax 2.7)](https://www.minimaxi.com/) (多模态理解)
- **视频处理**: [OpenCV](https://opencv.org/) (智能抽帧)
- **数据库**: SQLite + SQLAlchemy (本地持久化)

### 前端 (Frontend)
- **框架**: React 18 + TypeScript + Vite
- **样式**: TailwindCSS
- **图标**: Lucide Icons
- **状态/请求**: Axios

---

## 🚀 快速开始

### 1. 准备环境

确保您的系统中已安装 **Python 3.10+** 和 **Node.js 18+**。

#### 依赖安装
```bash
# 安装后端依赖
pip install fastapi uvicorn sqlalchemy pydantic-settings httpx opencv-python pytest pytest-asyncio anyio

# 安装前端依赖
cd client
npm install
```

### 2. 配置 API 密钥

在项目根目录下创建一个 `.env` 文件：

```text
MINIMAX_API_KEY=您的_MiniMax_API_Key
TIANAPI_KEY=您的_天行数据_API_Key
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
- 访问 `http://localhost:5173` 进入工作台。

---

## 📁 项目结构

```text
.
├── server/
│   ├── main.py              # 应用入口 (FastAPI)
│   ├── app/
│   │   ├── core/            # 核心配置
│   │   ├── db/              # 数据库模型与连接
│   │   ├── api/             # API 路由 (Analyze/Proxy)
│   │   └── services/        # 业务逻辑 (Video/MiniMax/Parser)
├── client/                  # 前端 React 项目
│   ├── src/
│   │   ├── App.tsx          # 界面逻辑组装
│   │   ├── api.ts           # API 请求配置
│   │   └── index.css        # 全局样式
├── tests/                   # 后端自动化测试套件
└── videodeconstructor.db    # 本地 SQLite 缓存数据库
```

---

## ⚖️ 免责声明
本工具仅用于创作辅助和灵感参考，请在遵守相关平台服务条款的前提下使用。
