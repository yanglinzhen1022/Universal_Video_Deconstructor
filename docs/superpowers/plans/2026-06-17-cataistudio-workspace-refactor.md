# Universal Video Workspace Refactor Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transform the application into a universal AI video analysis workspace by removing cat-specific constraints, adding local file upload capabilities, and redesigning the UI into a professional 2-panel layout (Workspace Plan B).

**Architecture:**
1. Backend: Generalize the MiniMax prompt in `AnalyzerService`. Add a `POST /upload` endpoint to handle `multipart/form-data` file uploads, saving them locally before triggering the analysis workflow.
2. Frontend: Remove `Sidebar`. Redesign `App.tsx` and `AnalysisPanel` to show a side-by-side view. Add file upload handling to the header.

**Tech Stack:** FastAPI, React, TailwindCSS.

---

## File Structure

- `server/app/services/analyzer_service.py`: Update prompt.
- `server/app/api/endpoints.py`: Add `/upload` endpoint.
- `client/src/App.tsx`: Redesign layout.
- `client/src/components/WorkspacePanel.tsx`: New split-pane component replacing AnalysisPanel.
- `client/src/api.ts`: Add upload function.

---

## Tasks

### Task 1: Backend Generalization & Upload API

**Files:**
- Modify: `server/app/services/analyzer_service.py`
- Modify: `server/app/api/endpoints.py`
- Modify: `tests/backend/test_api.py`

- [ ] **Step 1: Update AnalyzerService Prompt**
In `server/app/services/analyzer_service.py`, change the MiniMax prompt (around line 53) to be universal:
```python
        # 4. Analyze with MiniMax
        prompt = """
        请仔细分析这一组视频的关键帧截图，并提供以下结构化的信息：
        1. 核心卖点：这个视频的核心吸引力或情绪价值是什么？
        2. 视觉特征：画面的主体内容、人物/动物动作、环境背景、光影和色彩风格。
        3. 创作建议：基于此风格，给出一个全新的 AI 视频创作建议。
        4. 提示词 (Prompt)：请直接给出一整段可以直接用于 Midjourney 或 Kling/Runway 生成类似风格的英文提示词。
        
        请用简洁的 Markdown 格式返回。
        """
```
*Note: Also remove the hardcoded mock responses for `abc`, `def`, `123` to let the system fail naturally or process them if they happen to be valid URLs, ensuring pure universal behavior.*

- [ ] **Step 2: Add /upload Endpoint in endpoints.py**
Add imports: `import shutil`, `import uuid`, `from fastapi import File, UploadFile`
```python
@router.post("/upload")
async def upload_and_analyze(file: UploadFile = File(...)):
    # 1. Save uploaded file to settings.UPLOAD_DIR
    file_ext = file.filename.split('.')[-1] if '.' in file.filename else 'mp4'
    safe_filename = f"upload_{uuid.uuid4().hex}.{file_ext}"
    file_path = settings.UPLOAD_DIR / safe_filename
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # 2. Analyze using the local path
        result = await analyzer_service.analyze_video(str(file_path))
        
        # 3. Clean up (optional, but good practice for large videos)
        # file_path.unlink(missing_ok=True)
        
        return result
    except Exception as e:
        if file_path.exists():
            file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=str(e))
```

- [ ] **Step 3: Write test for /upload**
In `tests/backend/test_api.py`:
```python
@pytest.mark.anyio
async def test_upload_endpoint(async_client):
    file_content = b"dummy video content"
    files = {"file": ("test.mp4", file_content, "video/mp4")}
    
    with patch("server.app.services.analyzer_service.AnalyzerService.analyze_video", new_callable=AsyncMock) as mock_analyze:
        mock_analyze.return_value = {"choices": [{"message": {"content": "Uploaded analysis"}}]}
        
        response = await async_client.post("/analyze/upload", files=files) # wait, endpoint is /upload, need to mount router correctly. Let's assume it mounts at /
        
        # Actually in main.py it's included directly, so it's just /upload
        response = await async_client.post("/upload", files=files)
        
        assert response.status_code == 200
        assert response.json() == {"choices": [{"message": {"content": "Uploaded analysis"}}]}
```

- [ ] **Step 4: Commit**
```bash
git add server/app/services/analyzer_service.py server/app/api/endpoints.py tests/backend/test_api.py
git commit -m "feat: generalize AI prompt and add local video upload endpoint"
```

### Task 2: Frontend API Client Update

**Files:**
- Modify: `client/src/api.ts`

