import pathlib
SITE="https://barotool.kr"

FAQ={
"salary/":[("비과세액은 얼마로 넣어야 하나요?","대부분 회사는 식대 월 20만 원을 비과세로 처리해요. 차량유지비(월 20만 원), 6세 이하 자녀 보육수당(월 20만 원)도 비과세예요. 급여명세서의 비과세 항목 합계를 넣으면 가장 정확해요."),("급여명세서와 금액이 조금 달라요.","소득세는 회사가 국세청 간이세액표로 떼고, 연말정산 때 실제 세금과 정산해요. 이 계산기는 간이세액표 산출 방식을 따라 추정한 값이라 몇천 원 차이가 날 수 있어요. 자녀 세액공제나 원천징수 비율(80%·120%) 선택도 차이를 만들어요."),("연봉 4천만 원이면 실수령액이 얼마인가요?","비과세 식대 20만 원, 부양가족 1명 기준으로 월 약 290만 원대예요. 위 계산기에서 연봉을 선택하고 40,000,000을 넣어 보세요."),("국민연금 상한액은 왜 있나요?","국민연금은 기준소득월액 상한(2026년 7월~2027년 6월 659만 원)까지만 보험료를 매겨요. 월급이 이보다 많아도 국민연금은 상한액 기준으로 계산돼요.")],
"juhyu/":[("주 15시간이 안 되면 주휴수당이 없나요?","네. 1주 소정근로시간이 15시간 미만인 초단시간 근로자는 주휴수당, 연차, 퇴직금 대상이 아니에요."),("결근한 주에도 주휴수당을 받나요?","그 주의 소정근로일을 개근해야 주휴수당이 생겨요. 지각이나 조퇴는 결근이 아니라서 주휴수당에 영향이 없어요."),("5인 미만 사업장도 주휴수당을 주나요?","네. 주휴수당은 사업장 규모와 관계없이 모든 사업장에 적용돼요."),("월급제인데 주휴수당이 따로 있나요?","월급에는 보통 주휴수당이 이미 포함돼 있어요. 주 40시간 월급제의 월 209시간에는 주휴 35시간 정도가 들어가 있어요.")],
"severance/":[("퇴직금은 누가 받을 수 있나요?","같은 사업장에서 1년 이상, 4주 평균 주 15시간 이상 일하고 퇴사하면 받을 수 있어요. 정규직, 계약직, 아르바이트 모두 해당돼요."),("퇴직금은 언제까지 받아야 하나요?","퇴사일로부터 14일 안에 지급하는 게 원칙이에요. 늦어지면 지연이자가 붙고, 고용노동부에 진정할 수 있어요."),("평균임금이 통상임금보다 적으면요?","1일 평균임금이 통상임금보다 적으면 통상임금을 평균임금으로 써요."),("퇴직금에도 세금이 있나요?","네. 퇴직소득세가 붙지만 근속연수공제 등으로 일반 소득보다 세율이 낮아요. 이 계산기는 세전 금액만 보여 줘요.")],
"hourly/":[("왜 월 209시간인가요?","주 40시간 근무에 주휴 8시간을 더한 48시간에 한 달 평균 주 수(365÷7÷12≒4.345)를 곱하면 약 209시간이에요."),("2026년 최저 월급은 얼마인가요?","최저시급 10,320원 × 209시간 = 2,156,880원이에요."),("주 20시간이면 월 몇 시간인가요?","주휴 4시간을 더한 24시간 × 4.345 ≒ 104.3시간이에요.")],
"annual-leave/":[("입사 첫해에도 연차가 있나요?","1년 미만 근로자는 1개월 개근할 때마다 1일씩, 최대 11일이 생겨요."),("연차를 다 못 쓰면요?","회사가 사용 촉진 절차를 거치지 않았다면 남은 연차는 연차수당으로 받을 수 있어요."),("5인 미만 사업장도 연차가 있나요?","상시 근로자 5인 미만 사업장에는 연차휴가 규정이 적용되지 않아요."),("회계연도 기준으로 주는 회사는요?","회사가 1월 1일 기준으로 일괄 부여하기도 해요. 이 경우 퇴사할 때 입사일 기준보다 적게 받았다면 차이를 정산해야 해요.")],
"vat/":[("간이과세자도 부가세 10%인가요?","간이과세자는 업종별 부가가치율을 곱해 실제로 내는 세금이 더 적어요. 이 계산기는 일반과세 10% 기준이에요."),("견적서 금액이 VAT 포함인지 어떻게 아나요?","보통 '부가세 별도' 또는 'VAT 포함'이라고 적혀 있어요. 표시가 없으면 소비자 가격은 포함, 사업자 간 견적은 별도인 경우가 많아요.")],
"loan/":[("어떤 상환 방식이 유리한가요?","총이자를 줄이려면 원금균등, 매달 부담을 일정하게 하려면 원리금균등이 좋아요. 만기일시는 월 부담은 가장 적지만 총이자가 가장 많아요."),("중도상환수수료도 계산되나요?","아니요. 중도상환수수료는 은행과 상품마다 달라서 계약서를 확인해 주세요.")],
"savings/":[("적금 금리 5%면 이자도 5%인가요?","아니요. 적금은 매달 넣은 돈이 예치된 기간만큼만 이자가 붙어서, 12개월 적금의 실제 이자는 연 금리의 절반 정도예요."),("비과세 적금은 누가 가입할 수 있나요?","만 65세 이상, 장애인 등 조건에 맞는 사람만 비과세종합저축으로 가입할 수 있어요.")],
"rent-convert/":[("전환율은 얼마로 넣어야 하나요?","주택임대차보호법상 상한은 한국은행 기준금리에 2%를 더한 값이에요. 실제 시장 전환율은 지역마다 달라서 한국부동산원 전월세전환율 통계를 참고하면 좋아요."),("집주인이 상한보다 높게 요구하면요?","계약 기간 중 보증금을 월세로 바꿀 때는 법정 상한을 넘는 부분이 무효예요. 새 계약은 당사자 합의에 따라요.")],
}
def faqhtml(path):
    items=FAQ.get(path)
    if not items: return ""
    return "<h2>자주 묻는 질문</h2>"+"".join(f'<div class="card"><b>Q. {q}</b><p>{a}</p></div>' for q,a in items)

