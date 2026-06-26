# CatAI Studio - 数据库缓存与防盗链代理设计方案

本设案文档定义了 **数据库分析结果缓存 (DB Cache)** 与 **预览窗防盗链代理 (CORS Proxy)** 的实现细节。

---

## 🏗️ 1. 数据库分析结果缓存 (DB Cache)

### 1.1 业务流程
```mermaid
graph TD
    A[用户输入网络链接/口令] --> B(解析为直链 Resolved URL)
    B --> C{查询数据库 videos 表中是否存在此 URL?}
    C -- 是 --> D{查询是否有关联的 AnalysisResult?}
    D -- 是 --> E[直接返回数据库缓存结果]
    D -- 否 --> F[执行 AI 深度拆解]
    C -- 否 --> G[创建 Video 记录]
    G --> F
    F --> H[保存分析结果到 analysis_results]
    H --> I[返回 AI 分析结果给用户]
```

### 1.2 后端改造方案
在 `server/app/api/endpoints.py` 中：
1. 导入 `get_db` 与 `Session` 依赖。
2. 改造 `/analyze` 接口：
   * 使用 `Depends(get_db)` 注入数据库会话 `db`。
   * 解析出 `resolved_url` 后，检查 `Video` 表。
   * 若找到且在 `AnalysisResult` 表中有记录，则反序列化 JSON 返回。
   * 若未找到：
     * 创建并保存 `Video` 实例（`platform` 根据 URL 判定，`url=resolved_url`）。
     * 调用 `analyzer_service.analyze_video(resolved_url, video_id=video.id, db=db)`。

---

## 👁️ 2. 预览窗防盗链代理 (CORS Proxy)

### 2.1 业务背景
抖音/头条等平台视频直链带有防盗链策略，且没有配置跨域（CORS）头，前端 `<video>` 标签直接加载时可能因为跨域或 Referer 校验导致播放失败。

### 2.2 后端代理接口
在 `server/app/api/endpoints.py` 中新增 `GET /proxy` 接口：
* **输入参数**：`url: str`
* **功能逻辑**：
  1. 获取客户端请求中的 `Range` 头部。
  2. 使用 `httpx.AsyncClient` 异步流式（`stream=True`）请求目标视频。
  3. 请求头中附带特定 `User-Agent`，若客户端有 `Range` 则原样转发。
  4. 支持 HTTP 状态码 `206 Partial Content` 与 `200 OK` 的处理。
  5. 透传 `Content-Range`、`Content-Length`、`Content-Type` 和 `Accept-Ranges: bytes`，实现分片渐进式播放，保证前端拖动进度条的功能。
  6. 确保关闭 `httpx` 连接，防止资源泄漏。

---

## 🎨 3. 前端对接方案

### 3.1 代理地址转换
在前端 `App.tsx` 中：
* 增加判断：如果 `videoUrl` 存在且为网络直链（`http://` 或 `https://` 开头），前端在渲染 `<video src={...}>` 时，将其转换为代理链接。
* 代理接口地址格式：
  ```javascript
  const proxyUrl = `http://localhost:8000/proxy?url=${encodeURIComponent(originalUrl)}`;
  ```

---

## 🧪 4. 测试与验证计划

1. **后端单元测试**：
   * 编写集成测试模拟 `/analyze` 的二次调用，验证是否直接走缓存。
   * 编写 `/proxy` 的测试，模拟发送 `Range` 请求并校验响应头中是否包含 `Content-Range`。
2. **前后端联调测试**：
   * 粘贴实际的抖音直链，验证前端播放器是否能正常通过后端代理拉取视频。
   * 尝试拖动进度条，验证分片 Range 代理工作是否正常。
