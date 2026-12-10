import { useState } from 'react';
import Workspace from './Workspace';
import type { FormEvent, ChangeEvent } from 'react';
import { analyzeCareer, uploadResume } from './api';
import type { CareerAnalysis } from './api';

function Skills({ title, skills }: { title: string; skills: string[] }) {
  return <section className="skill-group"><h3>{title}</h3><div className="chips">{skills.length ? skills.map(skill => <span key={skill}>{skill}</span>) : <p>None detected</p>}</div></section>;
}
function Metric({ title, value }: { title: string; value: number | null }) {
  return <section className="metric"><h3>{title}</h3><strong>{value === null ? 'N/A' : value.toFixed(1) + '%'}</strong>{value !== null && <progress max={100} value={value} aria-label={title} />}</section>;
}
export default function App() {
  const [resume, setResume] = useState('');
  const [job, setJob] = useState('');
  const [fileInfo, setFileInfo] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<CareerAnalysis | null>(null);
  async function upload(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file) return;
    setError(''); setResult(null); setFileInfo('');
    if (!file.name.toLowerCase().endsWith('.pdf') || file.size > 5 * 1024 * 1024 || !file.size) {
      setError('Choose a nonempty PDF no larger than 5 MiB.'); return;
    }
    setBusy(true);
    try {
      const parsed = await uploadResume(file);
      setResume(parsed.text);
      setFileInfo(parsed.filename + ' · ' + parsed.page_count + ' pages');
    } catch (err) { setError(err instanceof Error ? err.message : 'Upload failed.'); }
    finally { setBusy(false); }
  }
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(''); setResult(null);
    if (!resume.trim() || !job.trim() || resume.length > 20000 || job.length > 20000) {
      setError('Both inputs must contain text and be at most 20,000 characters.'); return;
    }
    setBusy(true);
    try { setResult(await analyzeCareer(resume.trim(), job.trim())); }
    catch (err) { setError(err instanceof Error ? err.message : 'Analysis failed.'); }
    finally { setBusy(false); }
  }
  return <><header><div className="brand">CareerForge<span> AI</span></div><span className="tag">Local workspace</span></header>
    <main><div className="intro"><p className="eyebrow">CAREER INTELLIGENCE</p><h1>Build your next career move.</h1><p>Compare your resume with a job description and discover your skill gaps.</p></div>
    <form onSubmit={submit} className="panel"><fieldset disabled={busy}><legend>Career analysis</legend>
      <div className="inputs"><div><label htmlFor="pdf">Upload a PDF resume (optional)</label><input id="pdf" type="file" accept=".pdf,application/pdf" onChange={upload}/><p className="muted">{fileInfo || 'Text-based PDF · up to 5 MiB and 20 pages'}</p>
      <label htmlFor="resume">Resume text</label><textarea id="resume" value={resume} onChange={e => {setResume(e.target.value); setResult(null); setFileInfo('');}} rows={9} placeholder="Paste your resume or upload a PDF" required/><small>{resume.length}/20,000 characters</small></div>
      <div><label htmlFor="job">Job description</label><textarea id="job" value={job} onChange={e => {setJob(e.target.value); setResult(null);}} rows={13} placeholder="Paste the job requirements" required/><small>{job.length}/20,000 characters</small></div></div>
      <div className="actions"><button type="submit">{busy ? 'Working…' : 'Analyze career match'}</button><button type="button" className="secondary" onClick={() => {setResume('Python, Java, SQL, FastAPI, Git and Machine Learning'); setJob('Python, SQL, FastAPI, Git, Machine Learning, Docker, AWS and PyTorch'); setResult(null); setError(''); setFileInfo('');}}>Load example</button></div>
    </fieldset><p className="muted">Use synthetic data. This screen uses local inference and does not save analysis history or call OpenAI.</p>{busy && <p role="status">Processing your request. First model loading may take a while.</p>}{error && <p role="alert" className="error">{error}</p>}</form>
    {result && <section className="panel" aria-live="polite"><h2>Your analysis</h2><div className="metrics"><Metric title="Semantic similarity" value={result.semantic_match.match_score}/><Metric title="Skill coverage" value={result.skill_gap.skill_coverage}/></div><div className="skill-grid"><Skills title="Matching skills" skills={result.skill_gap.matching_skills}/><Skills title="Missing skills" skills={result.skill_gap.missing_skills}/><Skills title="Additional skills" skills={result.skill_gap.additional_skills}/></div><p className="muted">Scores are heuristic learning aids, not hiring probabilities. Skill mentions do not prove proficiency.</p></section>}
    <Workspace input={{resume_text:resume,job_description:job}} locked={busy}/>
    </main><footer>CareerForge AI · Career development prototype</footer></>;
}