PROMO_PAGES={"juhyu/","hourly/","salary/","severance/","annual-leave/"}
def promohtml(path):
    if path not in PROMO_PAGES: return ""
    return ('<div class="card" style="border:2px solid #f1c40f"><b>사장님이세요? 알바·직원 급여를 매달 손으로 계산하고 계신다면</b>'
            '<p>시급과 근무시간만 넣으면 주휴수당까지 자동으로 계산되는 급여대장 엑셀을 만들어 드려요. 2027 최저시급 반영.</p>'
            '<p><a href="https://kmong.com/gig/911271" target="_blank" rel="noopener">크몽에서 급여대장 엑셀 보기 →</a></p>'
            '<p class="note">바로툴 운영자가 크몽에서 직접 판매하는 상품이에요(자기 상품 홍보).</p></div>')

def page(path,title,desc,body,script=""):
    body=body+promohtml(path)+faqhtml(path)
    canon=SITE+"/"+path
    html=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="naver-site-verification" content="cc3195177d9e8e3849e6598fbd73c68293322747" />
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canon}"><meta property="og:type" content="website">
<link rel="stylesheet" href="/assets/style.css">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5831081788127310" crossorigin="anonymous"></script></head><body>
<header><a href="/">바로툴</a><span>바로 쓰는 무료 계산기</span></header>
<main>{body}</main>
<footer>계산 결과는 참고용 추정치이며 법적 효력이 없습니다. 정확한 금액은 회사 급여 담당자, 국세청·고용노동부 안내를 확인하세요. 2026년 기준.<br><a href="/about/">소개</a> · <a href="/privacy/">개인정보처리방침</a> · <a href="/contact/">문의</a> · © 바로툴</footer>
<script src="/assets/calc.js"></script><script>const W=n=>Math.round(n).toLocaleString('ko-KR')+'원';const V=id=>+document.getElementById(id).value.replace(/[^0-9.]/g,'');{script}</script>
</body></html>'''
    p=pathlib.Path(path or ".")/"index.html"; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(html,encoding="utf-8")

page("", "바로툴 - 지금 현장 검색(실시간 인파·날씨·대기줄) · 월급 실수령액 계산기",
 "지금 가도 될까? 강남역·에버랜드·오사카 어디든 실시간 인파, 날씨, 대기줄, 버스·지하철 도착을 한눈에. 2026년 월급 실수령액·주휴수당·퇴직금 계산기도 회원가입 없이 무료.",
 '''<h1>지금 현장 검색과 무료 계산기</h1><p class="sub">어디든 지금 상황을 바로 확인하고, 2026년 요율 기준 계산기도 회원가입 없이 쓰세요.</p>
