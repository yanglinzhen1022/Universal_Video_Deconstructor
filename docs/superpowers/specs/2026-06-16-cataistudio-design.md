# CatAI Studio 设计文档 (Design Specification)

## 1. 项目背景
**CatAI Studio (猫眼 AI 创作工作室)** 是一款专为小猫短视频创作者设计的 AI 辅助工具。它能够自动追踪抖音、今日头条上的热门爆款猫咪视频，利用 MiniMax 多模态大模型进行“像素级”拆解，并为创作者提供可直接用于 Kling、Veo 等 AI 视频生成工具的提示词和脚本方案。

## 2. 核心功能 (Core Features)
- **爆款雷达 (Trending Radar)**: 自动采集与手动粘贴相结合，实时获取抖音/头条萌宠频道的热门素材。
- **AI 视频解剖 (AI Analysis)**: 通过视频抽帧技术，利用 MiniMax 识别视觉特征、叙事节奏及情绪卖点。
- **提示词工作站 (Prompt Station)**: 一键生成适配主流 AI 视频平台（Kling, Veo, SeedDance）的专业提示词。
- **创作脚本重构 (Script Reconstructor)**: 基于爆款逻辑，生成全新的 AI 创作方案及 BGM/标签建议。

## 3. 技术架构 (Technical Architecture)

### 3.1 整体架构
- **前端 (Frontend)**: React + TailwindCSS + Lucide Icons (响应式工作台布局)。
- **后端 (Backend)**: Python FastAPI (高性能异步 API 服务)。
- **数据采集 (Crawler)**: 基于 Playwright/DrissionPage 的轻量级爬虫，负责获取视频源及评论。
- **AI 大脑 (AI Engine)**: 
    - **MiniMax (abab6.5g/7系列)**: 处理图片序列（视频抽帧）及文本分析。
    - **逻辑处理**: 视频抽帧预处理逻辑。

### 3.2 视频理解方案
由于 MiniMax 目前主要支持图片和文本，我们将采用**时序抽帧方案**：
1. 后端下载视频后，利用 `ffmpeg` 按 1s/帧或关键点抽取 5-10 张关键帧。
2. 将图片组及视频元数据发送给 MiniMax 多模态接口。
3. Prompt 引导模型进行时序逻辑分析和风格提取。

## 4. 界面设计 (UI Design) - 工作台布局
- **左侧 (素材库)**: 展示热门视频流及搜索/过滤功能。
- **中间 (分析区)**: 视频播放器 + AI 拆解卡片（核心卖点、视觉元素、节奏轴）。
- **右侧 (编辑器)**: AI 提示词编辑区（多平台切换） + 创作建议 + 一键复制/保存。

## 5. 数据流 (Data Flow)
1. **获取**: 爬虫 -> 原始数据 (Video URL, Meta) -> 存储 (SQLite/JSON)。
2. **处理**: 视频下载 -> 抽帧 -> 图片序列。
3. **分析**: 图片序列 + Prompt -> MiniMax -> 结构化分析 JSON。
4. **生成**: 分析结果 -> 模板引擎 -> 平台特定 Prompt。

## 6. 后续扩展计划 (Phase 2)
- 接入更多视频生成 API，实现“一键生成视频”闭环。
- 增加历史爆款案例库的深度检索。
- 移动端适配及微信小程序版本。