- [ ] **Step 1: Add upload function to API client**
```typescript
// In client/src/api.ts
export const uploadAndAnalyze = async (file: File): Promise<Analysis> => {
  const formData = new FormData();
  formData.append('file', file);
  
  const res = await axios.post(`${API_BASE}/upload`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
  return res.data;
};
```

- [ ] **Step 2: Commit**
```bash
git add client/src/api.ts
git commit -m "feat: add frontend api method for file uploads"
```

### Task 3: Redesign Frontend Layout (Workspace)

**Files:**
- Modify: `client/src/App.tsx`
- Delete: `client/src/components/Sidebar.tsx`
- Delete: `client/src/components/AnalysisPanel.tsx`
- Delete: `client/src/components/EditorPanel.tsx`
- Create: `client/src/components/WorkspacePanel.tsx`
- Modify: `client/src/components/index.ts`

- [ ] **Step 1: Create WorkspacePanel**
```tsx
import { Play, Copy, Check } from 'lucide-react';
import { useState } from 'react';
import type { Analysis } from '../types';

interface WorkspacePanelProps {
  videoUrl: string | null;
  analysis: Analysis | null;
  promptText: string;
  setPromptText: (text: string) => void;
  statusText: string;
}

export const WorkspacePanel = ({ videoUrl, analysis, promptText, setPromptText, statusText }: WorkspacePanelProps) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(promptText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="flex-1 flex overflow-hidden">
      {/* Left: Video & Details */}
      <div className="w-1/2 p-6 border-r bg-gray-50 flex flex-col gap-6 overflow-y-auto">
        <div className="bg-black aspect-video rounded-xl shadow-lg flex items-center justify-center text-white/50 text-sm overflow-hidden relative">
            {videoUrl ? (
                // Use a standard video tag if it's a direct URL or blob URL. 
                // For external URLs that might block hotlinking, this might fail, but it's the intended universal behavior.
                <video src={videoUrl} controls className="w-full h-full" />
            ) : (
                "视频预览"
            )}
        </div>
        <div className="bg-white p-4 border rounded-xl shadow-sm">
            <h4 className="font-bold text-sm text-gray-500 mb-3 uppercase tracking-wider">系统状态</h4>
            <div className="flex items-center gap-2">
                <span className={`px-3 py-1 rounded-full text-xs font-bold ${statusText.includes('失败') || statusText.includes('错误') ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'}`}>
                    {statusText || '等待输入...'}
                </span>
            </div>
        </div>
      </div>

      {/* Right: Prompt Editor */}
      <div className="w-1/2 bg-white flex flex-col">
        <div className="p-4 border-b bg-gray-50 flex justify-between items-center">
            <h2 className="font-bold text-gray-700">AI 智能分析与提示词</h2>
        </div>
        <div className="p-6 flex-1 flex flex-col gap-4 overflow-y-auto">
            {analysis && analysis.choices ? (
                <div className="text-sm text-gray-700 bg-orange-50 p-4 rounded-xl border border-orange-100 leading-relaxed whitespace-pre-wrap">
                    {analysis.choices[0].message.content}
                </div>
            ) : (
                <div className="text-sm text-gray-400 italic">分析报告将显示在这里...</div>
            )}
            
            <div className="flex-1 flex flex-col gap-2 mt-4">
                <label className="text-xs font-bold text-gray-400 uppercase tracking-wider">提取的提示词编辑区 (Prompt)</label>
                <textarea 
                    value={promptText} 
                    onChange={(e) => setPromptText(e.target.value)}
                    className="flex-1 min-h-[150px] border-2 border-gray-100 rounded-xl p-4 text-sm focus:ring-2 focus:ring-blue-300 focus:outline-none font-mono resize-none shadow-inner bg-gray-50"
                    placeholder="您可以自由编辑提取出的 Prompt..."
                />
            </div>
            
            <button 
                onClick={handleCopy}
                disabled={!promptText}
                className={`py-3 rounded-xl font-bold transition-all flex items-center justify-center gap-2 ${
                    copied ? 'bg-green-500 text-white' : 'bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50'
                }`}
            >
                {copied ? <Check size={18} /> : <Copy size={18} />}
                {copied ? '已复制' : '一键复制 Prompt'}
            </button>
        </div>
      </div>
    </div>
  );
};
```

- [ ] **Step 2: Update index.ts exports**
In `client/src/components/index.ts`:
```typescript
export * from './WorkspacePanel';
```
Delete old component files to keep it clean.

- [ ] **Step 3: Redesign App.tsx Header and Logic**
```tsx
import { useState, useRef } from 'react';
import { WorkspacePanel } from './components';
import { analyzeVideo, uploadAndAnalyze } from './api';
import type { Analysis } from './types';

