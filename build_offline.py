"""生成单文件离线版页面：把全部题库和答题逻辑打包进一个 HTML，双击即用。

运行：python build_offline.py
输出：项目根目录/离线刷题版.html
题库变动后重新运行本脚本即可刷新数据。
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))
from app.services.question_bank import BANK  # noqa: E402
from app.services.bank_manager import _infer_category  # noqa: E402

questions = []
for topic, items in BANK.items():
    for index, item in enumerate(items, start=1):
        questions.append({
            "key": f"base-{topic}-{index}",
            "topic": topic,
            "category": _infer_category(topic, item["stem"]),
            "difficulty": item["difficulty"],
            "type": item["type"],
            "stem": item["stem"],
            "options": list(item["options"]),
            "answer": item["answer"],
            "explanation": item["explanation"],
            "source": "builtin",
        })
ext_path = ROOT / "backend" / "data" / "extended_bank.json"
if ext_path.exists():
    payload = json.loads(ext_path.read_text(encoding="utf-8"))
    questions.extend(payload.get("questions", []))

DATA = json.dumps(questions, ensure_ascii=False, separators=(",", ":"))

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI 刷题助手 · 离线版</title>
<style>
  :root{--bg:#f5f7fb;--card:#fff;--ink:#1f2430;--muted:#6b7280;--line:#e5e9f0;--brand:#4f46e5;--brand2:#7c3aed;--ok:#16a34a;--bad:#dc2626;--warn:#d97706}
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:-apple-system,"Segoe UI","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--ink);line-height:1.6;padding-bottom:40px}
  .topbar{background:linear-gradient(90deg,var(--brand),var(--brand2));color:#fff;padding:18px 5vw;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px}
  .topbar h1{font-size:19px;font-weight:600}
  .topbar .sub{font-size:12px;opacity:.9}
  .nav{display:flex;gap:8px}
  .nav button{background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.35);color:#fff;padding:7px 14px;border-radius:8px;cursor:pointer;font-size:13px}
  .nav button.active{background:#fff;color:var(--brand)}
  .wrap{max-width:900px;margin:26px auto;padding:0 18px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:26px;margin-bottom:18px;box-shadow:0 2px 10px rgba(20,30,60,.04)}
  h2{font-size:18px;margin-bottom:6px}
  h3{font-size:15px;margin:20px 0 10px}
  .muted{color:var(--muted);font-size:13px}
  .badge{display:inline-block;background:#eef2ff;color:var(--brand);font-size:12px;padding:3px 10px;border-radius:99px;margin-bottom:10px}
  .label{font-size:13px;font-weight:600;margin:14px 0 7px;display:block}
  .topics{display:flex;flex-wrap:wrap;gap:9px}
  .topic{border:1.5px solid var(--line);background:#fff;border-radius:10px;padding:9px 14px;cursor:pointer;font-size:13px;transition:.15s}
  .topic:hover{border-color:var(--brand)}
  .topic.on{border-color:var(--brand);background:#eef2ff;color:var(--brand);font-weight:600}
  .topic small{display:block;color:var(--muted);font-weight:400;font-size:11px}
  .row{display:flex;gap:16px;flex-wrap:wrap}
  .row>*{flex:1;min-width:150px}
  select,input,textarea{width:100%;border:1.5px solid var(--line);border-radius:9px;padding:9px 11px;font-size:14px;font-family:inherit;background:#fff;color:var(--ink)}
  textarea{resize:vertical}
  select:focus,input:focus,textarea:focus{outline:none;border-color:var(--brand)}
  button.primary{background:var(--brand);color:#fff;border:none;border-radius:10px;padding:11px 22px;font-size:14px;cursor:pointer;font-weight:600}
  button.primary:hover{background:#4338ca}
  button.ghost{background:#fff;border:1.5px solid var(--line);border-radius:10px;padding:9px 16px;font-size:13px;cursor:pointer;color:var(--ink)}
  button.ghost:hover{border-color:var(--brand);color:var(--brand)}
  button.danger{color:var(--bad);border-color:#fecaca}
  .wide{width:100%;margin-top:8px}
  .bar{height:8px;background:#eef2f7;border-radius:99px;overflow:hidden;margin-top:8px}
  .bar>div{height:100%;background:linear-gradient(90deg,var(--brand),var(--brand2));border-radius:99px;transition:width .3s}
  .q{padding:18px 0;border-bottom:1px solid var(--line)}
  .q:last-child{border-bottom:none}
  .qhead{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
  .chip{font-size:11px;padding:2px 8px;border-radius:99px;background:#f1f5f9;color:var(--muted)}
  .chip.cat{background:#f5f3ff;color:#6d28d9}
  .stem{font-size:15px;font-weight:500;margin-bottom:12px}
  .opts{display:flex;flex-direction:column;gap:8px}
  .opt{display:flex;gap:10px;align-items:center;border:1.5px solid var(--line);border-radius:10px;padding:10px 12px;cursor:pointer;font-size:14px;transition:.12s}
  .opt:hover{border-color:var(--brand)}
  .opt.on{border-color:var(--brand);background:#eef2ff}
  .opt input{width:auto}
  .letter{font-weight:600;color:var(--brand);min-width:18px}
  .score-ring{width:120px;height:120px;border-radius:50%;display:grid;place-items:center;font-size:28px;font-weight:700;flex-shrink:0}
  .res-head{display:flex;align-items:center;gap:20px;margin-bottom:8px}
  .res-ok{color:var(--ok)}.res-bad{color:var(--bad)}
  .exp{background:#f8fafc;border-left:3px solid var(--brand);padding:9px 12px;font-size:13px;color:#374151;border-radius:0 8px 8px 0;margin-top:8px}
  .ans-line{font-size:13px;margin-top:6px}
  .actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
  .notice{background:#ecfdf5;color:var(--ok);border:1px solid #a7f3d0;padding:10px 14px;border-radius:10px;font-size:13px;margin:12px 0}
  .alert{background:#fef2f2;color:var(--bad);border:1px solid #fecaca;padding:10px 14px;border-radius:10px;font-size:13px;margin:12px 0}
  .stats{display:flex;flex-wrap:wrap;gap:12px;margin:12px 0}
  .stat{flex:1;min-width:120px;background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:14px}
  .stat b{font-size:22px;display:block}
  .stat span{font-size:12px;color:var(--muted)}
  .opt-edit{display:flex;gap:8px;align-items:center;margin-bottom:7px}
  .opt-edit button{border:1.5px solid var(--line);background:#fff;border-radius:8px;padding:6px 11px;cursor:pointer;font-size:13px}
  .opt-edit button.on{background:var(--brand);color:#fff;border-color:var(--brand)}
  .hidden{display:none}
  @media(max-width:600px){.row{flex-direction:column;gap:0}.card{padding:18px}.score-ring{width:96px;height:96px;font-size:22px}}
</style>
</head>
<body>
<div class="topbar">
  <div><h1>AI 刷题助手 · 离线版</h1><div class="sub">全部数据在本文件内，无需联网、无需启动服务</div></div>
  <div class="nav">
    <button id="nav-setup" class="active" onclick="show('setup')">开始刷题</button>
    <button id="nav-bank" onclick="show('bank')">题库管理</button>
  </div>
</div>
<div class="wrap">
  <section id="view-setup" class="card">
    <div class="badge">配置</div><h2>选择刷题范围</h2>
    <p class="muted" id="total-line"></p>
    <span class="label">学科</span>
    <div class="topics" id="topics"></div>
    <div class="row">
      <div><span class="label">知识点</span><select id="category"></select></div>
      <div><span class="label">难度</span><select id="difficulty"><option value="mixed">不限</option><option value="easy">简单</option><option value="medium">中等</option><option value="hard">困难</option></select></div>
      <div><span class="label">题型</span><select id="qtype"><option value="mixed">不限</option><option value="single">单选</option><option value="judge">判断</option></select></div>
    </div>
    <div class="row">
      <div><span class="label">抽题模式</span><select id="mode"><option value="mixed">未掌握优先（推荐）</option><option value="unmastered">只练未掌握</option><option value="all">全部随机</option></select></div>
      <div><span class="label">题数</span><select id="count"><option>5</option><option>8</option><option>10</option><option>15</option><option>20</option></select></div>
    </div>
    <div id="progress-box" style="margin-top:16px"></div>
    <button class="primary wide" onclick="startQuiz()">开始答题</button>
  </section>

  <section id="view-quiz" class="card hidden">
    <div class="badge">答题</div><h2>作答中</h2>
    <p class="muted" id="quiz-hint"></p>
    <div id="qlist"></div>
    <button class="primary wide" onclick="submitQuiz()">提交并查看解析</button>
  </section>

  <section id="view-result" class="card hidden">
    <div class="badge">结果</div>
    <div class="res-head"><div class="score-ring" id="ring"></div><div><h2 id="res-title"></h2><p class="muted" id="res-sub"></p></div></div>
    <div id="res-list"></div>
    <div id="exhaust-box"></div>
    <div class="actions">
      <button class="ghost" onclick="show('setup')">返回配置</button>
      <button class="ghost" onclick="restartAll()">重新抽题</button>
      <button class="ghost danger" onclick="resetMastery()">重置掌握状态</button>
    </div>
  </section>

  <section id="view-bank" class="card hidden">
    <div class="badge">题库管理</div><h2>题库总览</h2>
    <p class="muted" id="bank-source"></p>
    <div class="stats" id="stats"></div>
    <div class="actions">
      <button class="ghost" onclick="resetMastery()">重置掌握状态</button>
      <button class="ghost" onclick="exportBank()">导出我的新增题</button>
    </div>
    <h3>新增题目</h3>
    <p class="muted">新增题保存在本浏览器（localStorage），重新打开页面仍在本机；重新运行 build_offline.py 会刷新内置题库但保留你的新增题。</p>
    <div class="row">
      <div><span class="label">学科</span><select id="nf-topic"></select></div>
      <div><span class="label">知识点</span><input id="nf-cat" placeholder="例如：条件概率"></div>
    </div>
    <div class="row">
      <div><span class="label">难度</span><select id="nf-diff"><option value="easy">简单</option><option value="medium">中等</option><option value="hard">困难</option></select></div>
      <div><span class="label">题型</span><select id="nf-type" onchange="nfTypeChange()"><option value="single">单选</option><option value="judge">判断</option></select></div>
    </div>
    <span class="label">题干</span><input id="nf-stem" placeholder="输入题目内容">
    <span class="label">选项（点左侧字母设定正确答案）</span><div id="nf-opts"></div>
    <span class="label">解析</span><input id="nf-exp" placeholder="讲清为什么">
    <button class="primary wide" onclick="addQuestion()">保存到题库</button>
    <p id="nf-msg"></p>
    <h3>批量导入 JSON</h3>
    <p class="muted">粘贴题目数组，字段同新增表单；key 省略时自动生成。</p>
    <textarea id="bulk" rows="5" placeholder='[{"topic":"概率论","difficulty":"easy","type":"single","stem":"...","options":["A","B","C","D"],"answer":"A","explanation":"..."}]'></textarea>
    <button class="ghost" style="margin-top:8px" onclick="bulkImport()">导入全部</button>
  </section>
</div>
<script>
const ALL = __DATA__;
const TOPIC_ALIAS = {"高数":"高等数学","微积分":"高等数学","概率":"概率论","线代":"线性代数","计网":"计算机网络","python":"Python"};
const TOPICS = [...new Set(ALL.map(q=>q.topic))];
let mastery = load('mastery', {});
let custom = load('custom', []);
let bank = [];
let quiz = null, answers = {};

function load(k,d){try{const v=localStorage.getItem('offquiz_'+k);return v?JSON.parse(v):d}catch(e){return d}}
function save(k,v){try{localStorage.setItem('offquiz_'+k,JSON.stringify(v))}catch(e){}}
function mergeBank(){bank = ALL.concat(custom)}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}

function show(name){
  ['setup','quiz','result','bank'].forEach(v=>document.getElementById('view-'+v).classList.toggle('hidden',v!==name));
  document.querySelectorAll('.nav button').forEach(b=>b.classList.remove('active'));
  const nav=document.getElementById('nav-'+(name==='quiz'||name==='result'?'setup':name));
  if(nav)nav.classList.add('active');
  if(name==='setup')renderSetup();
  if(name==='bank')renderBank();
}

function renderTopics(){
  const el=document.getElementById('topics');
  el.innerHTML='';
  TOPICS.forEach((t,i)=>{
    const n=bank.filter(q=>q.topic===t).length;
    const b=document.createElement('div');
    b.className='topic'+(i===0?' on':'');
    b.dataset.topic=t;
    b.innerHTML=esc(t)+'<small>'+n+' 道内置题</small>';
    b.onclick=()=>{document.querySelectorAll('.topic').forEach(x=>x.classList.remove('on'));b.classList.add('on');renderCategory()};
    el.appendChild(b);
  });
  const nt=document.getElementById('nf-topic');
  nt.innerHTML=TOPICS.map(t=>'<option>'+esc(t)+'</option>').join('');
  renderCategory();renderNfOpts();
}
function currentTopic(){const e=document.querySelector('.topic.on');return e?e.dataset.topic:TOPICS[0]}
function renderCategory(){
  const cats=[...new Set(bank.filter(q=>q.topic===currentTopic()).map(q=>q.category))];
  document.getElementById('category').innerHTML='<option value="__all">全部</option>'+cats.map(c=>'<option>'+esc(c)+'</option>').join('');
  renderProgress();
}
function renderProgress(){
  const keys=bank.filter(q=>q.topic===currentTopic()).map(q=>q.key);
  const done=keys.filter(k=>mastery[k]&&mastery[k].mastered).length;
  document.getElementById('progress-box').innerHTML='<div class="muted">本科目掌握进度：<b>'+done+' / '+keys.length+'</b></div><div class="bar"><div style="width:'+(keys.length?done/keys.length*100:0)+'%"></div></div>';
  document.getElementById('total-line').textContent='题库共 '+bank.length+' 道题（内置 '+ALL.length+' · 我的新增 '+custom.length+'），每次随机抽取，答对 2 次记为已掌握。';
}

function pickQuestions(){
  let topic=currentTopic(); topic=TOPIC_ALIAS[topic]||topic;
  const cat=document.getElementById('category').value;
  const diff=document.getElementById('difficulty').value;
  const type=document.getElementById('qtype').value;
  const mode=document.getElementById('mode').value;
  const count=Number(document.getElementById('count').value);
  let pool=bank.filter(q=>(TOPIC_ALIAS[q.topic]||q.topic)===topic);
  if(cat!=='__all')pool=pool.filter(q=>q.category===cat);
  if(diff!=='mixed')pool=pool.filter(q=>q.difficulty===diff);
  if(type!=='mixed')pool=pool.filter(q=>q.type===type);
  if(mode==='unmastered')pool=pool.filter(q=>!mastery[q.key]||!mastery[q.key].mastered);
  const avail=pool.length;
  const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
  let ordered=shuffle(pool);
  if(mode==='mixed')ordered.sort((a,b)=>((mastery[a.key]&&mastery[a.key].mastered)?1:0)-((mastery[b.key]&&mastery[b.key].mastered)?1:0));
  const selected=ordered.slice(0,count);
  return {selected,exhausted:selected.length<count,avail};
}

function canonical(ans,question){
  const v=String(ans||'').trim();
  if(!v)return '未作答';
  const opts=question.options;
  if(['正确','错误'].includes(v))return v;
  if(/^[A-D]$/i.test(v))return v.toUpperCase();
  const i=opts.findIndex(o=>o===v);
  if(i>=0)return question.type==='judge'?v:String.fromCharCode(65+i);
  const j=opts.findIndex(o=>o.replace(/^[A-D][.、]\s*/,'')===v);
  if(j>=0)return question.type==='judge'?opts[j]:String.fromCharCode(65+j);
  return v;
}

function startQuiz(){
  const r=pickQuestions();
  if(!r.selected.length){alert('当前筛选条件下没有可用题目，请放宽知识点/难度/题型，或重置掌握状态。');return}
  quiz=r;answers={};
  document.getElementById('quiz-hint').textContent='共 '+r.selected.length+' 题'+(r.exhausted?'（可用题不足，已抽出全部 '+r.avail+' 道）':'')+'。答题后系统自动更新掌握状态。';
  const list=document.getElementById('qlist');list.innerHTML='';
  r.selected.forEach((q,i)=>{
    const div=document.createElement('div');div.className='q';
    let opts=q.options.map((o,j)=>{
      const letter=q.type==='single'?String.fromCharCode(65+j):'';
      const raw=q.type==='single'?o.replace(/^[A-D][.、]\s*/,''):o;
      const val=q.type==='single'?String.fromCharCode(65+j):o;
      return '<label class="opt" data-val="'+esc(val)+'" data-q="'+i+'"><span class="letter">'+(letter||'')+'</span><input type="radio" name="q'+i+'" value="'+esc(val)+'"><span>'+esc(raw)+'</span></label>';
    }).join('');
    div.innerHTML='<div class="qhead"><span class="chip">第 '+(i+1)+' 题</span><span class="chip cat">'+esc(q.category)+'</span><span class="chip">'+({easy:'简单',medium:'中等',hard:'困难'}[q.difficulty]||q.difficulty)+'</span><span class="chip">'+(q.type==='single'?'单选':'判断')+'</span></div><div class="stem">'+esc(q.stem)+'</div><div class="opts">'+opts+'</div>';
    list.appendChild(div);
  });
  list.querySelectorAll('.opt').forEach(o=>o.onclick=()=>{
    const i=o.dataset.q;
    document.querySelectorAll('.opt[data-q="'+i+'"]').forEach(x=>x.classList.remove('on'));
    o.classList.add('on');answers[i]=o.dataset.val;
  });
  show('quiz');window.scrollTo(0,0);
}

function submitQuiz(){
  const qs=quiz.selected;let correct=0;const newMastered=[];
  const details=qs.map((q,i)=>{
    const user=canonical(answers[i],q),right=canonical(q.answer,q),ok=user===right;
    if(ok)correct++;
    const rec=mastery[q.key]||{streak:0,mastered:false};
    const was=rec.mastered;
    if(ok){rec.streak=(rec.streak||0)+1;if(rec.streak>=2)rec.mastered=true}
    else{rec.streak=0;rec.mastered=false}
    mastery[q.key]=rec;
    if(!was&&rec.mastered)newMastered.push(q.key);
    return {q,user,right,ok};
  });
  save('mastery',mastery);
  const score=Math.round(correct/qs.length*100);
  const ring=document.getElementById('ring');
  ring.style.background='conic-gradient(var(--brand) '+score+'%,#eef2f7 0)';
  const inner=document.createElement('div');
  inner.style.cssText='width:88%;height:88%;background:#fff;border-radius:50%;display:grid;place-items:center';
  inner.textContent=score+'分';ring.innerHTML='';ring.appendChild(inner);
  document.getElementById('res-title').textContent='答对 '+correct+' / '+qs.length;
  document.getElementById('res-sub').textContent='本轮新掌握 '+newMastered.length+' 道 · 结果已保存到本机';
  document.getElementById('res-list').innerHTML=details.map((d,i)=>{
    const q=d.q;
    return '<div class="q"><div class="qhead"><span class="chip">第 '+(i+1)+' 题</span><span class="chip cat">'+esc(q.category)+'</span><span class="chip '+((d.ok?'res-ok':'res-bad'))+'">'+(d.ok?'✓ 正确':'✗ 错误')+'</span></div><div class="stem">'+esc(q.stem)+'</div><div class="ans-line">你的答案：<b>'+esc(d.user)+'</b> · 正确答案：<b>'+esc(d.right)+'</b></div><div class="exp">'+esc(q.explanation)+'</div></div>';
  }).join('');
  const box=document.getElementById('exhaust-box');
  if(quiz.exhausted){
    box.innerHTML='<div class="notice">当前范围可用题只有 '+quiz.avail+' 道，已全部抽完。想继续练习可以：</div><div class="actions"><button class="ghost" onclick="restartAll()">重新抽题（忽略掌握）</button><button class="ghost" onclick="resetMastery()">重置掌握状态</button><button class="ghost" onclick="show(\'bank\')">新增题目</button></div>';
  }else box.innerHTML='';
  show('result');window.scrollTo(0,0);
}

function restartAll(){
  document.getElementById('mode').value='all';
  show('setup');startQuiz();
}
function resetMastery(){
  if(!confirm('确定清空所有掌握记录吗？所有题目将重新可以练习。'))return;
  mastery={};save('mastery',{});renderProgress();
  if(!document.getElementById('view-result').classList.contains('hidden'))show('setup');
}

function renderBank(){
  mergeBank();
  document.getElementById('bank-source').textContent='内置 '+ALL.length+' 道 + 我的新增 '+custom.length+' 道 = '+bank.length+' 道';
  const topics=TOPICS.map(t=>{
    const items=bank.filter(q=>q.topic===t);
    const done=items.filter(q=>mastery[q.key]&&mastery[q.key].mastered).length;
    return '<div class="stat"><b>'+items.length+'</b><span>'+esc(t)+' · 已掌握 '+done+'</span><div class="bar"><div style="width:'+(items.length?done/items.length*100:0)+'%"></div></div></div>';
  }).join('');
  document.getElementById('stats').innerHTML=topics;
}
function nfTypeChange(){
  const t=document.getElementById('nf-type').value;
  const box=document.getElementById('nf-opts');
  if(t==='judge'){
    box.innerHTML=['正确','错误'].map((o,i)=>'<div class="opt-edit"><button class="'+(i===0?'on':'')+'" data-ans="'+o+'" onclick="pickAns(this)">'+o+'</button><span>'+o+'</span></div>').join('');
    window._nfAns='正确';
  }else{
    box.innerHTML=['A','B','C','D'].map((o,i)=>'<div class="opt-edit"><button class="'+(i===0?'on':'')+'" data-ans="'+o+'" onclick="pickAns(this)">'+o+'</button><input placeholder="选项 '+o+'" id="nf-opt-'+i+'"></div>').join('');
    window._nfAns='A';
  }
}
function pickAns(btn){
  btn.parentNode.querySelectorAll('button').forEach(b=>b.classList.remove('on'));
  btn.classList.add('on');window._nfAns=btn.dataset.ans;
}
function addQuestion(){
  const topic=document.getElementById('nf-topic').value;
  const type=document.getElementById('nf-type').value;
  const stem=document.getElementById('nf-stem').value.trim();
  const exp=document.getElementById('nf-exp').value.trim();
  const msg=document.getElementById('nf-msg');
  if(!stem||!exp){msg.innerHTML='<div class="alert">题干和解析不能为空</div>';return}
  let options,answer;
  if(type==='judge'){options=['正确','错误'];answer=window._nfAns||'正确'}
  else{
    options=[0,1,2,3].map(i=>(document.getElementById('nf-opt-'+i)||{}).value||'').map(s=>s.trim()).filter(Boolean);
    if(options.length<2){msg.innerHTML='<div class="alert">至少填写 2 个选项</div>';return}
    answer=window._nfAns||'A';
    const idx='ABCD'.indexOf(answer);
    if(idx>=options.length){msg.innerHTML='<div class="alert">正确答案字母超过了已填选项数</div>';return}
    answer=String.fromCharCode(65+idx);
  }
  const q={key:'custom-'+Date.now()+'-'+Math.random().toString(36).slice(2,7),topic,category:document.getElementById('nf-cat').value.trim()||'基础巩固',difficulty:document.getElementById('nf-diff').value,type,stem,options,answer,explanation:exp,source:'custom'};
  custom.push(q);save('custom',custom);mergeBank();renderTopics();renderBank();
  msg.innerHTML='<div class="notice">已加入题库（'+bank.length+' 道）。可在配置页选择该题所在学科与知识点练习。</div>';
  ['nf-stem','nf-exp','nf-cat'].forEach(id=>document.getElementById(id).value='');
}
function bulkImport(){
  let items;try{items=JSON.parse(document.getElementById('bulk').value)}catch(e){alert('JSON 解析失败：'+e.message);return}
  if(!Array.isArray(items)||!items.length){alert('请粘贴一个非空题目数组');return}
  let ok=0;
  items.forEach(it=>{
    if(!it||!it.stem||!it.options||!it.answer){return}
    custom.push({key:'custom-'+Date.now()+'-'+Math.random().toString(36).slice(2,7),topic:it.topic||'概率论',category:it.category||'基础巩固',difficulty:it.difficulty||'easy',type:it.type||'single',stem:it.stem,options:it.options,answer:it.answer,explanation:it.explanation||'（无解析）',source:'custom'});ok++;
  });
  save('custom',custom);mergeBank();renderTopics();renderBank();
  document.getElementById('bulk').value='';alert('成功导入 '+ok+' 道题');
}
function exportBank(){
  const blob=new Blob([JSON.stringify(custom,null,2)],{type:'application/json'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='我的新增题.json';a.click();
}
mergeBank();renderTopics();renderBank();show('setup');
</script>
</body>
</html>
"""

out = ROOT / "离线刷题版.html"
out.write_text(TEMPLATE.replace("__DATA__", DATA), encoding="utf-8")
print(f"已生成 {out}")
print(f"内置题 {len(questions)} 道，文件大小 {out.stat().st_size} 字节")