<div class="list"><a href="/now/"><b>지금 현장 검색 <span style="font-size:12px;color:#c0392b">NEW</span></b>어디든 검색하면 지금 날씨·인파·줄·교통 상황을 한눈에</a>
<a href="/salary/"><b>월급 실수령액 계산기</b>4대보험과 소득세를 빼고 실제 받는 돈</a>
<a href="/juhyu/"><b>주휴수당 계산기</b>알바·단시간 근로자 주휴수당과 월 환산액</a>
<a href="/severance/"><b>퇴직금 계산기</b>입사일·퇴사일과 최근 3개월 급여로 퇴직금 추정</a>
<a href="/hourly/"><b>시급 ↔ 월급 변환</b>주휴 포함 월 209시간 기준 환산</a>
<a href="/annual-leave/"><b>연차 계산기</b>입사일로 올해 연차 일수 확인</a>
<a href="/vat/"><b>부가세 계산기</b>공급가액과 부가세 10% 나누기·더하기</a>
<a href="/loan/"><b>대출 이자 계산기</b>원리금균등·원금균등·만기일시 비교</a>
<a href="/savings/"><b>적금 이자 계산기</b>세후 만기 수령액</a>
<a href="/rent-convert/"><b>전월세 전환 계산기</b>보증금↔월세 환산</a></div>''')

page("salary/", "월급 실수령액 계산기 2026 - 4대보험·소득세 공제 후 금액 | 바로툴",
 "2026년 국민연금 4.75%, 건강보험 3.595% 등 최신 요율로 월급 실수령액을 계산합니다. 연봉·월급 모두 가능.",
 '''<h1>월급 실수령액 계산기</h1><p class="sub">2026년 4대보험 요율과 근로소득 간이세액 방식으로 계산해요.</p>
<div class="card"><label>급여 구분</label><select id="mode"><option value="m">월급</option><option value="y">연봉</option></select>
<label>금액 (원)</label><input id="amt" inputmode="numeric" value="3,000,000">
<div class="row"><div><label>비과세액 (월, 식대 등)</label><input id="nt" inputmode="numeric" value="200,000"></div>
<div><label>부양가족 수 (본인 포함)</label><select id="fam"><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option></select></div></div>
<button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><div>예상 월 실수령액</div><div class="big" id="net"></div><table id="tb"></table>
<p class="note">소득세는 간이세액표 산출 방식을 따른 추정치라 실제 급여명세서와 수천 원 차이가 날 수 있어요. 자녀 세액공제는 반영하지 않았어요.</p></div>
<h2>2026년 근로자 부담 요율</h2><table><tr><td>국민연금</td><td>4.75% (기준소득월액 41만~659만 원)</td></tr><tr><td>건강보험</td><td>3.595%</td></tr><tr><td>장기요양보험</td><td>건강보험료의 13.14%</td></tr><tr><td>고용보험</td><td>0.9%</td></tr></table>
<h2>계산 방법</h2><p>과세 대상 급여(월급 − 비과세액)에 각 요율을 곱해 4대보험을 구하고, 근로소득공제·인적공제·연금보험료공제를 뺀 과세표준에 기본세율을 적용해 연간 소득세를 구한 뒤 12로 나눠요. 지방소득세는 소득세의 10%예요.</p>''',
 '''document.getElementById('amt').addEventListener('input',e=>{const v=e.target.value.replace(/[^0-9]/g,'');e.target.value=v?(+v).toLocaleString('ko-KR'):''});
