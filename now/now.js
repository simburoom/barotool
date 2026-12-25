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
let API=null;
const LV={'평소':'g','붐빔':'y','주의':'y','위험':'r'};
const TIP={'옷차림':'🧥','우산':'☂️','인파':'👥','대기':'⏱️','교통':'🚇','안전':'⚠️','일정':'🗓️','대안':'💡','현지 소식':'📰'};
function SKYK(c){c=String(c||'').replace(/_(day|night|polartwilight)$/,'');const m={clearsky:'맑음',fair:'대체로 맑음',partlycloudy:'구름 조금',cloudy:'흐림',fog:'안개',rain:'비',lightrain:'약한 비',heavyrain:'강한 비',rainshowers:'소나기',lightrainshowers:'약한 소나기',heavyrainshowers:'강한 소나기',snow:'눈',lightsnow:'약한 눈',heavysnow:'많은 눈',snowshowers:'눈 소나기',sleet:'진눈깨비',lightsleet:'약한 진눈깨비'};return m[c.replace('andthunder','')]||''}
function wxLine(w){if(!w)return'';const t=w.tomorrow;
  return `<p class="note">현지 ${E(w.local_time)} · ${Math.round(w.temp)}°${Math.round(w.feels)!==Math.round(w.temp)?` (체감 ${Math.round(w.feels)}°)`:''} ${E(SKYK(w.code))}${t?` · 내일 낮 ${Math.round(t.min)}~${Math.round(t.max)}° ${E(SKYK(t.code))}`:''}</p>`}
function hm(t){const d=new Date(t);return isNaN(d)?'':d.toLocaleTimeString('ko-KR',{hour:'2-digit',minute:'2-digit',hour12:false})}
const RCOL={정체:'#c53030',서행:'#b7791f',원활:'#2f855a'};
function roadBlock(r){if(!r||!r.avg)return'';const p=r.pct||{};
  return `<div style="display:flex;align-items:baseline;gap:10px;margin:2px 0 8px"><span style="font-size:30px;font-weight:800;color:${RCOL[r.state]||'#333'}">${E(r.state)}</span><span style="font-size:17px;font-weight:700">평균 ${r.avg}km/h</span></div><div style="display:flex;height:12px;border-radius:6px;overflow:hidden;background:#eef0f4">${['정체','서행','원활'].map(k=>p[k]?`<div style="width:${p[k]}%;background:${RCOL[k]}"></div>`:'').join('')}</div><p style="margin:6px 0 2px;font-size:14px">${['정체','서행','원활'].map(k=>`<b style="color:${RCOL[k]}">${k}</b> ${p[k]||0}%`).join(' · ')}</p><p class="note">가장 느린 구간 ${r.min}km/h · ${r.local?'검색한 동네 주변 ':''}약 ${r.km}km 구간 · ${hm(r.time)} 기준 · ${E(r.source)} 공개 속도 그대로예요.</p>`}
function cctvCard(c){if(!c||!c.cams||!c.cams.length)return'';
  return `<div class="card"><h2>도로 CCTV 지금</h2><div class="links">${c.cams.map(x=>`<button type="button" class="cam" data-u="${E(x.url)}" style="width:auto;margin:0 6px 6px 0;padding:8px 12px;font-size:14px">▶ ${E(x.name)}</button>`).join('')}</div><div class="camv"></div><p class="note">${E(c.source)} 제공 실시간 영상 · 이름을 누르면 재생돼요</p></div>`}
function camPlay(b){const box=b.closest('.card').querySelector('.camv'),u=b.dataset.u;
  box.innerHTML='<video controls autoplay muted playsinline style="width:100%;border-radius:10px;background:#000;margin-top:6px;aspect-ratio:16/9"></video>';const v=box.firstChild;
  if(v.canPlayType('application/vnd.apple.mpegurl')){v.src=u;return}
  const go=()=>{if(!window.Hls||!Hls.isSupported()){box.innerHTML=`<p class="note"><a href="${E(u)}" target="_blank" rel="noopener">새 창에서 영상 열기</a></p>`;return}const h=new Hls();h.loadSource(u);h.attachMedia(v)};
  if(window.Hls)go();else{const s=document.createElement('script');s.src='https://cdn.jsdelivr.net/npm/hls.js@1/dist/hls.min.js';s.onload=go;s.onerror=go;document.head.appendChild(s)}}
