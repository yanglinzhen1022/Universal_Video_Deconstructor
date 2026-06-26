import { useState, useRef } from 'react';
import { analyzeVideo, uploadAndAnalyze, API_BASE } from './api';
import type { Analysis } from './types';
import { Copy, Check } from 'lucide-react'; 

function App() {
  const [inputUrl, setInputUrl] = useState('');
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [promptText, setPromptText] = useState('');
  const [status, setStatus] = useState('就绪，等待您的输入...'); 
  const [isProcessing, setIsProcessing] = useState(false);
  const [copied, setCopied] = useState(false);
  
  const fileInputRef = useRef<HTMLInputElement>(null);

  const extractPrompt = (result: Analysis): string => {
    const content = result.choices?.[0]?.message?.content || "";
    const promptMatch = content.match(/(?:提示词 \(Prompt\)[:：]|[Pp]rompt[:：])\s*([\s\S]+)/i);
    if (promptMatch && promptMatch[1]) {
        return promptMatch[1].trim();
    }
    return content;
  };

  const processAnalysisResult = (result: Analysis) => {
    setAnalysis(result);
    setPromptText(extractPrompt(result));
  };

  const handleUrlAnalyze = async () => {
    if (!inputUrl.trim()) {
      setStatus('请输入视频直链或抖音分享口令。');
      return;
    }
    setIsProcessing(true);
    setStatus('正在解析网络视频...');
    setVideoUrl(null);
    setAnalysis(null);
    setPromptText('');
    
    try {
      const result = await analyzeVideo(inputUrl);
      if (result && (result as any).error) throw new Error((result as any).error);
      setVideoUrl(inputUrl);
      processAnalysisResult(result);
      setStatus('分析完成');
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || err.message || '未知错误';
      setStatus(`解析失败: ${errorMessage}`);
      console.error('Analysis failed:', err);
      setAnalysis({ error: errorMessage, choices: [] });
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
      if (result && (result as any).error) throw new Error((result as any).error);
      processAnalysisResult(result);
      setStatus('分析完成');
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || err.message || '未知错误';
      setStatus(`上传分析失败: ${errorMessage}`);
      console.error('Upload analysis failed:', err);
      setAnalysis({ error: errorMessage, choices: [] });
    } finally {
      setIsProcessing(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleCopyPrompt = () => {
    navigator.clipboard.writeText(promptText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const renderMarkdownToHtml = (markdown: string): string => {
    let html = markdown;
    
    // Escape standard HTML tags to prevent XSS
    html = html
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');

    // Convert headers (###, ##, #)
    html = html.replace(/^### (.*$)/gim, '<h3 class="text-lg font-bold text-blue-900 mt-4 mb-2">$1</h3>');
    html = html.replace(/^## (.*$)/gim, '<h2 class="text-xl font-extrabold text-blue-900 mt-5 mb-3">$1</h2>');
    html = html.replace(/^# (.*$)/gim, '<h1 class="text-2xl font-black text-blue-950 mt-6 mb-4">$1</h1>');

    // Convert bold (**text**)
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong class="text-blue-950 font-bold">$1</strong>');

    // Convert italic (*text*)
    html = html.replace(/\*(.*?)\*/g, '<em class="italic text-gray-800">$1</em>');

    // Convert unordered lists (- or *)
    html = html.replace(/^\s*[-*]\s+(.*$)/gim, '<li class="ml-4 list-disc mb-1 text-gray-700">$1</li>');

    // Convert blockquotes (> text)
    html = html.replace(/^\s*>\s+(.*$)/gim, '<blockquote class="border-l-4 border-blue-500 pl-4 italic text-gray-600 my-2">$1</blockquote>');

    // Convert double newlines to paragraphs
    html = html.split(/\n\s*\n/g).map(p => {
      const trimmed = p.trim();
      if (trimmed.startsWith('<h') || trimmed.startsWith('<li') || trimmed.startsWith('<blockquote')) {
        return p;
      }
      return `<p class="mb-3 text-gray-700 leading-relaxed">${p}</p>`;
    }).join('\n');

    // Replace remaining single newlines with <br/> inside elements
    html = html.replace(/\n/g, '<br/>');

    return html;
  };

  return (
    <div className="flex flex-col h-screen overflow-hidden bg-gray-50/50">
      {/* Header */}
      <header className="h-16 border-b border-gray-200 bg-white flex items-center justify-between px-8 shrink-0 shadow-sm">
        <div className="flex items-center gap-3">
          {/* Blue play button icon */}
          <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white shadow-sm">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z"></path>
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
            </svg>
          </div>
          <h1 className="text-xl font-bold text-gray-950 tracking-tight">
            Universal Video Deconstructor
          </h1>
        </div>
        
        <div className="flex items-center gap-2 text-sm text-gray-500 font-medium">
          {/* Circular sparkle icon */}
          <svg className="w-4 h-4 text-blue-500 animate-pulse" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path>
          </svg>
          <span>Powered by MiniMax 2.7 Multi-modal AI</span>
        </div>
      </header>

      {/* Main Workspace */}
      <main className="flex-1 flex p-6 gap-6 overflow-hidden">
        {/* Left Column */}
        <section className="flex-1 flex flex-col gap-6 overflow-hidden">
          {/* Module 1: Video Preview */}
          <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm flex flex-col flex-1 overflow-hidden">
            <h2 className="text-base font-bold text-gray-800 mb-4 shrink-0">视频预览</h2>
            <div className="flex-1 bg-black rounded-xl overflow-hidden flex items-center justify-center relative shadow-inner">
              {videoUrl ? (
                (() => {
                  // 仅对以 http:// 或 https:// 开头的网络视频直链启用代理
                  const isNetworkUrl = 
                    (videoUrl.startsWith('http://') || videoUrl.startsWith('https://')) && 
                    !videoUrl.startsWith(window.location.origin) &&
                    !videoUrl.startsWith(API_BASE);
                  
                  const videoSrc = isNetworkUrl 
                    ? `${API_BASE}/proxy?url=${encodeURIComponent(videoUrl)}` 
                    : videoUrl;
                    
                  return (
                    <video 
                      src={videoSrc} 
                      controls 
                      autoPlay 
                      muted 
                      loop 
                      className="w-full h-full object-contain"
                    ></video>
                  );
                })()
              ) : (
                <span className="text-gray-400 text-sm font-medium">视频将在此处播放</span>
              )}
            </div>
          </div>

          {/* Module 2: Input & Status */}
          <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm flex flex-col gap-4 shrink-0">
            <div className="flex items-center gap-3">
              <input 
                type="text" 
                placeholder="粘贴视频直链或抖音分享口令..." 
                className="flex-1 px-4 py-3 rounded-xl bg-gray-50 border border-gray-200 text-sm text-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent placeholder-gray-400 transition-all shadow-sm" 
                value={inputUrl}
                onChange={(e) => setInputUrl(e.target.value)}
                disabled={isProcessing}
              />
              <button 
                className="px-6 py-3 rounded-xl text-sm font-bold bg-blue-600 text-white hover:bg-blue-700 active:scale-95 transition-all shadow-md disabled:opacity-50 disabled:pointer-events-none" 
                onClick={handleUrlAnalyze}
                disabled={!inputUrl.trim() || isProcessing}
              >
                解析链接
              </button>
            </div>
            
            <div className="text-gray-400 text-xs font-semibold uppercase tracking-wider pl-1">或</div>
            
            <div className="flex justify-between items-center">
              <div>
                <input 
                  type="file" 
                  id="fileUpload" 
                  className="hidden" 
                  ref={fileInputRef}
                  onChange={handleFileUpload}
                  disabled={isProcessing}
                  accept="video/*"
                />
                <label htmlFor="fileUpload" className="inline-flex px-6 py-3 rounded-xl text-sm font-bold bg-indigo-50 text-indigo-700 hover:bg-indigo-100 active:scale-95 transition-all shadow-sm cursor-pointer disabled:opacity-50">
                  上传本地视频
                </label>
              </div>

              {/* Status Indicator */}
              <div className="flex items-center space-x-2.5 bg-gray-50 border border-gray-100 px-4 py-2.5 rounded-xl shadow-sm">
                <span className="relative flex h-2.5 w-2.5">
                  <span className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${
                    isProcessing ? 'bg-orange-400' : status.startsWith('解析失败') || status.startsWith('上传分析失败') ? 'bg-red-400' : 'bg-green-400'
                  }`}></span>
                  <span className={`relative inline-flex rounded-full h-2.5 w-2.5 ${
                    isProcessing ? 'bg-orange-500' : status.startsWith('解析失败') || status.startsWith('上传分析失败') ? 'bg-red-500' : 'bg-green-500'
                  }`}></span>
                </span>
                <span className="text-sm font-semibold text-gray-600">{status}</span>
              </div>
            </div>
          </div>
        </section>

        {/* Right Column */}
        <section className="flex-1 flex flex-col gap-6 overflow-hidden">
          {/* Module 3: AI Analysis Report */}
          <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm flex flex-col flex-1 overflow-hidden">
            <h2 className="text-base font-bold text-gray-800 mb-4 shrink-0">AI 智能分析报告</h2>
            <div className="flex-1 overflow-y-auto pr-2 scrollbar-thin">
              {isProcessing ? (
                <div className="animate-pulse space-y-4 py-2">
                  <div className="h-5 bg-blue-100 rounded-md w-1/3 mb-4"></div>
                  <div className="h-4 bg-blue-50/50 rounded-md w-5/6"></div>
                  <div className="h-4 bg-blue-50/50 rounded-md w-full"></div>
                  <div className="h-4 bg-blue-50/50 rounded-md w-4/5"></div>
                  <div className="h-5 bg-blue-100 rounded-md w-1/4 mt-6 mb-4"></div>
                  <div className="h-4 bg-blue-50/50 rounded-md w-11/12"></div>
                  <div className="h-4 bg-blue-50/50 rounded-md w-5/6"></div>
                </div>
              ) : analysis && analysis.choices && analysis.choices.length > 0 ? (
                <div 
                  className="space-y-2 text-gray-700 leading-relaxed text-sm"
                  dangerouslySetInnerHTML={{ __html: renderMarkdownToHtml(analysis.choices[0].message.content) }}
                ></div>
              ) : analysis && (analysis as any).error ? (
                <p className="text-red-600 font-bold text-sm">错误: {(analysis as any).error}</p>
              ) : (
                <div className="space-y-4">
                  <p className="text-gray-500 font-semibold text-sm">AI 分析报告将显示在这里：</p>
                  <div className="space-y-3.5 text-sm text-gray-600 bg-blue-50/40 p-5 rounded-2xl border border-blue-100/50">
                    <p>💡 <strong>核心卖点：</strong> 分析视频中最吸引人的元素和情绪价值。</p>
                    <p>💡 <strong>视觉特征：</strong> 识别画面的主体（人物/动物）、动作、环境、光影及色彩风格。</p>
                    <p>💡 <strong>创作建议：</strong> 基于分析结果，提供具体、可操作的 AI 视频创作方向。</p>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Module 4: Prompt Editor */}
          <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm flex flex-col flex-1 overflow-hidden">
            <h2 className="text-base font-bold text-gray-800 mb-4 shrink-0">提示词编辑区 (Prompt)</h2>
            <div className="flex-1 flex flex-col overflow-hidden">
              {isProcessing ? (
                <div className="flex-1 animate-pulse border border-gray-100 rounded-xl p-5 bg-gray-50/50 flex flex-col space-y-4">
                  <div className="h-4 bg-purple-50 rounded-md w-full"></div>
                  <div className="h-4 bg-purple-50 rounded-md w-5/6"></div>
                  <div className="h-4 bg-purple-50 rounded-md w-4/5"></div>
                </div>
              ) : (
                <textarea 
                  className="flex-1 p-4 border border-gray-200 rounded-xl text-sm font-mono leading-relaxed bg-gray-50 text-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white resize-none shadow-inner transition-all" 
                  placeholder="AI 自动生成的 Prompt 将显示在此处，您可以根据需要进行修改和优化..."
                  value={promptText}
                  onChange={(e) => setPromptText(e.target.value)}
                ></textarea>
              )}
              <div className="flex justify-end shrink-0 mt-4">
                <button 
                  className={`px-6 py-2.5 rounded-xl text-sm font-bold flex items-center space-x-2 transition-all shadow-md active:scale-95 disabled:opacity-50 ${
                    copied ? 'bg-green-600 text-white shadow-green-100' : 'bg-blue-600 text-white hover:bg-blue-700 shadow-blue-100'
                  }`}
                  onClick={handleCopyPrompt} 
                  disabled={!promptText.trim() || isProcessing}
                >
                  {copied ? (
                    <>
                      <Check className="w-4 h-4" />
                      <span>已复制！</span>
                    </>
                  ) : (
                    <>
                      <Copy className="w-4 h-4" />
                      <span>一键复制 Prompt</span>
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