function go(){let a=V('amt');if(document.getElementById('mode').value==='y')a=a/12;const r=BT.netPay({monthly:a,nonTaxable:V('nt'),family:+document.getElementById('fam').value});
document.getElementById('net').textContent=W(r.net);const rows=[['국민연금',r.pension],['건강보험',r.health],['장기요양',r.ltc],['고용보험',r.employ],['소득세',r.tax],['지방소득세',r.local],['공제 합계',r.total]];
document.getElementById('tb').innerHTML=rows.map(([k,v])=>`<tr><td>${k}</td><td>${W(v)}</td></tr>`).join('');document.getElementById('out').hidden=false;}''')

page("juhyu/", "주휴수당 계산기 2026 - 최저시급 10,320원 기준 | 바로툴",
 "주 15시간 이상 일하면 받는 주휴수당을 계산합니다. 2026년 최저시급 10,320원 기준, 월 환산액까지.",
 '''<h1>주휴수당 계산기</h1><p class="sub">1주 소정근로시간이 15시간 이상이면 주휴수당을 받아요.</p>
<div class="card"><div class="row"><div><label>시급 (원)</label><input id="hw" inputmode="numeric" value="10320"></div><div><label>1주 근무시간</label><input id="wh" inputmode="decimal" value="20"></div></div>
<button onclick="go()">계산하기</button></div><div class="card" id="out" hidden><div>1주 주휴수당</div><div class="big" id="r1"></div><table id="tb"></table></div>
<h2>계산 방법</h2><p>주휴수당 = (1주 근무시간 ÷ 40) × 8 × 시급. 주 40시간 이상이면 8시간분으로 고정돼요. 2026년 최저시급은 10,320원이에요.</p>''',
 '''function go(){const r=BT.juhyu({hourly:V('hw'),weeklyHours:V('wh')});const o=document.getElementById('out');o.hidden=false;
if(!r.eligible){document.getElementById('r1').textContent='대상 아님';document.getElementById('tb').innerHTML='<tr><td>주 15시간 미만은 주휴수당이 없어요.</td><td></td></tr>';return}
document.getElementById('r1').textContent=W(r.pay);document.getElementById('tb').innerHTML=`<tr><td>주휴 인정 시간</td><td>${r.hours.toFixed(1)}시간</td></tr><tr><td>월 환산 주휴수당</td><td>${W(r.monthly)}</td></tr><tr><td>주휴 포함 월 예상 급여</td><td>${W(V('hw')*V('wh')*365/7/12+r.monthly)}</td></tr>`}''')

page("severance/", "퇴직금 계산기 2026 - 평균임금으로 바로 계산 | 바로툴",
 "입사일, 퇴사일, 최근 3개월 급여로 퇴직금을 계산합니다. 상여금·연차수당 반영, 무료.",
 '''<h1>퇴직금 계산기</h1><p class="sub">1년 이상, 주 15시간 이상 일했다면 퇴직금을 받을 수 있어요.</p>
<div class="card"><div class="row"><div><label>입사일</label><input type="date" id="s" value="2024-01-02"></div><div><label>퇴사일 (마지막 근무 다음 날)</label><input type="date" id="e" value="2026-12-31"></div></div>
<label>최근 3개월 급여 합계 (세전, 원)</label><input id="p3" inputmode="numeric" value="9000000">
<div class="row"><div><label>연간 상여금 (원)</label><input id="bo" inputmode="numeric" value="0"></div><div><label>연차수당 (원)</label><input id="lv" inputmode="numeric" value="0"></div></div>
<button onclick="go()">계산하기</button></div><div class="card" id="out" hidden><div>예상 퇴직금 (세전)</div><div class="big" id="r1"></div><table id="tb"></table>
<p class="note">퇴직소득세는 반영하지 않았어요. 실제 지급액은 회사 규정과 세금에 따라 달라요.</p></div>
<h2>계산 방법</h2><p>1일 평균임금 = (최근 3개월 급여 + 연간 상여금 × 3/12 + 연차수당 × 3/12) ÷ 최근 3개월 일수. 퇴직금 = 1일 평균임금 × 30 × (재직일수 ÷ 365).</p>''',
 '''function go(){const r=BT.severance({start:document.getElementById('s').value,end:document.getElementById('e').value,last3Pay:V('p3'),annualBonus:V('bo'),annualLeavePay:V('lv')});
document.getElementById('out').hidden=false;if(!r.eligible){document.getElementById('r1').textContent='대상 아님';document.getElementById('tb').innerHTML='<tr><td>재직기간이 1년 미만이에요.</td><td></td></tr>';return}
document.getElementById('r1').textContent=W(r.pay);document.getElementById('tb').innerHTML=`<tr><td>재직일수</td><td>${r.days.toLocaleString()}일</td></tr><tr><td>1일 평균임금</td><td>${W(r.avgDaily)}</td></tr>`}''')


page("vat/", "부가세 계산기 - 공급가액·부가세 10% 바로 계산 | 바로툴",
 "합계금액에서 공급가액과 부가세를 나누거나, 공급가액에 부가세 10%를 더해 계산합니다.",
 '''<h1>부가세 계산기</h1><p class="sub">부가가치세 10% 기준으로 계산해요.</p>