function App() {
  const [inputUrl, setInputUrl] = useState('');
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [promptText, setPromptText] = useState('');
  const [status, setStatus] = useState('就绪');
  const [isProcessing, setIsProcessing] = useState(false);
  
  const fileInputRef = useRef<HTMLInputElement>(null);

  const processAnalysisResult = (result: Analysis) => {
    setAnalysis(result);
    // Try to extract the english prompt from the end of the text
    const content = result.choices?.[0]?.message?.content || "";
    // Extremely basic extraction logic: look for text that looks like a prompt at the end
    const promptMatch = content.match(/(?:提示词.*[:：]|Prompt.*[:：])\s*([\s\S]+)/i);
    if (promptMatch && promptMatch[1]) {
        setPromptText(promptMatch[1].trim());
    } else {
        setPromptText(content); // fallback to raw
    }
  };

  const handleUrlAnalyze = async () => {
    if (!inputUrl.trim()) return;
    setIsProcessing(true);
    setStatus('正在解析网络视频...');
    setVideoUrl(inputUrl); // Might not play if CORS blocked, but sets intention
    setAnalysis(null);
    setPromptText('');
    
    try {
      const result = await analyzeVideo(inputUrl);
      if ((result as any).error) throw new Error((result as any).error);
      processAnalysisResult(result);
      setStatus('分析完成');
    } catch (err: any) {
      setStatus(`解析失败: ${err.message || '网络错误'}`);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    
    setIsProcessing(true);
    setStatus('正在上传并分析本地视频...');
    const localBlobUrl = URL.createObjectURL(file);
    setVideoUrl(localBlobUrl);
    setAnalysis(null);
    setPromptText('');
    
    try {
      const result = await uploadAndAnalyze(file);
      if ((result as any).error) throw new Error((result as any).error);
      processAnalysisResult(result);
      setStatus('分析完成');
    } catch (err: any) {
      setStatus(`上传分析失败: ${err.message || '网络错误'}`);
    } finally {
      setIsProcessing(false);
      // Reset input
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  return (
    <div className="flex flex-col h-screen bg-white">
      {/* Header */}
      <header className="h-16 border-b flex items-center justify-between px-8 shrink-0 bg-white z-10 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-xl flex items-center justify-center text-white font-bold text-xl shadow-md">
            AI
          </div>
          <h1 className="text-xl font-black text-gray-800 tracking-tight">
            Universal Video Deconstructor
          </h1>
        </div>
        
        <div className="flex-1 max-w-2xl mx-8 flex items-center gap-3">
           <input 
             type="text" 
             value={inputUrl}
             onChange={(e) => setInputUrl(e.target.value)}
             placeholder="粘贴网络视频直链..."
             className="flex-1 px-4 py-2 bg-gray-100 border-transparent rounded-lg text-sm focus:bg-white focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all"
             disabled={isProcessing}
           />
           <button 
             onClick={handleUrlAnalyze}
             disabled={!inputUrl.trim() || isProcessing}
             className="bg-blue-600 text-white px-6 py-2 rounded-lg text-sm font-bold shadow-md hover:bg-blue-700 disabled:opacity-50 transition-colors shrink-0"
           >
             解析链接
           </button>
           
           <div className="w-px h-6 bg-gray-300 mx-2"></div>
           
           <input 
               type="file" 
               accept="video/*" 
               className="hidden" 
               ref={fileInputRef}
               onChange={handleFileUpload}
           />
           <button 
             onClick={() => fileInputRef.current?.click()}
             disabled={isProcessing}
             className="bg-indigo-100 text-indigo-700 px-6 py-2 rounded-lg text-sm font-bold hover:bg-indigo-200 disabled:opacity-50 transition-colors shrink-0"
           >
             上传本地视频
           </button>
        </div>
      </header>

      {/* Main Workspace */}
      <WorkspacePanel 
        videoUrl={videoUrl}
        analysis={analysis}
        promptText={promptText}
        setPromptText={setPromptText}
        statusText={status}
      />
    </div>
  );
}

export default App;
```

- [ ] **Step 4: Commit**
```bash
git rm client/src/components/Sidebar.tsx client/src/components/AnalysisPanel.tsx client/src/components/EditorPanel.tsx
git add client/src/components/ index.ts App.tsx
git commit -m "refactor: implement universal workspace UI and local upload functionality"
```
