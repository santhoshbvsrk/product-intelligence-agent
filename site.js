const el=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const data=window.BRIEFING||{topics:[]};
let saved=new Set(),done=new Set(),archive={},selected=-1,mode='all',timer;
try{saved=new Set(JSON.parse(localStorage.getItem('pi-saved')||'[]'));done=new Set(JSON.parse(localStorage.getItem('pi-done')||'[]'));archive=JSON.parse(localStorage.getItem('pi-archive')||'{}')}catch(e){}
const latestCount=data.topics.length;
for(const url of saved){if(archive[url]&&!data.topics.some(t=>t.url===url))data.topics.push(archive[url])}
function persist(){try{localStorage.setItem('pi-saved',JSON.stringify([...saved]));localStorage.setItem('pi-done',JSON.stringify([...done]));localStorage.setItem('pi-archive',JSON.stringify(archive))}catch(e){}}
function all(m){mode=m;render()}
function render(){
 let list=data.topics.map((t,i)=>({t,i})).filter(({t,i})=>mode==='all'?i<latestCount:saved.has(t.url));
 if(mode==='saved') for(const url of saved){if(!data.topics.some(t=>t.url===url))list.push({t:archive[url]||{title:url,url,source:'Earlier briefing'},i:-1})}
 el('topics').innerHTML=list.length?list.map(({t,i})=>'<button class="topic '+(selected===i&&i>=0?'active':'')+'" '+(i>=0?'onclick="openTopic('+i+')"':'disabled')+'><small>'+esc(t.source)+' · '+esc(t.published?new Date(t.published).toLocaleDateString():'')+(done.has(t.url)?' · Read':'')+'</small><strong>'+esc(t.title)+'</strong><span>'+esc(t.gist||'Saved source link')+'</span></button>'+(i<0?'<a href="'+esc(t.url)+'" target="_blank" rel="noopener noreferrer">Open source</a>':'')).join(''):'<p>No saved topics yet.</p>';
}
function openTopic(i){
 selected=i;render();clearInterval(timer);const t=data.topics[i],g=t.guide;
 el('detail').innerHTML='<small>LEARNING GUIDE · '+esc(g.concept)+'</small><h2>'+esc(t.title)+'</h2><div class="actions"><button onclick="toggleSave('+i+')">'+(saved.has(t.url)?'Unsave':'Save topic')+'</button><button onclick="toggleDone('+i+')">'+(done.has(t.url)?'Mark unread':'Mark as read')+'</button><button onclick="downloadGuide('+i+')">Download guide</button></div><h3>News gist</h3><p>'+esc(t.gist)+'</p><p><a href="'+esc(t.url)+'" target="_blank" rel="noopener noreferrer">Read original source ↗</a></p><h3>Concept explained</h3><p>'+esc(g.explanation)+'</p><h3>Simple example</h3><p>'+esc(g.example)+'</p><h3>Apply the concept</h3><div class="steps">'+g.steps.map((s,k)=>'<div class="step">'+(k+1)+'. '+esc(s)+'</div>').join('')+'</div><button onclick="animate()">Play process</button><h3>Practice</h3><p>'+esc(g.exercise)+'</p><p class="note">Examples are illustrative. Guides explain the general concept. Check the source for the article’s specific claims.</p>';
}
function toggleSave(i){const u=data.topics[i].url;if(saved.has(u)){saved.delete(u);delete archive[u]}else{saved.add(u);archive[u]=data.topics[i]}persist();openTopic(i)}
function toggleDone(i){const u=data.topics[i].url;done.has(u)?done.delete(u):done.add(u);persist();openTopic(i)}
function animate(){clearInterval(timer);let i=0;const steps=[...document.querySelectorAll('.step')];function tick(){steps.forEach((s,k)=>s.classList.toggle('on',k===i));i++}tick();timer=setInterval(()=>{if(i>=steps.length){clearInterval(timer);return}tick()},800)}
function downloadGuide(i){const t=data.topics[i],g=t.guide;const md='# '+t.title+'\n\n## News gist\n'+t.gist+'\n\n## Concept\n'+g.explanation+'\n\n## Example\n'+g.example+'\n\n## Apply\n'+g.steps.map((s,k)=>(k+1)+'. '+s).join('\n')+'\n\n## Practice\n'+g.exercise+'\n\nSource: '+t.url+'\n';const url=URL.createObjectURL(new Blob([md],{type:'text/markdown'}));const a=document.createElement('a');a.href=url;a.download='product-guide.md';a.click();URL.revokeObjectURL(url)}
el('all').onclick=()=>all('all');el('saved').onclick=()=>all('saved');
el('updated').textContent=data.updated?'Updated '+new Date(data.updated).toLocaleString()+(data.partial?' · Some feeds unavailable':''):'No briefing available yet';
render();
