# 🎬 Universal Video Deconstructor (万能视频解构工作台)

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python Version" />
  <img src="https://img.shields.io/badge/Node.js-18%2B-green?style=for-the-badge&logo=node.js&logoColor=white" alt="Node.js Version" />
  <img src="https://img.shields.io/badge/React-18-blue?style=for-the-badge&logo=react&logoColor=white" alt="React" />
  <img src="https://img.shields.io/badge/FastAPI-v0.100%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/MiniMax_AI-2.7-purple?style=for-the-badge" alt="MiniMax" />
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License" />
</p>
**Universal Video Deconstructor** 是一款为新媒体创作者、AI 视频导演和爆款内容研究员打造的原生 **多模态视频内容拆解与智能重构工作站**。

只需粘贴一个视频直链或直接上传本地视频，系统将自动利用 **OpenCV** 进行像素级智能抽帧，结合 **MiniMax 2.7 多模态大模型 (MiniMax-Text-01)** 深度解构画面，精准提取黄金卖点、镜头特征和视觉细节，并生成适配 Kling (可灵)、Veo (Google)、Midjourney 等平台的专业 AI 创作提示词 (Prompt)。

---

<p align="center">
  <img src="docs/images/workbench_mockup.jpg" alt="Universal Video Deconstructor Mockup" width="800" />
</p>

---

## 🌟 核心功能

*   **👁️ 多模态像素级拆解 (AI Deep Analysis)**
    *   **智能抽帧**：基于 OpenCV 算法自动提取视频中最具代表性的 5 帧关键截图。
    *   **黄金卖点剖析**：深度洞察爆款视频背后的情绪价值、核心受众与流量密码。
    *   **视觉特征提取**：精细识别画面的主体动作、服饰风格、光影基调、场景构图与色彩对比。
*   **🧪 AI 创作实验室 (Creation Prompt Lab)**
    *   **一键重构 Prompt**：自动转译生成可以直接应用于主流 AI 视频生成器（可灵/Runway/Veo）的专业英文提示词。
    *   **在线编辑区**：支持在提示词编辑区直接微调和二次润色。
    *   **快捷复制反馈**：具备优雅的微交互成功状态提示。
*   **⚡ 高性能 SQLite 二次解析缓存 (DB Cache)**
    *   引入 SQLite 数据持久化与缓存查询机制。同一网络视频二次请求时，**响应时间由 18秒 降至 13毫秒**，节省高达 99.9% 的大模型 API 消耗。
*   **🛡️ 独家 Range-aware CORS 视频流代理 (CORS Proxy)**
    *   完美解决抖音等各大短视频平台视频直链在浏览器端的 **跨域 (CORS) 限制** 与 **防盗链保护**。
    *   支持标准的 **HTTP Range 头部（206 Partial Content）分片流传输**，播放器可顺畅快进、快退与任意时间定位，流畅性达到原生播放体验。
    *   **SSRF 安全防范**：代理层对解析的主机进行 IP 深度过滤，禁止 loopback/private/link-local 等私有内网段请求，防止服务端请求伪造漏洞。

---

## 🔄 系统工作流架构

```mermaid
sequenceDiagram
    autonumber
    actor User as 创作者 (User)
    participant FE as React 工作台 (Frontend)
    participant BE as FastAPI 服务端 (Backend)
    participant DB as SQLite 数据库 (DB)
    participant AI as MiniMax 2.7 (LLM)

    User->>FE: 粘贴视频直链/上传本地文件
    FE->>BE: 发起请求 (POST /analyze)
    alt 若输入为网络直链 (启用缓存)
        BE->>DB: 查询是否已有视频解析记录
        alt 缓存命中 (Cache Hit)
            DB-->>BE: 返回已存储的分析结果
            BE-->>FE: 13ms 瞬间响应结果
        end
    end
    
    alt 缓存未命中/本地文件 (执行分析)
        BE->>BE: 智能分析下载与抽帧 (OpenCV)
        BE->>AI: 传输 Base64 截图帧 + 深度解构 Prompt
        AI-->>BE: 返回结构化分析 Markdown 及英文 Prompt
        alt 若为网络视频
            BE->>DB: 保存视频及 AI 分析结果 (analysis_results)
        end
        BE-->>FE: 返回最终解析报告与提示词
    end
    
    FE->>BE: 播放器请求视频流 (GET /proxy?url=...)
    BE->>BE: SSRF 安全校验与代理转发 (带 Range Header)
    BE-->>FE: 返回 206 分片流数据
    FE-->>User: 静音循环流畅预览，创作者复制 Prompt
```