<div class="card"><label>계산 방식</label><select id="md"><option value="t">합계금액에서 나누기 (VAT 포함 금액 입력)</option><option value="s">공급가액에 더하기 (VAT 별도 금액 입력)</option></select>
<label>금액 (원)</label><input id="a" inputmode="numeric" value="110000"><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><table id="tb"></table></div>
<h2>계산 방법</h2><p>공급가액 = 합계금액 ÷ 1.1 (원 단위 내림 후 나머지를 부가세로), 부가세 = 공급가액 × 10%.</p>''',
 '''function go(){const a=V('a');let s,v;if(document.getElementById('md').value==='t'){s=Math.floor(a/1.1);v=a-s}else{s=a;v=Math.floor(a*0.1)}
document.getElementById('tb').innerHTML=`<tr><td>공급가액</td><td>${W(s)}</td></tr><tr><td>부가세</td><td>${W(v)}</td></tr><tr><td>합계</td><td>${W(s+v)}</td></tr>`;document.getElementById('out').hidden=false}''')

page("annual-leave/", "연차 계산기 2026 - 입사일로 연차휴가 일수 계산 | 바로툴",
 "입사일과 기준일로 근로기준법상 연차휴가 발생 일수를 계산합니다. 1년 미만 월차, 3년 이상 가산 연차 포함.",
 '''<h1>연차 계산기</h1><p class="sub">근로기준법 제60조 기준(입사일 기준)으로 계산해요. 5인 이상 사업장에 적용돼요.</p>
<div class="card"><div class="row"><div><label>입사일</label><input type="date" id="s" value="2023-03-02"></div><div><label>기준일</label><input type="date" id="e"></div></div><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><div>올해 발생 연차</div><div class="big" id="r1"></div><table id="tb"></table></div>
<h2>계산 방법</h2><p>1년 미만은 1개월 개근마다 1일(최대 11일). 1년 이상 80% 이상 출근 시 15일, 3년차부터 2년마다 1일씩 늘어 최대 25일이에요.</p>''',
 '''document.getElementById('e').valueAsDate=new Date();
function go(){const s=new Date(document.getElementById('s').value),e=new Date(document.getElementById('e').value);let m=(e.getFullYear()-s.getFullYear())*12+e.getMonth()-s.getMonth();if(e.getDate()<s.getDate())m--;const y=Math.floor(m/12);let d,info;
if(y<1){d=Math.min(Math.max(m,0),11);info='1년 미만 월 단위 연차'}else{d=Math.min(15+Math.floor((y-1)/2),25);info='근속 '+y+'년차 이상 연차'}
document.getElementById('r1').textContent=d+'일';document.getElementById('tb').innerHTML=`<tr><td>근속 개월</td><td>${m}개월</td></tr><tr><td>구분</td><td>${info}</td></tr>`;document.getElementById('out').hidden=false}''')

page("hourly/", "시급 월급 변환 계산기 2026 - 주휴 포함 월 환산 | 바로툴",
 "시급을 주휴수당 포함 월급으로, 월급을 시급으로 바꿔 계산합니다. 주 40시간이면 월 209시간 기준.",
 '''<h1>시급 ↔ 월급 변환 계산기</h1><p class="sub">주휴시간을 포함한 월 소정근로시간으로 환산해요. 2026년 최저시급 10,320원이면 주 40시간 기준 월 2,156,880원이에요.</p>
