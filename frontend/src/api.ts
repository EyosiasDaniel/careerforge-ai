export interface ResumeAnalysis {
  filename: string; page_count: number; text: string; skills: string[];
}
export interface CareerAnalysis {
  semantic_match: { cosine_similarity: number; match_score: number };
  skill_gap: {
    resume_skills: string[]; job_skills: string[]; matching_skills: string[];
    missing_skills: string[]; additional_skills: string[];
    skill_coverage: number | null; total_job_skills: number; total_matching_skills: number;
  };
}
async function request<T>(path: string, body: BodyInit, headers?: HeadersInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch('/api/v1' + path, { method: 'POST', body, headers, signal: AbortSignal.timeout(120000) });
  } catch {
    throw new Error('Cannot reach the backend or the request timed out. Check the local server.');
  }
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(typeof data?.detail === 'string' ? data.detail : 'Request failed (' + response.status + '). Check your input.');
  }
  return response.json() as Promise<T>;
}
export function uploadResume(file: File) {
  const form = new FormData();
  form.append('file', file);
  return request<ResumeAnalysis>('/resumes/analyze', form);
}
export function analyzeCareer(resume_text: string, job_description: string) {
  return request<CareerAnalysis>('/matching/career-analysis', JSON.stringify({resume_text, job_description}), {'Content-Type': 'application/json'});
}

export interface Roadmap {
  status: string; total_estimated_hours: number; estimated_study_days: number; estimated_weeks: number;
  unsupported_skills: string[];
  steps: {order:number; skill:string; difficulty:string; estimated_hours:number; topics:string[]; project:string; resource:string}[];
}
export interface Advice {
  summary:string; strengths:string[]; priority_improvements:string[];
  project_recommendations:string[]; next_steps:string[]; cautions:string[];
}
export type Difficulty = 'beginner' | 'intermediate' | 'advanced';
export type Category = 'technical' | 'behavioral';
export interface Question {question:string; category:Category; skill:string; rubric:string[]}
export interface Evaluation {score:number; feedback:{accuracy:number; relevance:number; clarity:number; completeness:number; strengths:string[]; improvements:string[]; sample_answer:string}}
export interface SavedAnalysis {id:string; created_at:string; analysis:CareerAnalysis}
export interface CareerInput {resume_text:string; job_description:string}
function post<T>(path:string, data:object) {
  return request<T>(path, JSON.stringify(data), {'Content-Type':'application/json'});
}
export const getRoadmap = (data:CareerInput, hours_per_day:number, days_per_week:number) =>
  post<Roadmap>('/recommendations/roadmap', {...data,hours_per_day,days_per_week});
export const getAdvice = (data:CareerInput, hours_per_day:number, days_per_week:number) =>
  post<{analysis:CareerAnalysis; roadmap:Roadmap; advice:Advice}>('/advisor/analyze', {...data,hours_per_day,days_per_week});
export const getQuestions = (data:CareerInput, difficulty:Difficulty, question_type:Category|'mixed', count:number) =>
  post<{questions:Question[]}>('/interviews/questions', {...data,difficulty,question_type,count});
export const evaluate = (question:Question, answer:string, difficulty:Difficulty) =>
  post<Evaluation>('/interviews/evaluate', {question:question.question,category:question.category,answer,difficulty,consent_to_external_processing:true});
export const saveHistory = (data:CareerInput) => post<SavedAnalysis>('/history/analyses', {...data,consent_to_storage:true});
async function historyRequest<T>(path:string, method='GET'):Promise<T> {
  const response = await fetch('/api/v1/history/analyses'+path,{method,signal:AbortSignal.timeout(30000)});
  if (!response.ok) throw new Error('History request failed ('+response.status+').');
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
export const listHistory = (offset:number) => historyRequest<SavedAnalysis[]>('?limit=20&offset='+offset);
export const readHistory = (id:string) => historyRequest<SavedAnalysis>('/'+encodeURIComponent(id));
export const deleteHistory = (id:string) => historyRequest<void>('/'+encodeURIComponent(id),'DELETE');
