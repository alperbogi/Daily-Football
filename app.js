const LEAGUES=[
 {id:"en.1",name:"Premier League",country:"İngiltere"},
 {id:"es.1",name:"LaLiga",country:"İspanya"},
 {id:"it.1",name:"Serie A",country:"İtalya"},
 {id:"de.1",name:"Bundesliga",country:"Almanya"},
 {id:"fr.1",name:"Ligue 1",country:"Fransa"}
];
const BASE="https://raw.githubusercontent.com/openfootball/football.json/master/2026-27/";
let matches=[],leagueData=[],filter="all";
const $=s=>document.querySelector(s);
const trDate=d=>new Date(d+"T12:00:00").toLocaleDateString("tr-TR",{day:"2-digit",month:"short"});
const today=new Date();today.setHours(0,0,0,0);
function safe(s){return String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function getScore(m){const f=m.score?.ft||m.score?.regular||m.score?. aet;return Array.isArray(f)?`${f[0]} – ${f[1]}`:"VS";}
function dateState(m){const d=new Date(m.date+"T12:00:00");return d<today && getScore(m)!=="VS"?"played":d.toDateString()===today.toDateString()?"today":"upcoming";}
async function load(){
 $("#today").textContent=today.toLocaleDateString("tr-TR",{weekday:"long",day:"numeric",month:"long",year:"numeric"}).toUpperCase();
 $("#status").textContent="…";
 const results=await Promise.allSettled(LEAGUES.map(async l=>{
  const res=await fetch(BASE+l.id+".json",{cache:"no-store"});if(!res.ok)throw Error("HTTP "+res.status);
  const data=await res.json();return {...l,data};
 }));
 leagueData=results.filter(x=>x.status==="fulfilled").map(x=>x.value);
 matches=leagueData.flatMap(l=>(l.data.matches||[]).map(m=>({...m,league:l.name,country:l.country}))).sort((a,b)=>a.date.localeCompare(b.date));
 $("#status").textContent=leagueData.length+"/5";
 $("#updated").textContent="Son kontrol: "+new Date().toLocaleTimeString("tr-TR",{hour:"2-digit",minute:"2-digit"});
 const todays=matches.filter(m=>new Date(m.date+"T12:00:00").toDateString()===today.toDateString());
 $("#matchCount").textContent=todays.length;
 $("#todayMatches").innerHTML=todays.length?todays.slice(0,8).map(matchHTML).join(""):'<div class="item"><div><strong>Bugün için maç kaydı bulunamadı</strong><div class="meta">Kaynak veri seti kontrol edildi.</div></div></div>';
 renderLeagues();renderMatches();
}
function matchHTML(m){return `<div class="item"><div><strong>${safe(m.team1)} <span style="color:#8da0b7">vs</span> ${safe(m.team2)}</strong><div class="meta">${trDate(m.date)} · ${safe(m.league)}</div></div><div class="score">${getScore(m)}</div></div>`}
function renderLeagues(){
 $("#leagueList").innerHTML=leagueData.map(l=>{
  const ms=l.data.matches||[],played=ms.filter(m=>getScore(m)!=="VS");
  const table={};
  for(const m of played){const a=m.team1,b=m.team2;const sc=m.score?.ft||m.score?.regular||[0,0];if(!Array.isArray(sc))continue;
   for(const t of [a,b])table[t]??={team:t,p:0,w:0,d:0,l:0,gf:0,ga:0,pts:0};
   table[a].p++;table[b].p++;table[a].gf+=sc[0];table[a].ga+=sc[1];table[b].gf+=sc[1];table[b].ga+=sc[0];
   if(sc[0]>sc[1]){table[a].w++;table[a].pts+=3;table[b].l++}else if(sc[0]<sc[1]){table[b].w++;table[b].pts+=3;table[a].l++}else{table[a].d++;table[b].d++;table[a].pts++;table[b].pts++}
  }
  const rank=Object.values(table).sort((a,b)=>b.pts-a.pts||(b.gf-b.ga)-(a.gf-a.ga)||b.gf-a.gf).slice(0,5);
  return `<div class="card" style="margin-bottom:10px"><div class="eyebrow">${safe(l.country)}</div><h2 style="margin:4px 0 10px;font-size:17px">${safe(l.name)}</h2>${rank.length?`<table class="table"><thead><tr><th>#</th><th>TAKIM</th><th>O</th><th>AV</th><th>PUAN</th></tr></thead><tbody>${rank.map((t,i)=>`<tr><td>${i+1}</td><td>${safe(t.team)}</td><td>${t.p}</td><td>${t.gf-t.ga>0?"+":""}${t.gf-t.ga}</td><td><b>${t.pts}</b></td></tr>`).join("")}</tbody></table>`:'<div class="small">Henüz oynanmış maç verisi yok.</div>'}<div class="source">${played.length} sonuç · ${ms.length} maç kaydı</div></div>`;
 }).join("")||'<div class="notice">Lig verileri şu anda alınamadı. Biraz sonra tekrar deneyin.</div>';
}
function renderMatches(){
 const arr=matches.filter(m=>filter==="all"||dateState(m)===filter).slice(0,60);
 $("#allMatches").innerHTML=arr.map(matchHTML).join("")||'<div class="item"><strong>Bu filtrede maç bulunamadı.</strong></div>';
}
document.querySelectorAll(".navbtn").forEach(b=>b.addEventListener("click",()=>{
 document.querySelectorAll(".navbtn").forEach(x=>x.classList.toggle("active",x===b));
 document.querySelectorAll(".page").forEach(x=>x.classList.toggle("active",x.id===b.dataset.page));
 window.scrollTo({top:0,behavior:"smooth"});
}));
$("#matchFilters").addEventListener("click",e=>{const p=e.target.closest("[data-filter]");if(!p)return;filter=p.dataset.filter;$("#matchFilters").querySelectorAll(".pill").forEach(x=>x.classList.toggle("active",x===p));renderMatches()});
$("#refresh").addEventListener("click",load);
if("serviceWorker" in navigator && location.protocol.startsWith("http"))navigator.serviceWorker.register("./sw.js").catch(()=>{});
load();
