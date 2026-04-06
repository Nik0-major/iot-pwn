const BASE = '/api';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

// Stats
export const fetchOverview = () => request<StatsOverview>('/stats/overview');
export const fetchWeekly = () => request<WeeklyActivity[]>('/stats/weekly');
export const fetchHeatmap = () => request<HeatmapEntry[]>('/stats/heatmap');
export const fetchBadges = () => request<Badge[]>('/stats/badges');
export const fetchSkillTree = () => request<SkillNode[]>('/stats/skill-tree');

// Paths
export const fetchPaths = () => request<PathSummary[]>('/paths');
export const fetchPath = (id: number) => request<PathDetail>(`/paths/${id}`);
export const updateProgress = (pointId: number, data: { status: string; notes?: string }) =>
  request(`/paths/progress/${pointId}`, { method: 'PATCH', body: JSON.stringify(data) });

// Check-in
export const fetchDailyTasks = () => request<DailyTask[]>('/checkin/today');
export const createCheckin = (data: { activity: string; notes?: string; point_id?: number; task_id?: number }) =>
  request('/checkin', { method: 'POST', body: JSON.stringify(data) });
export const fetchStreak = () => request<StreakInfo>('/checkin/streak');
export const fetchCheckinHistory = (days?: number) => request<CheckinRecord[]>(`/checkin/history?days=${days || 90}`);
export const completeDailyTask = (id: number) =>
  request(`/checkin/daily/${id}/complete`, { method: 'PATCH' });

// Practice
export const fetchTasks = (params?: { category?: string; difficulty?: number; solved?: boolean }) => {
  const q = new URLSearchParams();
  if (params?.category) q.set('category', params.category);
  if (params?.difficulty) q.set('difficulty', String(params.difficulty));
  if (params?.solved !== undefined) q.set('solved', String(params.solved));
  return request<PracticeTask[]>(`/practice/tasks?${q}`);
};
export const fetchTask = (id: number) => request<PracticeTask>(`/practice/tasks/${id}`);
export const startAttempt = (taskId: number) =>
  request<Attempt>(`/practice/tasks/${taskId}/attempt`, { method: 'POST' });
export const completeAttempt = (id: number, data: { solved: boolean; techniques: string[]; notes: string }) =>
  request<Attempt>(`/practice/attempts/${id}`, { method: 'PATCH', body: JSON.stringify(data) });

// Tools
export const fetchTools = (category?: string) =>
  request<Tool[]>(`/tools${category ? `?category=${category}` : ''}`);

// Types
export interface StatsOverview {
  current_streak: number; longest_streak: number; total_checkins: number;
  total_points: number; completed_points: number;
  total_tasks: number; solved_tasks: number;
  badges_earned: number; total_badges: number;
}
export interface WeeklyActivity {
  date: string; study: number; practice: number; tool_exploration: number; review: number; total: number;
}
export interface HeatmapEntry { date: string; count: number; }
export interface Badge {
  id: number; name: string; description: string; icon: string; category: string;
  earned: boolean; earned_at: string | null;
}
export interface SkillNode {
  id: number; title: string; domain: string; stage: string; difficulty: number; status: string;
  x: number; y: number;
}
export interface PathSummary {
  id: number; name: string; domain: string; description: string; icon: string;
  total_points: number; completed_points: number; completion_percent: number;
}
export interface KnowledgePoint {
  id: number; title: string; principle: string; resources: { type: string; title: string; url?: string; chapter?: string }[];
  tools: string[]; difficulty: number; estimated_hours: number; status: string;
}
export interface StageDetail {
  id: number; name: string; level: string; order_index: number; description: string;
  knowledge_points: KnowledgePoint[];
}
export interface PathDetail extends PathSummary { stages: StageDetail[]; }
export interface DailyTask {
  id: number; date: string; point_id: number | null; task_id: number | null;
  task_type: string; title: string; description: string; completed: boolean;
}
export interface StreakInfo { current_streak: number; longest_streak: number; total_checkins: number; }
export interface CheckinRecord {
  id: number; date: string; activity: string; notes: string; created_at: string;
}
export interface PracticeTask {
  id: number; title: string; description: string; category: string; difficulty: number;
  hints: string[]; solved: boolean; attempt_count: number; point_id: number | null;
}
export interface Attempt {
  id: number; task_id: number; started_at: string; completed_at: string | null;
  solved: boolean; solve_time_sec: number | null; techniques: string[]; notes: string;
}
export interface Tool {
  id: number; name: string; category: string; description: string;
  install_cmd: string; usage_example: string; documentation_url: string; related_points: string[];
}
