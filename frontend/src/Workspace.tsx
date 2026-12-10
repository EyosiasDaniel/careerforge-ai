import {useState} from 'react';
import {getRoadmap,getAdvice,getQuestions,evaluate,saveHistory,listHistory,readHistory,deleteHistory} from './api';
import type {CareerInput,Roadmap,Advice,Question,Evaluation,SavedAnalysis,Difficulty,Category} from './api';

type Tab = 'roadmap'|'advisor'|'interview'|'history';
function Items({title,items}:{title:string;items:string[]}) {
  return <section><h3>{title}</h3>{items.length ? <ul>{items.map((item,i)=><li key={i}>{item}</li>)}</ul>:<p>None reported.</p>}</section>;
}
function Plan({plan}:{plan:Roadmap}) {
  return <div><h3>Learning plan</h3><p>{plan.total_estimated_hours} hours · {plan.estimated_study_days} study days · {plan.estimated_weeks} weeks (estimates)</p><p>Status: {plan.status.replaceAll('_',' ')}</p>
    {plan.steps.map(step=><article className="tool-card" key={step.order}><h3>{step.order}. {step.skill}</h3><p>{step.difficulty} · {step.estimated_hours} hours</p><Items title="Topics" items={step.topics}/><p><strong>Project:</strong> {step.project}</p>{step.resource.startsWith('https://') && <a href={step.resource} target="_blank" rel="noreferrer">Learning resource</a>}</article>)}
    <Items title="Skills without a curated roadmap" items={plan.unsupported_skills}/></div>;
}
export default function Workspace({input,locked}:{input:CareerInput;locked:boolean}) {
  const [tab,setTab]=useState<Tab>('roadmap');
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState('');
  const [notice,setNotice]=useState('');
  const [hours,setHours]=useState(4);
  const [days,setDays]=useState(5);
  const [plan,setPlan]=useState<Roadmap|null>(null);
  const [advice,setAdvice]=useState<Advice|null>(null);
  const [consent,setConsent]=useState(false);
  const [storage,setStorage]=useState(false);
  const [difficulty,setDifficulty]=useState<Difficulty>('intermediate');
  const [questionType,setQuestionType]=useState<Category|'mixed'>('mixed');
  const [count,setCount]=useState(3);
  const [questions,setQuestions]=useState<Question[]>([]);
  const [sessionDifficulty,setSessionDifficulty]=useState<Difficulty>('intermediate');
  const [selected,setSelected]=useState(0);
  const [answer,setAnswer]=useState('');
  const [feedback,setFeedback]=useState<Evaluation|null>(null);
  const [records,setRecords]=useState<SavedAnalysis[]>([]);
  const [offset,setOffset]=useState(0);
  const [record,setRecord]=useState<SavedAnalysis|null>(null);
  const valid=!!input.resume_text.trim() && !!input.job_description.trim() && input.resume_text.length<=20000 && input.job_description.length<=20000;
  const scheduleValid=Number.isFinite(hours)&&hours>=1&&hours<=8&&Number.isInteger(days)&&days>=1&&days<=7;
  async function run(task:()=>Promise<void>) {
    setBusy(true);setError('');setNotice('');
    try {await task();} catch(e) {setError(e instanceof Error?e.message:'Request failed.');} finally {setBusy(false);}
  }
  async function refresh(next=0) {const rows=await listHistory(next);setRecords(rows);setOffset(next);}
  return <section className="panel" id="career-tools"><h2>Career development workspace</h2>
    <nav className="tool-nav" aria-label="Career tools">{(['roadmap','advisor','interview','history'] as Tab[]).map(t=><button key={t} type="button" className={tab===t?'':'secondary'} aria-pressed={tab===t} disabled={busy||locked} onClick={()=>{setTab(t);setError('');setNotice('');}}>{({roadmap:'Learning roadmap',advisor:'AI advisor',interview:'Interview coach',history:'Saved history'})[t]}</button>)}</nav>
    <p className="muted">Roadmap, advisor and question generation use the resume and job description above. Results are snapshots of the inputs at generation time.</p>
    <fieldset disabled={busy||locked}>
    {(tab==='roadmap'||tab==='advisor')&&<><div className="schedule"><label>Hours per day<input type="number" min={1} max={8} step={0.5} value={hours} onChange={e=>setHours(e.target.valueAsNumber||0)}/></label><label>Days per week<input type="number" min={1} max={7} value={days} onChange={e=>setDays(e.target.valueAsNumber||0)}/></label></div>
      {tab==='advisor'&&<label className="consent"><input type="checkbox" checked={consent} onChange={e=>setConsent(e.target.checked)}/> I agree to send derived skill and roadmap data to OpenAI. This uses API credits.</label>}
      <button disabled={!valid||!scheduleValid||(tab==='advisor'&&!consent)} onClick={()=>void run(async()=>{setPlan(null);setAdvice(null);if(tab==='roadmap')setPlan(await getRoadmap(input,hours,days));else {const result=await getAdvice(input,hours,days);setPlan(result.roadmap);setAdvice(result.advice);}})}>{tab==='roadmap'?'Generate roadmap':'Generate AI advice'}</button>
      {tab==='advisor'&&advice&&<div className="tool-card"><h3>Personalized advice</h3><p>{advice.summary}</p><Items title="Strengths" items={advice.strengths}/><Items title="Priority improvements" items={advice.priority_improvements}/><Items title="Projects" items={advice.project_recommendations}/><Items title="Next steps" items={advice.next_steps}/><Items title="Cautions" items={advice.cautions}/></div>}{plan&&<Plan plan={plan}/>}</>}
    {tab==='interview'&&<><div className="schedule"><label>Difficulty<select value={difficulty} onChange={e=>setDifficulty(e.target.value as Difficulty)}>{['beginner','intermediate','advanced'].map(v=><option key={v}>{v}</option>)}</select></label><label>Question type<select value={questionType} onChange={e=>setQuestionType(e.target.value as Category|'mixed')}>{['mixed','technical','behavioral'].map(v=><option key={v}>{v}</option>)}</select></label><label>Question count<input type="number" min={1} max={5} value={count} onChange={e=>setCount(e.target.valueAsNumber||0)}/></label></div>
      <label className="consent"><input type="checkbox" checked={consent} onChange={e=>setConsent(e.target.checked)}/> I agree to send derived skills for question generation and my selected question and answer for evaluation to OpenAI. Both use API credits. Do not include personal or confidential information.</label>
      <button disabled={!valid||!consent||!Number.isInteger(count)||count<1||count>5} onClick={()=>void run(async()=>{setQuestions([]);setFeedback(null);setAnswer('');setSelected(0);const result=await getQuestions(input,difficulty,questionType,count);setQuestions(result.questions);setSessionDifficulty(difficulty);})}>Generate questions</button>
      {questions.length>0&&<div className="tool-card"><label>Select question<select value={selected} onChange={e=>{setSelected(Number(e.target.value));setAnswer('');setFeedback(null);}}>{questions.map((q,i)=><option key={i} value={i}>{i+1}. {q.skill} ({q.category})</option>)}</select></label><h3>{questions[selected].question}</h3><Items title="Practice rubric" items={questions[selected].rubric}/><label>Your answer<textarea rows={5} maxLength={6000} value={answer} onChange={e=>{setAnswer(e.target.value);setFeedback(null);}}/></label><button disabled={!consent||!answer.trim()} onClick={()=>void run(async()=>{setFeedback(null);setFeedback(await evaluate(questions[selected],answer,sessionDifficulty));})}>Evaluate answer</button>
      {feedback&&<div className="tool-card"><h3>Practice score: {feedback.score}/100</h3><p>Accuracy {feedback.feedback.accuracy}/5 · Relevance {feedback.feedback.relevance}/5 · Clarity {feedback.feedback.clarity}/5 · Completeness {feedback.feedback.completeness}/5</p><Items title="Strengths" items={feedback.feedback.strengths}/><Items title="Improvements" items={feedback.feedback.improvements}/><h3>Illustrative answer</h3><p>{feedback.feedback.sample_answer}</p><p className="muted">Subjective practice feedback, not a hiring assessment.</p></div>}</div>}</>}
    {tab==='history'&&<><label className="consent"><input type="checkbox" checked={storage} onChange={e=>setStorage(e.target.checked)}/> Save derived skills and scores locally. Raw resume and job text are not stored.</label><div className="actions"><button disabled={!valid||!storage} onClick={()=>void run(async()=>{const saved=await saveHistory(input);setRecord(saved);setNotice('Analysis saved.');await refresh();})}>Save current analysis</button><button className="secondary" onClick={()=>void run(()=>refresh())}>Refresh history</button></div>
      {records.map(r=><article className="tool-card" key={r.id}><p>{new Date(r.created_at).toLocaleString()} · Match {r.analysis.semantic_match.match_score}%</p><div className="actions"><button className="secondary" onClick={()=>void run(async()=>setRecord(await readHistory(r.id)))}>View</button><button className="secondary" onClick={()=>{if(window.confirm('Delete this saved analysis?'))void run(async()=>{await deleteHistory(r.id);if(record?.id===r.id)setRecord(null);await refresh(offset);});}}>Delete</button></div></article>)}
      <div className="actions"><button className="secondary" disabled={offset===0} onClick={()=>void run(()=>refresh(Math.max(0,offset-20)))}>Previous</button><button className="secondary" disabled={records.length<20} onClick={()=>void run(()=>refresh(offset+20))}>Next</button></div>
      {record&&<div className="tool-card"><h3>Saved analysis</h3><p>{record.id}</p><p>Semantic match: {record.analysis.semantic_match.match_score}% · Coverage: {record.analysis.skill_gap.skill_coverage??'N/A'}{record.analysis.skill_gap.skill_coverage!==null?'%':''}</p><Items title="Matching skills" items={record.analysis.skill_gap.matching_skills}/><Items title="Missing skills" items={record.analysis.skill_gap.missing_skills}/><Items title="Additional skills" items={record.analysis.skill_gap.additional_skills}/></div>}<p className="muted">Local single-user storage only. Do not expose publicly.</p></>}
    </fieldset>{busy&&<p role="status">Working…</p>}{error&&<p role="alert" className="error">{error}</p>}{notice&&<p role="status">{notice}</p>}
  </section>;
}
