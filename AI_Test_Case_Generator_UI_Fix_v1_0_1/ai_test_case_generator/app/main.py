from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from app.api.schemas import GenerateRequest, GenerateResponse, HealthResponse
from app.core.config import Settings
from app.services.generation_service import generate_test_cases

logging.basicConfig(level=logging.INFO)
settings = Settings.from_env()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Design traceable functional, negative, boundary and security test cases from user stories. "
        "Includes deterministic offline generation and optional Groq LLM generation."
    ),
    contact={"name": "Project maintainer"},
)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def home() -> str:
    # All dynamic values are inserted with safe literals; user input is rendered client-side
    # with textContent rather than innerHTML.
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Test Case Generator</title>
<style>
:root{font-family:Inter,Segoe UI,Arial,sans-serif;color:#182230;background:#f5f7fb}*{box-sizing:border-box}body{margin:0;padding:28px}.wrap{max-width:1050px;margin:0 auto}.hero{margin-bottom:22px}.eyebrow{color:#3157a4;font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:12px}.hero h1{margin:8px 0;font-size:30px}.hero p{color:#536174;max-width:780px;line-height:1.5}.panel{background:white;border:1px solid #dce3ee;border-radius:14px;padding:22px;margin:16px 0;box-shadow:0 5px 18px #1c2b4410}label{display:block;font-weight:650;margin:14px 0 7px}input,textarea,select{width:100%;padding:11px 12px;border:1px solid #bdc8d8;border-radius:8px;font:inherit;color:#182230;background:#fff}textarea{min-height:110px;resize:vertical}.hint{font-size:12px;color:#68778c;margin-top:5px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}.checks{display:flex;gap:20px;flex-wrap:wrap;margin-top:12px}.checks label{display:flex;align-items:center;gap:8px;font-weight:500;margin:0}.checks input{width:auto}.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}button,.linkbtn{border:0;border-radius:8px;padding:11px 16px;background:#2456c4;color:white;font-weight:650;cursor:pointer;text-decoration:none}.secondary{background:#edf2fb;color:#23406d}.status{color:#536174;font-size:14px;margin-top:12px}.case{border:1px solid #dce3ee;border-radius:10px;padding:14px;margin:12px 0}.case h3{margin:0 0 9px;font-size:16px}.meta{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:9px}.tag{background:#edf2fb;color:#2d4c7a;border-radius:20px;padding:4px 8px;font-size:11px}.case p{margin:7px 0;line-height:1.45}.case ol{padding-left:22px}.summary{display:flex;gap:10px;flex-wrap:wrap}.metric{background:#f4f7fc;border-radius:8px;padding:12px 15px;min-width:135px}.metric strong{display:block;font-size:22px}.warning{background:#fff8e8;border:1px solid #ead49a;border-radius:8px;padding:10px;margin:8px 0;color:#70510d}.hidden{display:none}.footer{font-size:12px;color:#718096;margin:22px 0}@media(max-width:720px){body{padding:14px}.grid{grid-template-columns:1fr}.hero h1{font-size:25px}}
</style></head><body><div class="wrap">
<header class="hero"><div class="eyebrow">Applied AI · QA Engineering</div><h1>AI Test Case Generator</h1><p>Turn user stories and acceptance criteria into structured, traceable test designs. Start with deterministic offline rules or optionally use Groq for richer scenario suggestions. Generated cases are drafts: review them with the product owner before execution.</p><a href="/docs" class="linkbtn secondary">Open API documentation</a></header>
<section class="panel"><h2>Requirement input</h2><form id="form" novalidate>
<label for="feature">Feature name</label><input id="feature" value="Account registration" maxlength="120">
<label for="story">User story</label><textarea id="story" required minlength="20">As a new customer, I want to create an account so that I can access the application.</textarea>
<label for="criteria">Acceptance criteria <span class="hint">(one criterion per line; optional if included in the story under an Acceptance Criteria heading)</span></label><textarea id="criteria">A valid email address and password are required to create an account.
The system must reject an email address that is already registered.
The password must contain at least 12 characters.
Only authenticated users can view account profile details.</textarea>
<label for="context">Additional context (optional)</label><textarea id="context" style="min-height:70px" maxlength="2000" placeholder="Business rules, user roles, supported browsers, known constraints..."></textarea>
<div class="grid"><div><label for="mode">Generation mode</label><select id="mode"><option value="rules">Rules (offline, deterministic)</option><option value="auto">Auto (Groq if configured; otherwise rules)</option><option value="groq">Groq LLM (requires your API key)</option></select></div><div><label for="maxCases">Maximum test cases</label><input id="maxCases" type="number" min="3" max="30" value="15"></div></div>
<div class="checks"><label><input id="security" type="checkbox" checked> Include relevant security cases</label><label><input id="usability" type="checkbox" checked> Include usability checks</label></div>
<div class="actions"><button type="button" id="generate">Generate test cases</button><button class="secondary" type="button" id="sample">Load sample</button></div><div id="status" class="status" aria-live="polite"></div></form></section>
<section id="results" class="panel hidden"><h2>Generated test design</h2><div id="summary" class="summary"></div><div class="actions"><button class="secondary" id="downloadJson" type="button">Download JSON</button><button class="secondary" id="downloadCsv" type="button">Download CSV</button></div><div id="warnings"></div><div id="cases"></div></section>
<p class="footer">Security: the Groq API key is read by the server from your local .env file. It is never requested by this page or returned by the API. Do not commit .env to GitHub. Test-case generation does not execute tests.</p>
</div><script>
const $=id=>document.getElementById(id);let lastResult=null;
function addText(parent,tag,text,cls){const el=document.createElement(tag);if(cls)el.className=cls;el.textContent=text;parent.appendChild(el);return el;}
function saveFile(name,content,type){const blob=new Blob([content],{type});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=name;a.click();URL.revokeObjectURL(url);}
const MODE_STORAGE_KEY='ai-test-case-generator-generation-mode';
const allowedModes=new Set(['rules','auto','groq']);
// Preserve the selected provider across page refreshes. This stores only the mode,
// never the Groq API key (the key remains server-side in .env).
try{const savedMode=sessionStorage.getItem(MODE_STORAGE_KEY);if(allowedModes.has(savedMode))$('mode').value=savedMode;}catch(_err){}
$('mode').addEventListener('change',()=>{try{sessionStorage.setItem(MODE_STORAGE_KEY,$('mode').value);}catch(_err){}});
$('sample').onclick=()=>{$('feature').value='Account registration';$('story').value='As a new customer, I want to create an account so that I can access the application.';$('criteria').value='A valid email address and password are required to create an account.\\nThe system must reject an email address that is already registered.\\nThe password must contain at least 12 characters.\\nOnly authenticated users can view account profile details.';$('context').value='Password policy beyond the stated 12-character minimum must be confirmed with the product owner.';};
async function generateTestCases(){
  const form=$('form');
  if(!form.checkValidity()){form.reportValidity();return;}
  const selectedMode=$('mode').value;
  try{sessionStorage.setItem(MODE_STORAGE_KEY,selectedMode);}catch(_err){}
  $('generate').disabled=true;
  $('status').textContent=selectedMode==='groq'?'Calling Groq and generating test designs...':selectedMode==='auto'?'Trying Groq when configured; otherwise using offline rules...':'Generating test designs with offline rules...';
  $('results').classList.add('hidden');
  const criteria=$('criteria').value.split(/\\r?\\n/).map(x=>x.trim()).filter(Boolean);
  const payload={feature_name:$('feature').value,user_story:$('story').value,acceptance_criteria:criteria,context:$('context').value||null,include_security_tests:$('security').checked,include_usability_tests:$('usability').checked,max_test_cases:Number($('maxCases').value),generation_mode:selectedMode};
  try{
    const response=await fetch('/api/v1/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    const responseText=await response.text();
    let data;
    try{data=JSON.parse(responseText);}catch(_err){throw new Error('Server returned a non-JSON response (HTTP '+response.status+'). Check the PowerShell server log.');}
    if(!response.ok)throw new Error(data.detail||('Request failed with HTTP '+response.status));
    if(!Array.isArray(data.test_cases)||data.test_cases.length===0)throw new Error('The provider returned no test cases. Try Rules mode or inspect the server log.');
    lastResult=data;render(data);
    $('status').textContent='Generated '+data.test_cases.length+' test cases using '+data.provider_used+(data.model_used?' ('+data.model_used+')':'')+'. Review assumptions and warnings before execution.';
  }catch(err){
    $('status').textContent='Generation failed: '+err.message;
    $('results').classList.add('hidden');
  }finally{$('generate').disabled=false;}
}
// Do not let the browser perform a native form navigation. A normal submit
// reloads the page and can reset the provider selector to Rules.
$('generate').addEventListener('click',generateTestCases);
$('form').addEventListener('submit',event=>{event.preventDefault();generateTestCases();});
function render(data){$('results').classList.remove('hidden');$('summary').replaceChildren();[['Provider',data.provider_used+(data.model_used?' · '+data.model_used:'')],['Test cases',data.test_cases.length],['AC coverage',data.coverage.coverage_percent+'%'],['Criteria covered',data.coverage.covered_acceptance_criteria+'/'+data.coverage.total_acceptance_criteria]].forEach(([k,v])=>{const m=document.createElement('div');m.className='metric';addText(m,'span',k);addText(m,'strong',String(v));$('summary').appendChild(m);});$('warnings').replaceChildren();[...(data.warnings||[]),...(data.assumptions||[]).map(x=>'Assumption: '+x)].forEach(w=>addText($('warnings'),'div',w,'warning'));$('cases').replaceChildren();data.test_cases.forEach(c=>{const card=document.createElement('article');card.className='case';addText(card,'h3',c.case_id+' · '+c.title);const meta=document.createElement('div');meta.className='meta';[c.test_type,c.priority].forEach(x=>addText(meta,'span',x,'tag'));card.appendChild(meta);addText(card,'p','Preconditions: '+c.preconditions.join('; '));addText(card,'p','Acceptance criterion: '+c.acceptance_criterion);addText(card,'strong','Steps');const ol=document.createElement('ol');c.steps.forEach(s=>addText(ol,'li',s));card.appendChild(ol);addText(card,'p','Expected result: '+c.expected_result);addText(card,'p','Rationale: '+c.rationale);$('cases').appendChild(card);});}
$('downloadJson').onclick=()=>lastResult&&saveFile('generated-test-cases.json',JSON.stringify(lastResult,null,2),'application/json');
$('downloadCsv').onclick=()=>{if(!lastResult)return;const cols=['case_id','title','test_type','priority','preconditions','steps','expected_result','acceptance_criterion','rationale'];const quote=x=>'"'+String(x??'').replace(/"/g,'""')+'"';const rows=[cols.map(quote).join(','),...lastResult.test_cases.map(c=>cols.map(k=>quote(Array.isArray(c[k])?c[k].join(' | '):c[k])).join(','))];saveFile('generated-test-cases.csv',rows.join('\\n'),'text/csv');};
</script></body></html>"""


@app.get("/health", response_model=HealthResponse, tags=["operations"])
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        version=settings.app_version,
        llm_configured=bool(settings.groq_api_key),
    )


@app.post("/api/v1/generate", response_model=GenerateResponse, tags=["test generation"])
async def generate(request: GenerateRequest) -> GenerateResponse:
    try:
        return await generate_test_cases(request, settings)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        # Keep technical internals and raw user content out of client responses.
        logging.exception("Unexpected test generation failure (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=502,
            detail="Test generation failed. Check server logs and verify the selected provider/model configuration.",
        ) from exc
