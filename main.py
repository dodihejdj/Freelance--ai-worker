
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse, StreamingResponse
import io, csv, re, json

app=FastAPI(title="Freelance AI Worker")

INDEX = """<!doctype html><html lang="ar" dir="rtl"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Freelance AI Worker Cloud</title>
<style>
body{font-family:Arial;background:#f4f6f8;margin:0;color:#111}main{max-width:760px;margin:auto;padding:16px}
.card{background:#fff;border-radius:18px;padding:18px;margin:12px 0;box-shadow:0 2px 10px #0001}
textarea,input,button{width:100%;box-sizing:border-box;padding:12px;margin:6px 0;border-radius:10px;border:1px solid #ddd}
button{background:#111;color:#fff;border:0}.out{white-space:pre-wrap;background:#f0f2f4;padding:12px;border-radius:10px}
</style><main>
<div class="card"><h1>🤖 Freelance AI Worker Cloud</h1><p>Cloud Worker V1 — تحليل المشاريع + Proposal + تنظيف CSV.</p></div>
<div class="card"><h2>🧠 Job Matcher</h2><textarea id="job" rows="7" placeholder="الصق وصف المشروع"></textarea>
<input id="budget" type="number" value="15" placeholder="Budget $"><input id="hours" type="number" value="1" placeholder="Hours">
<button onclick="analyze()">حلّل</button><div id="a" class="out">بانتظار المشروع...</div></div>
<div class="card"><h2>✍️ Proposal</h2><button onclick="proposal()">جهّز العرض</button><div id="p" class="out"></div></div>
<div class="card"><h2>📄 CSV Worker</h2><input id="f" type="file" accept=".csv"><button onclick="clean()">نظّف CSV</button><div id="r" class="out"></div></div>
<script>
let last=null;
async function analyze(){let job=document.getElementById('job').value,b=+budget.value||0,h=+hours.value||1;
let x=await fetch('/api/analyze',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({job,budget:b,hours:h})}).then(r=>r.json());last=x; a.textContent=JSON.stringify(x,null,2)}
function proposal(){if(!last){alert('حلّل المشروع أولًا');return} p.textContent=`Hello,\\n\\nI can help with this project and deliver an accurate, organized result with a quality check before delivery.\\n\\nI will review the requirements, complete the requested work, check the final result, and provide the finished files.\\n\\nProposed price: $${last.budget}.\\nEstimated time: ${last.hours} hour(s), depending on the final scope.\\n\\nPlease send the source files and exact requirements so I can confirm the scope before starting.\\n\\nBest regards`}
async function clean(){let f=document.getElementById('f').files[0];if(!f)return alert('اختر CSV');let fd=new FormData();fd.append('file',f);
let res=await fetch('/api/clean-csv',{method:'POST',body:fd}); if(!res.ok){r.textContent=await res.text();return}
let blob=await res.blob(),u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download='agent_cleaned.csv';a.textContent='⬇️ تنزيل CSV النظيف';a.className='out';r.innerHTML='✅ اكتمل. ';r.appendChild(a)}
</script></main>"""

@app.get("/", response_class=HTMLResponse)
def home(): return INDEX

@app.post("/api/analyze")
def analyze(payload: dict):
    job=str(payload.get("job","")).lower()
    budget=float(payload.get("budget",0) or 0)
    hours=max(float(payload.get("hours",1) or 1),.1)
    score=50
    if re.search(r"excel|csv|spreadsheet|data entry|data cleaning|research|virtual assistant|lead generation",job): score+=25
    if re.search(r"python|automation|api|sql",job): score+=8
    if re.search(r"video|3d|photoshop|full stack|mobile app",job): score-=15
    if re.search(r"password|captcha|bypass|spam|fake review",job): score-=50
    hourly=budget/hours
    if hourly>=25: score+=12
    elif hourly>=15: score+=6
    elif hourly<8: score-=10
    score=max(0,min(100,score))
    return {"score":score,"verdict":"GOOD" if score>=70 else "REVIEW","budget":budget,"hours":hours,"hourly":round(hourly,2)}

@app.post("/api/clean-csv")
async def clean_csv(file: UploadFile=File(...)):
    raw=(await file.read()).decode("utf-8-sig",errors="replace")
    rows=list(csv.reader(io.StringIO(raw)))
    if not rows: return {"error":"empty file"}
    headers=[str(x).strip() for x in rows[0]]
    out=[headers]; seen=set(); dup=0; blank=0
    for row in rows[1:]:
        row=row[:len(headers)]+[""]*max(0,len(headers)-len(row))
        cleaned=[]
        for v in row:
            x=re.sub(r"\s+"," ",str(v).strip())
            if not x: blank+=1
            cleaned.append(x)
        key=tuple(x.lower() for x in cleaned)
        if key in seen: dup+=1; continue
        seen.add(key); out.append(cleaned)
    buf=io.StringIO(); w=csv.writer(buf); w.writerows(out)
    data=buf.getvalue().encode("utf-8-sig")
    return StreamingResponse(io.BytesIO(data),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=agent_cleaned.csv"})