<div class="card"><label>변환 방향</label><select id="md"><option value="h">시급 → 월급</option><option value="m">월급 → 시급</option></select>
<div class="row"><div><label>금액 (원)</label><input id="a" inputmode="numeric" value="10320"></div><div><label>1주 근무시간</label><input id="wh" inputmode="decimal" value="40"></div></div><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><div id="lb"></div><div class="big" id="r1"></div><table id="tb"></table></div>
<h2>계산 방법</h2><p>월 소정근로시간 = (1주 근무시간 + 주휴시간) × 365 ÷ 7 ÷ 12. 주 40시간이면 (40+8)×4.345 ≒ 209시간이에요.</p>''',
 '''function go(){const w=V('wh');const jh=w>=15?Math.min(w,40)/40*8:0;const mh=Math.round((w+jh)*365/7/12*10)/10;const mhr=w>=40?209:mh;const a=V('a');const isH=document.getElementById('md').value==='h';
const r=isH?a*mhr:a/mhr;document.getElementById('lb').textContent=isH?'월 환산 급여':'환산 시급';document.getElementById('r1').textContent=W(r);
document.getElementById('tb').innerHTML=`<tr><td>월 소정근로시간</td><td>${mhr}시간</td></tr><tr><td>주휴시간(주)</td><td>${jh.toFixed(1)}시간</td></tr>`+(!isH&&r<BT.R.minWage?'<tr><td>⚠️ 2026년 최저시급(10,320원) 미달</td><td></td></tr>':'');document.getElementById('out').hidden=false}''')

page("loan/", "대출 이자 계산기 - 원리금균등·원금균등·만기일시 비교 | 바로툴",
 "대출금, 금리, 기간을 넣으면 상환 방식별 월 상환액과 총이자를 비교해 줍니다.",
 '''<h1>대출 이자 계산기</h1><p class="sub">상환 방식 3가지의 월 상환액과 총이자를 한 번에 비교해요.</p>
<div class="card"><label>대출금 (원)</label><input id="p" inputmode="numeric" value="100000000"><div class="row"><div><label>연 금리 (%)</label><input id="r" inputmode="decimal" value="4.5"></div><div><label>기간 (개월)</label><input id="n" inputmode="numeric" value="360"></div></div><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><table id="tb"></table></div>
<h2>상환 방식 차이</h2><p><b>원리금균등</b>은 매달 같은 금액을 내고, <b>원금균등</b>은 원금을 똑같이 나눠 갚아 처음엔 많이 내고 점점 줄어요. <b>만기일시</b>는 이자만 내다가 마지막에 원금을 한 번에 갚아요. 총이자는 원금균등이 가장 적고 만기일시가 가장 많아요.</p>''',
 '''function go(){const P=V('p'),i=V('r')/100/12,n=V('n');const a=i?P*i/(1-Math.pow(1+i,-n)):P/n;const t1=a*n-P;const first2=P/n+P*i,t2=P*i*(n+1)/2;const t3=P*i*n;
document.getElementById('tb').innerHTML=`<tr><td><b>원리금균등</b> 월 상환액</td><td>${W(a)}</td></tr><tr><td>총이자</td><td>${W(t1)}</td></tr><tr><td><b>원금균등</b> 첫 달 상환액</td><td>${W(first2)}</td></tr><tr><td>총이자</td><td>${W(t2)}</td></tr><tr><td><b>만기일시</b> 월 이자</td><td>${W(P*i)}</td></tr><tr><td>총이자</td><td>${W(t3)}</td></tr>`;document.getElementById('out').hidden=false}''')

page("savings/", "적금 이자 계산기 - 세후 수령액(15.4% 과세) | 바로툴",
 "월 납입액, 금리, 기간으로 적금 만기 세후 수령액을 계산합니다. 단리·월복리, 일반과세 15.4%와 비과세 비교.",
 '''<h1>적금 이자 계산기</h1><p class="sub">매달 같은 금액을 넣는 정기적금 기준이에요.</p>
