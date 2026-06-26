# CatAI Studio Phase 3 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a professional 3-panel workbench UI in React that connects to the backend to display trending videos, trigger AI analysis, and provide a prompt editor.

**Architecture:** Component-based React application using TailwindCSS for styling. A central state in `App.tsx` manages the "Selected Video" and "Analysis Result", which is passed down to specialized components.

**Tech Stack:** React 18+, Vite, TailwindCSS, Lucide Icons, Axios.

---

## File Structure

- `client/src/api.ts`: Axios client and API call functions.
- `client/src/types.ts`: TypeScript interfaces for Video and Analysis.
- `client/src/components/Layout.tsx`: Main 3-panel layout wrapper.
- `client/src/components/Sidebar.tsx`: Trending video list.
- `client/src/components/AnalysisPanel.tsx`: Middle section (Video + AI Insights).
- `client/src/components/EditorPanel.tsx`: Right section (Prompt + Tools).
- `client/src/App.tsx`: Main entry and state management.

---

## Tasks

### Task 1: Project Initialization and Styling

**Files:**
- Create: `client/` (via vite)
- Create: `client/tailwind.config.js`
- Create: `client/src/index.css`

- [ ] **Step 1: Initialize Vite Project**
Run: `npm create vite@latest client -- --template react-ts`

- [ ] **Step 2: Install Dependencies**
Run: `cd client && npm install tailwindcss postcss autoprefixer lucide-react axios && npx tailwindcss init -p`

- [ ] **Step 3: Configure Tailwind**
Modify `client/tailwind.config.js`:
```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

- [ ] **Step 4: Setup base CSS**
Modify `client/src/index.css`:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  @apply bg-gray-50 text-gray-900;
}
```

- [ ] **Step 5: Commit**
```bash
git add client/
git commit -m "chore: initialize react project with tailwind"
```

### Task 2: API Layer and Types

**Files:**
- Create: `client/src/types.ts`
- Create: `client/src/api.ts`

- [ ] **Step 1: Define Types**
```typescript
export interface Video {
  id: number;
  platform: string;
  external_id: string;
  title: string;
  url: string;
  cover_url: string;
  hot_score: number;
}

export interface Analysis {
  choices: {
    message: {
      content: string;
    };
  }[];
}
```

- [ ] **Step 2: Create API Client**
```typescript
import axios from 'axios';
import { Video, Analysis } from './types';

const API_BASE = 'http://localhost:8000';

export const getTrends = async (): Promise<Video[]> => {
  const res = await axios.get(`${API_BASE}/trends/videos`);
  return res.data;
};

export const syncTrends = async () => {
  return await axios.post(`${API_BASE}/trends/sync`);
};

export const analyzeVideo = async (path: string): Promise<Analysis> => {
  const res = await axios.post(`${API_BASE}/analyze?video_path=${encodeURIComponent(path)}`);
  return res.data;
};
```

- [ ] **Step 3: Commit**
```bash
git add client/src/types.ts client/src/api.ts
git commit -m "feat: add api layer and types"
```

### Task 3: Sidebar and Components

**Files:**
- Create: `client/src/components/Sidebar.tsx`
- Create: `client/src/components/AnalysisPanel.tsx`
- Create: `client/src/components/EditorPanel.tsx`

- [ ] **Step 1: Implement Sidebar**
Show a list of videos. Emit `onSelect` when clicked.
```tsx
import { Video } from '../types';

export const Sidebar = ({ videos, onSelect }: { videos: Video[], onSelect: (v: Video) => void }) => {
  return (
    <aside className="w-80 border-r bg-white overflow-y-auto p-4">
      <h2 className="font-bold mb-4">🔥 热门素材</h2>
      <div className="space-y-4">
        {videos.map(v => (
          <div key={v.id} onClick={() => onSelect(v)} className="cursor-pointer border rounded-lg overflow-hidden hover:ring-2 hover:ring-orange-400">
             <div className="h-32 bg-gray-200"></div>
             <div className="p-2 text-sm truncate">{v.title}</div>
          </div>
        ))}
      </div>
    </aside>
  );
};
```

- [ ] **Step 2: Implement AnalysisPanel**
Display the video path and the AI result.
```tsx
import { Video, Analysis } from '../types';

export const AnalysisPanel = ({ video, analysis }: { video: Video | null, analysis: Analysis | null }) => {
  return (
    <section className="flex-1 bg-gray-50 p-6 overflow-y-auto">
      {video ? (
        <div className="flex flex-col gap-6">
           <div className="bg-black aspect-video rounded-xl flex items-center justify-center text-white">视频预览 (Path: {video.url})</div>
           {analysis && (
             <div className="bg-white p-4 rounded-xl shadow-sm">
                <h3 className="font-bold border-b pb-2 mb-2">MiniMax 分析结果</h3>
                <pre className="text-xs whitespace-pre-wrap">{analysis.choices[0].message.content}</pre>
             </div>
           )}
        </div>
      ) : <div className="text-gray-400">请从左侧选择一个视频开始分析</div>}
    </section>
  );
};
```

- [ ] **Step 3: Implement EditorPanel**
A text area to edit prompts.
```tsx
export const EditorPanel = ({ prompt, setPrompt }: { prompt: string, setPrompt: (s: string) => void }) => {
  return (
    <aside className="w-96 border-l bg-white p-4 flex flex-col gap-4">
      <h2 className="font-bold">AI 创作站</h2>
      <textarea 
        value={prompt} 
        onChange={(e) => setPrompt(e.target.value)}
        className="flex-1 border rounded-lg p-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-300"
      />
      <button className="bg-blue-500 text-white py-2 rounded-lg" onClick={() => navigator.clipboard.writeText(prompt)}>复制提示词</button>
    </aside>
  );
};
```

- [ ] **Step 4: Commit**
```bash
git add client/src/components/
git commit -m "feat: implement frontend components"
```

### Task 4: Main Application Assembly

**Files:**
- Modify: `client/src/App.tsx`

- [ ] **Step 1: Wire up everything in App.tsx**
Manage state: `videos`, `selectedVideo`, `analysis`, `prompt`.
Use `useEffect` to fetch trends.
Implement `handleAnalyze` function.

- [ ] **Step 2: Commit**
```bash
git add client/src/App.tsx
git commit -m "feat: assemble app and connect to backend"
```
