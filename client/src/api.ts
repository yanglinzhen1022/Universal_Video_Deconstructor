import axios from 'axios';
import type { Video, Analysis } from './types';

export const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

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