<div class="card"><label>월 납입액 (원)</label><input id="m" inputmode="numeric" value="500000"><div class="row"><div><label>연 금리 (%)</label><input id="r" inputmode="decimal" value="3.5"></div><div><label>기간 (개월)</label><input id="n" inputmode="numeric" value="12"></div></div>
<div class="row"><div><label>이자 방식</label><select id="k"><option value="s">단리</option><option value="c">월복리</option></select></div><div><label>과세</label><select id="t"><option value="0.154">일반과세 15.4%</option><option value="0.014">세금우대 1.4%</option><option value="0">비과세</option></select></div></div><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><div>만기 세후 수령액</div><div class="big" id="r1"></div><table id="tb"></table></div>
<h2>계산 방법</h2><p>단리 적금 이자 = 월 납입액 × 연 금리 × n(n+1)/2 ÷ 12. 월복리는 매달 이자가 원금에 붙어요. 이자소득세는 일반과세 기준 15.4%(소득세 14% + 지방소득세 1.4%)예요.</p>''',
 '''function go(){const m=V('m'),r=V('r')/100,n=V('n'),tx=+document.getElementById('t').value;let it;if(document.getElementById('k').value==='s'){it=m*r*n*(n+1)/2/12}else{const i=r/12;let b=0;for(let k=0;k<n;k++)b=(b+m)*(1+i);it=b-m*n}
const tax=Math.floor(it*tx/10)*10;document.getElementById('r1').textContent=W(m*n+it-tax);document.getElementById('tb').innerHTML=`<tr><td>원금</td><td>${W(m*n)}</td></tr><tr><td>세전 이자</td><td>${W(it)}</td></tr><tr><td>이자 세금</td><td>${W(tax)}</td></tr>`;document.getElementById('out').hidden=false}''')

page("rent-convert/", "전월세 전환 계산기 - 보증금↔월세 환산 | 바로툴",
 "전세 보증금을 월세로, 월세를 보증금으로 바꿔 계산합니다. 전환율을 직접 넣어 비교하세요.",
 '''<h1>전월세 전환 계산기</h1><p class="sub">보증금 일부를 월세로 돌리거나, 월세를 보증금으로 바꿀 때 써요.</p>
<div class="card"><label>변환 방향</label><select id="md"><option value="a">보증금 → 월세</option><option value="b">월세 → 보증금</option></select><label id="la">월세로 돌릴 보증금 (원)</label><input id="a" inputmode="numeric" value="50000000">
<label>전환율 (연 %)</label><input id="r" inputmode="decimal" value="4.5"><p class="note">주택임대차보호법상 전환율 상한은 "한국은행 기준금리 + 2%"예요. 계약 시점의 기준금리를 확인해 넣어 주세요.</p><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><div id="lb"></div><div class="big" id="r1"></div></div>
<h2>계산 방법</h2><p>월세 = 전환할 보증금 × 전환율 ÷ 12. 보증금 = 월세 × 12 ÷ 전환율.</p>''',
 '''document.getElementById('md').onchange=e=>{document.getElementById('la').textContent=e.target.value==='a'?'월세로 돌릴 보증금 (원)':'보증금으로 바꿀 월세 (원)'};
function go(){const a=V('a'),r=V('r')/100;const isA=document.getElementById('md').value==='a';document.getElementById('lb').textContent=isA?'늘어나는 월세':'늘어나는 보증금';document.getElementById('r1').textContent=W(isA?a*r/12:a*12/r);document.getElementById('out').hidden=false}''')

page("about/", "바로툴 소개 | 바로툴", "바로툴은 회원가입 없이 바로 쓰는 무료 생활·업무 계산기 사이트입니다.",
 '''<h1>바로툴 소개</h1><div class="card"><p>바로툴은 월급, 알바비, 퇴직금, 연차, 세금처럼 자주 헷갈리는 숫자를 회원가입 없이 바로 계산할 수 있게 만든 무료 계산기 사이트예요.</p>
<p>모든 계산은 여러분의 브라우저 안에서만 이뤄지고, 입력한 금액은 서버로 전송되거나 저장되지 않아요.</p>
<p>요율과 기준은 매년 바뀌는 법령과 정부 고시를 확인해 갱신해요. 현재 기준은 2026년이에요. 계산 결과는 참고용이며, 틀린 부분이나 필요한 계산기가 있으면 <a href="/contact/">문의</a>로 알려 주세요.</p></div>''')

page("contact/", "문의하기 | 바로툴", "바로툴 계산기 오류 제보, 새 계산기 제안, 제휴 문의.",
 '''<h1>문의하기</h1><div class="card"><p>계산 오류 제보, 새 계산기 제안, 제휴 문의는 아래 이메일로 보내 주세요. 보통 1~2일 안에 답장드려요.</p>