function ticketCard(a){const t=a.tickets;if(!t||!t.links||!t.links.length||!API)return'';
  return `<div class="card"><h2>티켓·투어 알아보기</h2><div class="links">${t.links.map(l=>`<a href="${E(API+l.path)}" target="_blank" rel="noopener${t.aff?' sponsored':''}">${E(l.name)}에서 보기</a>`).join('')}</div>${t.aff?'<p class="note">제휴 링크예요.</p>':''}</div>`}
function factCards(a){
  let h=cctvCard(a.cctv);
  const cr=a.crowd;
  if(cr&&cr.title)h+=`<div class="card"><h2>실시간 인파</h2><p style="font-size:17px;font-weight:700;margin:4px 0">${E(cr.title)}</p><p style="margin:4px 0">${E((cr.text||'').split(' 앞으로 예측')[0])}</p><p class="note">${E(cr.source||'서울시 실시간 도시데이터')}${cr.time?' · '+hm(cr.time)+' 기준':''} · 서울시가 발표한 수치 그대로예요.</p>${alBtn(a,cr.level&&cr.level!=='여유','혼잡 단계가 내려가면 알려줘')}</div>`;
  const pk=a.park;
  if(pk&&pk.open&&!pk.ride_hit){const lv=pk.avg<15?['g','줄이 짧은 편이에요']:pk.avg<35?['y','줄이 보통이에요']:['r','줄이 긴 편이에요'];h+=`<div class="card"><h2>공원 전체 지금</h2><p style="font-size:19px;font-weight:700;margin:4px 0"><span class="w ${lv[0]}">${lv[1]}</span></p><p style="margin:4px 0">평균 대기 ${pk.avg}분 · 운영 중 ${pk.open}곳${pk.over60?` · 60분 넘는 곳 ${pk.over60}곳`:''}</p><p class="note">놀이기구 대기시간으로 본 공원 전체 상황이에요 · 5분마다 갱신</p>${alBtn(a,pk.avg>10,'줄이 줄면 알려줘')}</div>`}
  if(pk&&pk.ride_hit)h+=`<div class="card"><h2>${E(pk.ride_hit.name)} 지금 대기</h2><div class="big">${pk.ride_hit.wait}분</div><p class="note">공원 평균 대기 ${pk.avg}분 · 5분마다 갱신</p></div>`;
  if(pk&&pk.rides&&pk.rides.length)h+=`<div class="card"><h2>지금 대기시간</h2><table>${pk.rides.slice(0,8).map(r=>`<tr><td>${E(r.name)}</td><td><span class="w ${wcls(r.wait)}">${r.wait}분</span></td></tr>`).join('')}</table><p class="note">평균 대기 ${pk.avg}분</p></div>`;
  const sb=a.subway;
  if(sb&&sb.arrivals&&sb.arrivals.length)h+=`<div class="card"><h2>${E(sb.station)}역 지금 도착 열차</h2><table>${sb.arrivals.map(x=>`<tr><td><b>${E(x.line)}</b> ${E(x.dest)} <span class="note">${E(x.toward)}</span></td><td><span class="w g">${E(x.msg)}</span></td></tr>`).join('')}</table><p class="note">서울시 지하철 실시간 도착정보 · 1~2분 차이 날 수 있어요</p></div>`;
  if(sb&&sb.times&&sb.times.rows&&sb.times.rows.length)h+=`<div class="card"><h2>${E(sb.station)}역 막차·첫차</h2><table>${sb.times.rows.map(x=>`<tr><td><b>${E(x.line)}</b> ${E(x.lastTo)}행</td><td>막차 <b>${E(x.last)}</b>${x.first?` <span class="note">첫차 ${E(x.first)}</span>`:''}</td></tr>`).join('')}</table><p class="note">서울시 공개 시간표(${E(sb.times.day)}) 기준 · 이 역에서 출발하는 시각이에요</p></div>`;
  const rd=a.roads;
  if(rd&&rd.roads&&rd.roads.length){const col={정체:'#c53030',서행:'#b7791f',원활:'#2f855a'};h+=`<div class="card"><h2>주변 도로 지금</h2>${rd.overall?`<p><b style="color:${col[rd.overall.state]||'#333'}">${E(rd.overall.state)}</b>${rd.overall.spd?` · 주변 평균 ${rd.overall.spd}km/h`:''}</p>`:''}<table>${rd.roads.map(x=>`<tr><td><b>${E(x.name)}</b></td><td><b style="color:${col[x.state]||'#333'}">${E(x.state)}</b> 평균 ${x.avg}km/h${x.slow?` <span class="note">${E(x.slow)} ${x.min}km/h</span>`:x.min<x.avg-5?` <span class="note">느린 구간 ${x.min}km/h</span>`:''}</td></tr>`).join('')}</table><p class="note">${E(rd.source)} · ${hm(rd.time)} 기준 · ${rd.note?E(rd.note):'반경 약 1km 안 구간 평균이에요. 15km/h 미만 정체, 25km/h 미만 서행.'}</p></div>`}
  const bs=a.bus;
  if(bs&&bs.stops)bs.stops.forEach(st=>{h+=`<div class="card"><h2>${E(st.name)} 정류장 지금 오는 버스</h2>${st.next?`<p class="note" style="margin-top:0">${E(st.next)} 방면 · 정류장 번호 ${E(st.id)}</p>`:''}<table>${st.arrivals.map(x=>`<tr><td><b>${E(x.route)}</b> <span class="note">${E(x.toward)}행</span></td><td><span class="w g">${E(x.msg)}</span>${x.msg2&&!/운행종료|출발대기/.test(x.msg2)?` <span class="note">다음 ${E(x.msg2)}</span>`:''}${x.last?`<br><span class="note">막차 ${E(x.last)}${x.first?' · 첫차 '+E(x.first):''}</span>`:''}</td></tr>`).join('')}${(st.ended||[]).map(x=>`<tr><td><b>${E(x.route)}</b> <span class="note">${E(x.toward)}행</span></td><td><span class="note">오늘 운행 종료${x.first?' · 첫차 '+E(x.first):''}</span></td></tr>`).join('')}</table><p class="note">서울시 버스 도착정보 · 1~2분 차이 날 수 있어요</p></div>`});
  return h;
}
function photoHtml(ph,alt){return ph?`<a href="${E(ph.page)}" target="_blank" rel="noopener"><img src="${E(ph.url)}" alt="${E(alt||'')}" loading="lazy" style="width:100%;max-height:200px;object-fit:cover;border-radius:10px;display:block"></a><p class="note" style="margin:4px 0 10px">자료 사진 · ${E(ph.credit)}</p>`:''}
function aiCard(st){
  if(!st)return'';
  const q=st.quick,a=st.full,base=a&&!a.error?a:q;
  if(!base||base.error){
    if(st.loading)return '<div class="card" id="ai"><h2>지금 상황 알아보는 중…</h2><p class="note">실시간 데이터를 모으고 있어요.</p></div>';
    return '<div class="card" id="ai"><p class="note">잠시 후 다시 검색해 주세요.</p></div>';
  }
  const name=E(base.place&&base.place.ko||base.query);
  const s=a&&!a.error&&a.summary||null,it=a&&!a.error&&a.items||st.part&&st.part.items||[];
  const vid=it.filter(x=>x.thumb&&x.rel!==false),hv=vid.find(x=>x.live)||vid[0];
  const vidId=hv&&(hv.url.split('v=')[1]||'');
  const photo=hv?`<div class="hero" data-v="${E(vidId)}" style="position:relative;cursor:pointer;margin-bottom:4px"><img src="https://i.ytimg.com/vi/${E(vidId)}/${hv.live?'hqdefault_live':'hqdefault'}.jpg" alt="${name}" style="width:100%;aspect-ratio:16/9;max-height:240px;object-fit:cover;border-radius:10px;display:block;background:#dfe3ea"><span style="position:absolute;left:10px;top:10px;background:${hv.live?'#c53030':'#1d2433'};color:#fff;font-size:12px;font-weight:700;padding:3px 8px;border-radius:6px">${hv.live?'● LIVE 지금 화면':ago(hv.time)+' 영상'}</span><span style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);background:rgba(0,0,0,.55);color:#fff;border-radius:50%;width:54px;height:54px;line-height:54px;text-align:center;font-size:22px">▶</span></div><p class="note" style="margin:4px 0 10px">${E(hv.title).slice(0,50)} · ${E(hv.site||'YouTube')}</p>`
    :(!st.loading||!API)?photoHtml((a&&a.photo)||(q&&q.photo),name):'';
  const fq=base.query||'',on=favs().includes(fq);
  let h=`<div class="card" id="ai"><h2 style="display:flex;align-items:center;gap:8px"><span style="flex:1">${name} 지금</span><button type="button" class="fav" data-q="${E(fq)}" aria-label="즐겨찾기" title="${on?'즐겨찾기 해제':'즐겨찾기에 추가'}" style="flex:0 0 auto;width:auto;padding:0 4px;margin:0;border:0;background:none;font-size:22px;line-height:1;cursor:pointer;color:${on?'#e0a100':'#9aa3b2'}">${on?'★':'☆'}</button>${s&&LV[s.level]?`<span class="badge w ${LV[s.level]}">${E(s.level)}</span>`:''}</h2>`;
  // 스레드 글 요약('지금 현황')을 가장 먼저, 그다음 현장 영상을 보여 준다.
  const pn=s&&s.posts_now,pr=pn?pn.refs.map(i=>it[i]).filter(Boolean):[];
  if(pr.length){const t=pr.map(x=>+new Date(x.time)),a1=ago(Math.max(...t)),a2=ago(Math.min(...t));
    h+=`<div style="background:#e8f3ec;border-radius:12px;padding:12px 14px;margin:0 0 12px"><b style="color:#0f5132;font-size:14px">지금 현황</b><p style="font-size:18px;font-weight:700;margin:4px 0 6px;line-height:1.5">${E(pn.text)}</p><p class="note" style="margin:0">스레드 글 ${pr.length}개를 요약했어요 · ${a1===a2?a1:a2+'~'+a1} · <a href="#posts">글 보기</a></p></div>`}
  h+=photo;
  const nt=base.notice;
  if(nt){
    h+=`<p style="font-size:17px;font-weight:700;margin:6px 0 10px;line-height:1.45">${E(nt.text)}</p><div class="links">${(nt.links||[]).map(l=>`<a href="${E(l.url)}"${/^https/.test(l.url)?' target="_blank" rel="noopener"':''}>${E(l.name)}</a>`).join('')}</div>`;
    if(st.loading)h+=`<p class="note" style="margin-top:8px">관련 보도 원문을 찾는 중…</p>`;
  }else if(s){
    const ref=r=>{const x=it[r];return x?`<a href="${E(x.url)}" target="_blank" rel="noopener" class="note">[${E(x.src)}]</a>`:''};
    h+=`<p style="font-size:19px;font-weight:700;margin:6px 0 10px;line-height:1.45">${E(s.headline)}</p>`+roadBlock(base.road||q&&q.road);
    h+=(s.tips||[]).map(t=>`<div style="display:flex;gap:10px;padding:8px 0;border-top:1px solid #eef0f4"><div style="flex:0 0 auto;font-size:20px">${TIP[t.label]||'•'}</div><div><b>${E(t.label)}</b><br>${E(t.text)}</div></div>`).join('');
    if((s.points||[]).length)h+=`<ul style="padding-left:18px;margin:10px 0 4px;color:#3a4252;font-size:14px">${s.points.map(p=>`<li>${E(p.text)} ${(p.refs||[]).slice(0,2).map(ref).join(' ')}</li>`).join('')}</ul>`;
  }else{
    h+=`<p style="font-size:19px;font-weight:700;margin:6px 0 10px;line-height:1.45">${E(base.advice||'')}</p>`+roadBlock(base.road);
    if(st.loading)h+=`<p class="note" style="margin-top:8px">${st.part?'아래 소식을 바탕으로 정리하는 중…':'방금 올라온 소식과 영상을 더 찾는 중…'}</p>`;
  }
  h+=wxLine(base.weather)+`<p class="note">${nt?'이 검색은 AI가 요약하지 않고 공개 데이터와 보도 원문만 보여 드려요.':`실시간 공개 데이터를 AI가 정리했어요. ${a&&a.cached?'(최근 15분 내 결과) ':''}중요한 결정 전에는 원문도 확인하세요.`}</p></div>`;
  // 스레드 글: 미리보기 그림이 있는 글은 옆으로 넘겨 보고, 글만 있는 것은 아래에. 누르면 원문으로 간다(그림은 저장하지 않고 주소만 가리킴).
  const ths=it.filter(x=>x.rel!==false&&x.src==='스레드'&&/^https:\/\/www\.threads\.(com|net)\//.test(x.url)),pics=ths.filter(x=>x.pic).slice(0,8),th=ths.filter(x=>!x.pic).slice(0,5);
  if(ths.length)h+=`<div class="card" id="posts"><h2>현장에서 방금 올라온 글</h2>${pics.length?`<div style="display:flex;gap:10px;overflow-x:auto;padding-bottom:6px">${pics.map(x=>`<a href="${E(x.url)}" target="_blank" rel="noopener" style="flex:0 0 160px;text-decoration:none;color:#1d2433;font-size:14px;line-height:1.45"><span style="position:relative;display:block;background:#dfe3ea;border-radius:10px;overflow:hidden;aspect-ratio:4/5"><img src="${E(x.pic)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()" style="width:100%;height:100%;object-fit:cover;display:block">${x.media==='VIDEO'?'<span style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:44px;height:44px;line-height:44px;text-align:center;border-radius:50%;background:rgba(0,0,0,.55);color:#fff;font-size:18px">▶</span>':''}</span><small class="note" style="display:block;margin:6px 0 2px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${ago(x.time)} · ${E(x.site)}</small><span style="display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden">${E(x.text)}</span></a>`).join('')}</div>`:''}${th.map(x=>`<a class="post" href="${E(x.url)}" target="_blank" rel="noopener"><small>${E(x.site)} · ${ago(x.time)}${x.media==='VIDEO'?' · 영상':x.media?' · 사진':''}</small>${E(x.text)}</a>`).join('')}<p class="note">스레드에 공개로 올라온 글이에요. 누르면 원문으로 가요.</p></div>`;
  h+=factCards(q||a||{})+ticketCard(base);
  const vids=vid.filter(x=>x!==hv).slice(0,6).map(x=>`<a href="${E(x.url)}" target="_blank" rel="noopener" style="flex:0 0 200px;text-decoration:none;color:#1d2433;font-size:13px"><img src="${E(x.thumb)}" alt="" loading="lazy" style="width:200px;border-radius:10px;display:block">${x.live?'<b style="color:#c53030">● LIVE</b>':`<span class="note">${ago(x.time)}</span>`} ${E(x.title).slice(0,42)}</a>`).join('');
  if(vids)h+=`<div class="card"><h2>지금 영상으로 보기</h2><div style="display:flex;gap:10px;overflow-x:auto">${vids}</div></div>`;
  const src=it.filter(x=>x.rel!==false&&!x.thumb&&!ths.includes(x)).slice(0,10).map(x=>`<a class="post" href="${E(x.url)}" target="_blank" rel="noopener"><small>${E(x.src)}${x.src==='스레드'&&x.site?' '+E(x.site):''} · ${x.age?E(x.age):x.date_only?'오늘':ago(x.time)}</small>${E(x.title||x.text)}</a>`).join('');
  if(src)h+=`<div class="card"><h2>방금 올라온 소식</h2>${src}</div>`;
  return h;
}
// 즐겨찾기: 이 기기에만 저장한다(로그인·서버 저장 없음).
function favs(){try{return JSON.parse(localStorage.getItem('nowFav')||'[]')}catch(e){return[]}}
function favDraw(){let el=$('#favs');if(!el){el=document.createElement('div');el.className='chips';el.id='favs';$('#chips').before(el)}
  const f=favs();el.style.display=f.length?'':'none';el.innerHTML=f.map(c=>`<a href="/now/?q=${encodeURIComponent(c)}" style="background:#fff4d6;color:#7a5400">★ ${E(c)}</a>`).join('')}
function favToggle(q){if(!q)return;let f=favs();f=f.includes(q)?f.filter(x=>x!==q):[q].concat(f).slice(0,8);try{localStorage.setItem('nowFav',JSON.stringify(f))}catch(e){}favDraw()}
let AIRES={};
function ai(q){
  if(!API||!q||AIRES[q])return;const st=AIRES[q]={loading:true};
  const u=API+'/api/now?q='+encodeURIComponent(q),done=()=>{if($('#q').value.trim()===q)render(q)};
  fetch(u+'&stage=quick').then(r=>r.json()).then(d=>{st.quick=d}).catch(()=>{}).finally(done);
  // 전체 결과는 줄 단위로 받는다: 먼저 모은 소식·영상, 이어서 AI 정리.
  fetch(u+'&stream=1').then(async r=>{
    if(!r.body||!/ndjson/.test(r.headers.get('content-type')||'')){st.full=await r.json();return}
    const rd=r.body.getReader(),dec=new TextDecoder();let buf='';
    const take=l=>{if(!l.trim())return;const o=JSON.parse(l);if(o.partial){st.part=o;done()}else st.full=o};
    for(;;){const {value,done:end}=await rd.read();if(value)buf+=dec.decode(value,{stream:true});const ls=buf.split('\n');buf=ls.pop();ls.forEach(take);if(end){take(buf);break}}
    if(!st.full)st.full={error:1};
  }).catch(()=>{if(!st.full)st.full={error:1}}).finally(()=>{st.loading=false;done()});
}
function render(q){
  const out=$('#out');if(!q){out.innerHTML='';return}
  if(!D&&!API){out.innerHTML='<div class="card">불러오는 중…</div>';return}
  const {hits,ride}=D?search(q):{hits:[],ride:null};let h=API?aiCard(AIRES[q]):'';
  if(!hits.length&&!API)h+=`<div class="card"><h2>“${E(q)}”</h2><p class="note">아직 바로툴이 직접 모으는 장소가 아니에요. 아래에서 지금 올라오는 글을 바로 확인하세요.</p></div>`;
  if(!API)for(const p of hits.slice(0,3))h+=parkCard(p,ride)+crowdCard(p)+wxCard(p)+postsCard(p);
  h+=links(clean(q)?q.replace(/\s*(날씨|대기시간|지금|현재|상황)\s*/g,' ').trim()||q:q,hits[0]&&hits[0].tag);
  out.innerHTML=h;
}
function alBtn(a,ok,label){const al=a.alert;if(!al||!ok||!API)return'';return`<button type="button" class="al" data-kind="${E(al.kind)}" data-key="${E(al.key)}" data-name="${E((a.place&&a.place.ko)||al.key)}" style="width:auto;margin:8px 0 0;padding:8px 14px;font-size:14px;background:#fff;color:#0f5132;border:1px solid #0f5132;border-radius:999px;cursor:pointer">🔔 ${label}</button>`}
function u8(s){const b=atob(s.replace(/-/g,'+').replace(/_/g,'/'));return Uint8Array.from(b,c=>c.charCodeAt(0))}
function alGuide(b){
  const ua=navigator.userAgent,ios=/iPhone|iPad|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1),home=navigator.standalone||matchMedia('(display-mode: standalone)').matches,inapp=/KAKAOTALK|NAVER\(|Instagram|FBAN|FBAV|Line\//i.test(ua);
  if(!ios||home){b.textContent=ios?'iOS 16.4 이상으로 업데이트하면 알림을 받을 수 있어요':'이 브라우저에서는 알림을 받을 수 없어요';return}
  if(b.nextElementSibling&&b.nextElementSibling.classList.contains('alg'))return;
  const sh='<svg width="16" height="18" viewBox="0 0 16 18" style="vertical-align:-3px" fill="none" stroke="#0a84ff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M8 11V1.5M4.8 4.2 8 1.2l3.2 3M3.5 7.5h-1a1 1 0 0 0-1 1v7a1 1 0 0 0 1 1h11a1 1 0 0 0 1-1v-7a1 1 0 0 0-1-1h-1"/></svg>';
  b.insertAdjacentHTML('afterend',`<div class="alg" style="margin-top:10px;padding:12px 14px;background:#f1f6ff;border-radius:12px;font-size:14px;line-height:1.7"><b>아이폰은 홈 화면에 추가하면 알림을 받을 수 있어요</b><br>${inapp?'0. 오른쪽 아래 메뉴에서 <b>Safari로 열기</b>를 먼저 눌러 주세요<br>':''}1. 화면 아래 가운데 공유 버튼 ${sh} 누르기<br>2. 목록을 내려 <b>홈 화면에 추가</b> 누르기<br>3. 홈 화면에 생긴 아이콘으로 열고 🔔 다시 누르기</div>`);
}
async function alertOn(b){
  try{
    if(!('serviceWorker' in navigator)||!('PushManager' in window)||!('Notification' in window)){alGuide(b);return}
    if(await Notification.requestPermission()!=='granted'){b.textContent='브라우저 알림 권한을 켜면 받을 수 있어요';return}
    b.textContent='알림 거는 중…';
    const reg=await navigator.serviceWorker.ready,k=await(await fetch(API+'/api/push/key')).json();
    const sub=await reg.pushManager.getSubscription()||await reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:u8(k.key)});
    const r=await fetch(API+'/api/alerts',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({endpoint:sub.endpoint,kind:b.dataset.kind,key:b.dataset.key,name:b.dataset.name,url:location.origin+location.pathname+'?q='+encodeURIComponent($('#q').value.trim())})});
    const d=await r.json();b.textContent=d.text||d.error||'알림 걸어 뒀어요';if(d.ok)b.disabled=true;
  }catch(e){b.textContent='알림을 걸지 못했어요. 잠시 후 다시 눌러 주세요'}
}
function go(q){$('#q').value=q;history.replaceState(null,'',(window.NOW_Q?'/now/':'')+'?q='+encodeURIComponent(q));ai(q);render(q)}
favDraw();$('#out').addEventListener('click',e=>{const cam=e.target.closest('.cam');if(cam){camPlay(cam);return}const al=e.target.closest('.al');if(al&&!al.disabled){alertOn(al);return}const b=e.target.closest('.fav');if(b){favToggle(b.dataset.q);render($('#q').value.trim())}});
$('#f').onsubmit=e=>{e.preventDefault();go($('#q').value.trim())};
fetch('/now/places.json').then(r=>r.ok?r.json():null).then(d=>{if(d&&d.places&&d.places.length)$('#chips').innerHTML=(d.events||[]).slice(0,4).concat(d.places).slice(0,12).map(c=>`<a href="/now/${encodeURIComponent(c.name)}/">${E(c.name)}</a>`).join('')}).catch(()=>{});
$('#chips').innerHTML=['여의도 불꽃축제','에버랜드','티익스프레스','오사카 날씨','파리','LA 한인타운','키이우','강남역'].map(c=>`<a href="?q=${encodeURIComponent(c)}">${c}</a>`).join('');
$('#out').onclick=e=>{const h=e.target.closest('.hero');if(h&&h.dataset.v){h.outerHTML=`<div style="position:relative;padding-top:56.25%;margin-bottom:4px"><iframe src="https://www.youtube.com/embed/${encodeURIComponent(h.dataset.v)}?autoplay=1&mute=1" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen style="position:absolute;inset:0;width:100%;height:100%;border:0;border-radius:10px"></iframe></div>`}};
$('#chips').onclick=e=>{const a=e.target.closest('a');if(a){e.preventDefault();go(a.textContent)}};
const q0=new URLSearchParams(location.search).get('q')||window.NOW_Q||'';$('#q').value=q0;render(q0);
fetch('/now/api.json').then(r=>r.ok?r.json():null).then(c=>{if(c&&c.url){API=c.url.replace(/\/$/,'');if(q0){ai(q0);render(q0)}}}).catch(()=>{});
fetch('/now/data.json?t='+Math.floor(Date.now()/3e5)).then(r=>r.json()).then(d=>{D=d;$('#upd').textContent='데이터 갱신: '+ago(d.updated);render($('#q').value.trim())}).catch(()=>{$('#out').innerHTML='<div class="card">데이터를 불러오지 못했어요. 잠시 후 다시 시도해 주세요.</div>'});
})();
