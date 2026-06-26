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
  choices?: { 
    message: {
      content: string;
    };
  }[];
  error?: string; 
}