<p class="big" style="font-size:22px">simburoomgo@gmail.com</p><p class="note">오류 제보 시 사용한 계산기 주소와 입력값을 함께 보내 주시면 빨리 고칠 수 있어요.</p></div>''')

page("privacy/", "개인정보처리방침 | 바로툴", "바로툴 개인정보처리방침",
 '''<h1>개인정보처리방침</h1><div class="card">
<p>바로툴(이하 "사이트")은 이용자의 개인정보를 중요하게 여기며 「개인정보 보호법」을 지킵니다.</p>
<h2>1. 수집하는 개인정보</h2><p>사이트는 회원가입이 없으며 이름, 연락처 등 개인정보를 직접 수집하지 않습니다. 계산기에 입력한 값은 이용자의 브라우저 안에서만 처리되고 서버로 전송·저장되지 않습니다. 이메일로 문의하는 경우 답변을 위해 이메일 주소와 문의 내용을 받으며, 답변 후 1년이 지나면 삭제합니다.</p>
<h2>2. 쿠키와 광고</h2><p>사이트는 광고 게재를 위해 Google 애드센스를 사용할 수 있습니다. Google 등 제3자 광고 사업자는 쿠키를 사용해 이용자가 이 사이트나 다른 사이트를 방문한 기록을 바탕으로 광고를 보여줄 수 있습니다. 이용자는 <a href="https://adssettings.google.com" rel="nofollow">Google 광고 설정</a>에서 맞춤 광고를 끌 수 있고, 브라우저 설정에서 쿠키 저장을 거부할 수 있습니다. 자세한 내용은 <a href="https://policies.google.com/technologies/ads" rel="nofollow">Google 광고 정책</a>을 참고하세요.</p>
<h2>알림 신청</h2><p>지금 현장 검색에서 알림을 신청하면 알림을 보내는 데 필요한 브라우저 푸시 주소와 신청한 장소를 최대 12시간 보관한 뒤 자동으로 삭제합니다. 이름·연락처는 받지 않으며 다른 용도로 쓰지 않습니다.</p>
<h2>3. 방문 통계</h2><p>사이트 개선을 위해 방문 수, 페이지 조회 같은 익명 통계를 수집할 수 있으며, 개인을 식별하지 않습니다.</p>
<h2>4. 개인정보 보호책임자</h2><p>바로툴 운영자 · simburoomgo@gmail.com</p>
<h2 id="delete">5. 지금 현장 검색과 Threads 데이터 · 삭제 요청</h2><p>지금 현장 검색은 Threads 공식 API로 받은 공개 글을 작성자 이름, 작성 시각, 원문 링크와 함께 보여 줍니다. 글은 따로 보관하지 않으며, 호출을 줄이기 위한 임시 보관(최대 15분) 뒤 자동으로 지워집니다. 방문자는 Threads로 로그인하지 않으며, 방문자의 Threads 계정 정보는 수집하지 않습니다. 본인 글이 표시되지 않기를 원하거나 데이터 삭제를 요청하려면 simburoomgo@gmail.com 으로 글 주소를 보내 주세요. 확인 후 7일 안에 처리하고 결과를 알려 드립니다. (Data deletion: email simburoomgo@gmail.com with the post URL; we remove it within 7 days.)</p>
<h2>6. 이용 한도 관리</h2><p>지금 현장 검색은 과도한 사용을 막기 위해 접속 주소(IP)를 복원할 수 없는 암호화 값으로 바꿔 하루 검색 횟수만 최대 24시간 보관하고, 원래 주소는 저장하지 않습니다. 현재 방문자 글은 받지 않습니다. 잘못된 정보 신고나 게시 중단 요청은 simburoomgo@gmail.com 으로 보내 주세요.</p>
<h2>7. 변경</h2><p>이 방침이 바뀌면 이 페이지에 공지합니다. 시행일: 2026년 12월 10일.</p></div>''')
pathlib.Path("robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\nSitemap: {SITE}/sitemap-now.xml\n")
urls="".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in ["","now/","salary/","juhyu/","severance/","hourly/","annual-leave/","vat/","loan/","savings/","rent-convert/","about/","contact/","privacy/"])
pathlib.Path("sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
pathlib.Path("ads.txt").write_text("google.com, pub-5831081788127310, DIRECT, f08c47fec0942fa0\n")
pathlib.Path("CNAME").write_text("barotool.kr\n")