---

## 🛠️ 技术架构

| 模块 | 关键技术 | 职责说明 |
| :--- | :--- | :--- |
| **前端 (Frontend)** | React 18 + TS + Vite + TailwindCSS + Lucide | 提供流畅的双栏式工作台，脉冲加载骨架屏，播放器 Range 对接 |
| **后端 (Backend)** | FastAPI (Python 3.10+) + Uvicorn | 路由分发、流式代理处理、高并发异步生命周期管控 |
| **视频处理 (Vision)** | OpenCV-Python | 视频流打开、自适应间隔关键帧抽取、高质量 JPG 帧转换 |
| **AI 多模态 (LLM)** | MiniMax-Text-01 | 多图 Base64 并行混合上下文多模态智能拆解 |
| **存储 (Database)** | SQLAlchemy + SQLite | 缓存数据持久化与结构映射，保证查询一致性 |

---

## 🚀 快速启动

确保系统已安装 **Python 3.10+** 和 **Node.js 18+**。

### 1. 克隆项目与安装依赖

```bash
# 克隆仓库
git clone https://github.com/yourusername/universal-video-deconstructor.git
cd universal-video-deconstructor

# 安装后端依赖
pip install fastapi uvicorn sqlalchemy pydantic-settings httpx opencv-python pytest pytest-asyncio anyio

# 安装前端依赖
cd client
npm install
```

### 2. 配置环境变量

在项目根目录下创建一个 `.env` 文件：

```text
MINIMAX_API_KEY=您的_MiniMax_API_Key
TIANAPI_KEY=您的_天行数据_API_Key (可选，用于解析特定分享口令)
VITE_API_BASE=http://localhost:8000
```

### 3. 运行服务

您需要开启两个终端窗口分别启动后端 API 和前端界面：

#### 启动后端 (Port 8000)
```bash
# 根目录下执行
PYTHONPATH=. uvicorn server.main:app --reload --port 8000
```
-   健康检查：`http://localhost:8000/health`
-   API 交互文档：`http://localhost:8000/docs`

#### 启动前端 (Port 5173)
```bash
# client 目录下执行
cd client
npm run dev
```
-   访问浏览器 **`http://localhost:5173`** 进入视频解构实验室。

---

## 🧪 自动化测试

项目配备了完善的后端单元与集成测试套件，覆盖了所有的多模态提取、缓存命中、安全代理以及表结构。

```bash
# 运行全部 29 个测试用例
PYTHONPATH=. pytest -v
```

---

## 📁 目录结构说明

```text
.
├── server/
│   ├── main.py              # 服务入口，绑定 HTTP 客户端 lifespan 周期
│   └── app/
│       ├── api/             # 路由层：包括核心解析及支持 Range 请求的 SSRF 过滤器
│       ├── core/            # 配置管理
│       ├── db/              # SQLAlchemy 模型定义与本地连接
│       └── services/        # 核心逻辑 (OpenCV 智能抽帧、MiniMax 多模态)
├── client/                  # 前端 React (Vite) 项目
│   ├── src/
│   │   ├── App.tsx          # 工作台 UI，包含代理路径自适应判断
│   │   └── api.ts           # 自动适配开发环境与生产环境的请求网关
│   └── tsconfig.json
├── tests/                   # 自动化测试套件
└── videodeconstructor.db    # 本地 SQLite 缓存数据库
```

---

## ⚖️ 开源协议与免责声明

*   本系统采用 [MIT License](LICENSE) 开源协议。
*   本工具仅用于学术研究与辅助创作，任何商业滥用或侵权行为由使用者自行承担责任，与开发团队无关。
