(()=>{
const $=s=>document.querySelector(s),E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const N=s=>String(s||'').toLowerCase().replace(/[\s·\-_.]/g,'');
const STOP=['날씨','지금','현재','상황','실시간','대기시간','대기','혼잡도','혼잡','사람','많아','많나','많은지','어때','어떄','어떤지','?'];
let D=null;
const ago=iso=>{const m=Math.round((Date.now()-new Date(iso))/6e4);return m<1?'방금':m<60?m+'분 전':Math.floor(m/60)+'시간 전'};
const hh=iso=>new Date(iso).toLocaleTimeString('ko-KR',{hour:'numeric'});
function clean(q){let s=N(q);for(const w of STOP)s=s.split(N(w)).join('');return s}
function search(q){
  const k=clean(q);if(!k)return{hits:[],ride:null};
  const hits=[];let ride=null;
  for(const p of D.places){
    if(p.aliases.some(a=>{a=N(a);return a.includes(k)||(k.includes(a)&&a.length>=2)}))hits.push(p);
  }
  if(!hits.length&&k.length>=2){
    for(const p of D.places)for(const r of p.rides||[]){
      if((r.ko&&N(r.ko).includes(k))||N(r.name).includes(k)){if(!hits.includes(p))hits.push(p);ride=ride||k}
    }
  }
  return{hits,ride};
}
function wcls(w){return w>=60?'r':w>=30?'y':'g'}
function links(q,tag){
  const e=encodeURIComponent(q),t=encodeURIComponent(String(tag||q).replace(/\s/g,''));
  return `<div class="card"><h2>방금 올라온 글 보기</h2><p class="note">각 서비스의 최신순 검색으로 바로 이동합니다.</p><div class="links">
  <a href="https://x.com/search?q=${e}&f=live" target="_blank" rel="noopener">X 최신</a>
  <a href="https://www.threads.com/search?q=${e}&filter=recent" target="_blank" rel="noopener">스레드 최신</a>
  <a href="https://www.instagram.com/explore/tags/${t}/" target="_blank" rel="noopener">인스타 #${E(decodeURIComponent(t))}</a>
  <a href="https://search.naver.com/search.naver?ssc=tab.blog.all&query=${e}&nso=so%3Add%2Cp%3A1d" target="_blank" rel="noopener">네이버 블로그 오늘</a>
  <a href="https://www.youtube.com/results?search_query=${e}+live&sp=EgJAAQ%253D%253D" target="_blank" rel="noopener">유튜브 라이브</a>
  <a href="https://www.google.com/maps/search/${e}" target="_blank" rel="noopener">지도 혼잡도</a></div></div>`;
}
function wxCard(p){
  const w=p.weather;if(!w)return'';
  const later=(w.later||[]).map(l=>`<div>${hh(l.t)}<br>${E(l.sky)}${l.mm?`<br>${l.mm}mm`:''}</div>`).join('');
  return `<div class="card"><h2>${E(p.name)} 지금 날씨</h2><div class="wx"><div class="t">${w.temp!=null?Math.round(w.temp)+'°':''}</div><div><div class="s">${E(w.sky)}</div><div class="note">바람 ${w.wind??'-'}m/s · 습도 ${w.hum!=null?Math.round(w.hum):'-'}%${w.mm?` · 1시간 ${w.mm}mm`:''}</div></div></div>${later?`<div class="later">${later}</div>`:''}</div>`;
}
function parkCard(p,rideKey){
  if(!p.rides)return p.type==='park'?`<div class="card"><h2>${E(p.name)} 대기시간</h2><p class="note">지금은 대기시간 정보를 불러오지 못했어요.</p></div>`:'';
  const open=p.rides.filter(r=>r.open),avg=open.length?Math.round(open.reduce((a,r)=>a+(r.wait||0),0)/open.length):0;
  const busy=!open.length?'운영 종료 또는 정보 없음':avg>=45?'매우 붐빔':avg>=25?'붐빔':avg>=10?'보통':'한산';
  const rows=p.rides.map(r=>{const hit=rideKey&&((r.ko&&N(r.ko).includes(rideKey))||N(r.name).includes(rideKey));
    return `<tr class="${hit?'hit':''}"><td>${E(r.ko||r.name)}${r.ko?` <span class="note">${E(r.name)}</span>`:''}</td><td>${r.open?`<span class="w ${wcls(r.wait)}">${r.wait}분</span>`:'<span class="closed">운영 안 함</span>'}</td></tr>`});
  const hitRows=rows.filter(r=>r.includes('class="hit"')),rest=rows.filter(r=>!r.includes('class="hit"'));
  return `<div class="card"><h2>${E(p.name)} 대기시간<span class="badge">${busy}</span></h2>
  <p class="note">운영 중 ${open.length}개 · 평균 대기 ${avg}분${p.rides[0]&&p.rides[0].at?` · ${ago(p.rides[0].at)} 기준`:''}</p>
  <table>${hitRows.join('')}${rest.slice(0,hitRows.length?8:12).join('')}</table>${rest.length>12?`<p class="note">상위 ${hitRows.length?8:12}개만 표시</p>`:''}</div>`;
}
function crowdCard(p){const c=p.crowd;if(!c)return'';
  return `<div class="card"><h2>${E(p.name)} 지금 인파<span class="badge">${E(c.lvl||'')}</span></h2><p>${E(c.msg||'')}</p><p class="note">추정 ${E(c.min)}~${E(c.max)}명 · ${E(c.at)} 기준 · 출처 서울 실시간 도시데이터</p></div>`}
function postsCard(p){if(!p.posts||!p.posts.length)return'';
  return `<div class="card"><h2>최근 올라온 후기</h2>${p.posts.map(x=>`<a class="post" href="${E(x.link)}" target="_blank" rel="noopener"><small>${E(x.src)} ${E(x.date.replace(/(\d{4})(\d\d)(\d\d)/,'$2.$3'))}</small>${E(x.title)}</a>`).join('')}</div>`}
function render(q){
  const out=$('#out');if(!q){out.innerHTML='';return}
  if(!D){out.innerHTML='<div class="card">불러오는 중…</div>';return}
  const {hits,ride}=search(q);let h='';
  if(!hits.length)h+=`<div class="card"><h2>“${E(q)}”</h2><p class="note">아직 바로툴이 직접 모으는 장소가 아니에요. 아래에서 지금 올라오는 글을 바로 확인하세요.</p></div>`;
  for(const p of hits.slice(0,3))h+=parkCard(p,ride)+crowdCard(p)+wxCard(p)+postsCard(p);
  h+=links(clean(q)?q.replace(/\s*(날씨|대기시간|지금|현재|상황)\s*/g,' ').trim()||q:q,hits[0]&&hits[0].tag);
  out.innerHTML=h;
}
function go(q){$('#q').value=q;history.replaceState(null,'','?q='+encodeURIComponent(q));render(q)}
$('#f').onsubmit=e=>{e.preventDefault();go($('#q').value.trim())};
$('#chips').innerHTML=['에버랜드','티익스프레스','롯데월드','유니버설 스튜디오 재팬','오사카 날씨','도쿄 날씨','제주 날씨','삿포로 날씨'].map(c=>`<a href="?q=${encodeURIComponent(c)}">${c}</a>`).join('');
$('#chips').onclick=e=>{const a=e.target.closest('a');if(a){e.preventDefault();go(a.textContent)}};
const q0=new URLSearchParams(location.search).get('q')||'';$('#q').value=q0;render(q0);
fetch('/now/data.json?t='+Math.floor(Date.now()/3e5)).then(r=>r.json()).then(d=>{D=d;$('#upd').textContent='데이터 갱신: '+ago(d.updated);render($('#q').value.trim())}).catch(()=>{$('#out').innerHTML='<div class="card">데이터를 불러오지 못했어요. 잠시 후 다시 시도해 주세요.</div>'});
})();
