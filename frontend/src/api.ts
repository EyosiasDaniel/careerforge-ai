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
