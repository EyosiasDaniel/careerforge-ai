import {test} from 'node:test';
import assert from 'node:assert/strict';
import {analyzeCareer,uploadResume,getRoadmap,getAdvice,getQuestions,evaluate,saveHistory,listHistory,readHistory,deleteHistory} from '../.test-build/api.js';
const input={resume_text:'Python',job_description:'Python Docker'};
const question={question:'What is Docker?',category:'technical',skill:'Docker',rubric:[]};
function mock(t, status=200, payload={ok:true}) {
  const calls=[];
  t.mock.method(globalThis,'fetch',async (url,options)=>{
    calls.push({url,options});
    return new Response(status===204?null:JSON.stringify(payload),{status,headers:{'Content-Type':'application/json'}});
  });
  return calls;
}
test('analysis sends JSON',async t=>{
  const calls=mock(t);await analyzeCareer('Python','Docker');
  assert.equal(calls[0].url,'/api/v1/matching/career-analysis');
  assert.deepEqual(JSON.parse(calls[0].options.body),{resume_text:'Python',job_description:'Docker'});
});
test('upload sends multipart without manual content type',async t=>{
  const calls=mock(t);await uploadResume(new File(['pdf'],'resume.pdf'));
  assert.equal(calls[0].options.body.get('file').name,'resume.pdf');
  assert.equal(calls[0].options.headers,undefined);
});
test('roadmap and advisor send schedule',async t=>{
  const calls=mock(t);await getRoadmap(input,4,5);await getAdvice(input,4,5);
  assert.equal(calls[0].url,'/api/v1/recommendations/roadmap');
  assert.equal(calls[1].url,'/api/v1/advisor/analyze');
  for(const call of calls)assert.deepEqual(JSON.parse(call.options.body),{...input,hours_per_day:4,days_per_week:5});
});
test('interview requests include settings and evaluation consent',async t=>{
  const calls=mock(t);await getQuestions(input,'advanced','mixed',3);await evaluate(question,'Containers','advanced');
  assert.equal(JSON.parse(calls[0].options.body).count,3);
  assert.deepEqual(JSON.parse(calls[1].options.body),{question:question.question,category:'technical',answer:'Containers',difficulty:'advanced',consent_to_external_processing:true});
});
test('history save and pagination',async t=>{
  const calls=mock(t);await saveHistory(input);await listHistory(20);await readHistory('abc');
  assert.equal(JSON.parse(calls[0].options.body).consent_to_storage,true);
  assert.equal(calls[1].url,'/api/v1/history/analyses?limit=20&offset=20');
  assert.equal(calls[2].url,'/api/v1/history/analyses/abc');
});
test('delete handles empty response',async t=>{
  const calls=mock(t,204);assert.equal(await deleteHistory('abc'),undefined);
  assert.equal(calls[0].options.method,'DELETE');
});
test('backend error is readable',async t=>{
  mock(t,422,{detail:'Invalid PDF'});await assert.rejects(analyzeCareer('a','b'),/Invalid PDF/);
});
test('network error is readable',async t=>{
  t.mock.method(globalThis,'fetch',async()=>{throw new Error('offline')});
  await assert.rejects(analyzeCareer('a','b'),/Cannot reach the backend/);
});
