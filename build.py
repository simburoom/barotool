import json, pathlib, subprocess
SITE="https://barotool.kr"

FAQ={
"salary/":[("비과세액은 얼마로 넣어야 하나요?","대부분 회사는 식대 월 20만 원을 비과세로 처리해요. 차량유지비(월 20만 원), 6세 이하 자녀 보육수당(월 20만 원)도 비과세예요. 급여명세서의 비과세 항목 합계를 넣으면 가장 정확해요."),("급여명세서와 금액이 조금 달라요.","소득세는 회사가 국세청 간이세액표로 떼고, 연말정산 때 실제 세금과 정산해요. 이 계산기는 간이세액표(2026년 2월 27일 개정)와 같은 방식으로 계산하지만 회사 설정에 따라 조금 차이가 날 수 있어요. 자녀 세액공제나 원천징수 비율(80%·120%) 선택도 차이를 만들어요."),("연봉 4천만 원이면 실수령액이 얼마인가요?","비과세 식대 20만 원, 부양가족 1명 기준으로 2027년에는 월 약 292만 7천 원, 2026년에는 월 약 293만 6천 원이에요. 위 계산기에서 연봉을 선택하고 40,000,000을 넣어 보세요."),("국민연금 상한액은 왜 있나요?","국민연금은 기준소득월액 상한(2026년 7월~2027년 6월 659만 원)까지만 보험료를 매겨요. 월급이 이보다 많아도 국민연금은 상한액 기준으로 계산돼요. 2027년 7월부터 적용할 상한액은 아직 고시되지 않았어요."),("2027년에는 월급에서 얼마나 더 빠지나요?","국민연금 근로자 몫이 4.75%에서 5%로, 장기요양보험료가 건강보험료의 13.14%에서 13.90%로 올라요. 건강보험료율은 그대로예요. 월급 300만 원(식대 20만 원 비과세)이면 한 달에 약 7,800원 더 빠져요."),("2027년 고용보험료도 오르나요?","근로자 몫을 0.9%에서 1.0%로 올리는 정부안이 나왔지만 2026년 12월 22일 기준으로 확정되지 않았어요. 그래서 이 계산기는 현행 0.9%로 계산하고, 확정되면 바꿀 거예요.")],
"juhyu/":[("주 15시간이 안 되면 주휴수당이 없나요?","네. 1주 소정근로시간이 15시간 미만인 초단시간 근로자는 주휴수당, 연차, 퇴직금 대상이 아니에요."),("결근한 주에도 주휴수당을 받나요?","그 주의 소정근로일을 개근해야 주휴수당이 생겨요. 지각이나 조퇴는 결근이 아니라서 주휴수당에 영향이 없어요."),("5인 미만 사업장도 주휴수당을 주나요?","네. 주휴수당은 사업장 규모와 관계없이 모든 사업장에 적용돼요."),("월급제인데 주휴수당이 따로 있나요?","월급에는 보통 주휴수당이 이미 포함돼 있어요. 주 40시간 월급제의 월 209시간에는 주휴 35시간 정도가 들어가 있어요.")],
"severance/":[("퇴직금은 누가 받을 수 있나요?","같은 사업장에서 1년 이상, 4주 평균 주 15시간 이상 일하고 퇴사하면 받을 수 있어요. 정규직, 계약직, 아르바이트 모두 해당돼요."),("퇴직금은 언제까지 받아야 하나요?","퇴사일로부터 14일 안에 지급하는 게 원칙이에요. 늦어지면 지연이자가 붙고, 고용노동부에 진정할 수 있어요."),("평균임금이 통상임금보다 적으면요?","1일 평균임금이 통상임금보다 적으면 통상임금을 평균임금으로 써요."),("퇴직금에도 세금이 있나요?","네. 퇴직소득세가 붙지만 근속연수공제 등으로 일반 소득보다 세율이 낮아요. 이 계산기는 세전 금액만 보여 줘요.")],
"hourly/":[("왜 월 209시간인가요?","주 40시간 근무에 주휴 8시간을 더한 48시간에 한 달 평균 주 수(365÷7÷12≒4.345)를 곱하면 약 209시간이에요."),("2027년 최저 월급은 얼마인가요?","최저시급 10,700원 × 209시간 = 2,236,300원이에요. 2026년은 10,320원 × 209시간 = 2,156,880원이에요."),("주 20시간이면 월 몇 시간인가요?","주휴 4시간을 더한 24시간 × 4.345 ≒ 104.3시간이에요.")],
"annual-leave/":[("입사 첫해에도 연차가 있나요?","1년 미만 근로자는 1개월 개근할 때마다 1일씩, 최대 11일이 생겨요."),("연차를 다 못 쓰면요?","회사가 사용 촉진 절차를 거치지 않았다면 남은 연차는 연차수당으로 받을 수 있어요."),("5인 미만 사업장도 연차가 있나요?","상시 근로자 5인 미만 사업장에는 연차휴가 규정이 적용되지 않아요."),("회계연도 기준으로 주는 회사는요?","회사가 1월 1일 기준으로 일괄 부여하기도 해요. 이 경우 퇴사할 때 입사일 기준보다 적게 받았다면 차이를 정산해야 해요.")],
"vat/":[("간이과세자도 부가세 10%인가요?","간이과세자는 업종별 부가가치율을 곱해 실제로 내는 세금이 더 적어요. 이 계산기는 일반과세 10% 기준이에요."),("견적서 금액이 VAT 포함인지 어떻게 아나요?","보통 '부가세 별도' 또는 'VAT 포함'이라고 적혀 있어요. 표시가 없으면 소비자 가격은 포함, 사업자 간 견적은 별도인 경우가 많아요.")],
"loan/":[("어떤 상환 방식이 유리한가요?","총이자를 줄이려면 원금균등, 매달 부담을 일정하게 하려면 원리금균등이 좋아요. 만기일시는 월 부담은 가장 적지만 총이자가 가장 많아요."),("중도상환수수료도 계산되나요?","아니요. 중도상환수수료는 은행과 상품마다 달라서 계약서를 확인해 주세요.")],
"savings/":[("적금 금리 5%면 이자도 5%인가요?","아니요. 적금은 매달 넣은 돈이 예치된 기간만큼만 이자가 붙어서, 12개월 적금의 실제 이자는 연 금리의 절반 정도예요."),("비과세 적금은 누가 가입할 수 있나요?","만 65세 이상, 장애인 등 조건에 맞는 사람만 비과세종합저축으로 가입할 수 있어요.")],
"rent-convert/":[("전환율은 얼마로 넣어야 하나요?","주택임대차보호법상 상한은 한국은행 기준금리에 2%를 더한 값이에요. 실제 시장 전환율은 지역마다 달라서 한국부동산원 전월세전환율 통계를 참고하면 좋아요."),("집주인이 상한보다 높게 요구하면요?","계약 기간 중 보증금을 월세로 바꿀 때는 법정 상한을 넘는 부분이 무효예요. 새 계약은 당사자 합의에 따라요.")],
}
GUIDE={
"salary/":'''<h2>월급 300만 원이면 실제로 얼마 받나요? (계산 예시)</h2>
<p>월급 300만 원, 비과세 식대 20만 원, 부양가족 본인 1명으로 계산하면 보험료와 세금은 과세 대상 급여 280만 원을 기준으로 매겨져요.</p>
<table><tr><td></td><td>2027년</td><td>2026년</td></tr><tr><td>국민연금</td><td>140,000원 (5%)</td><td>133,000원 (4.75%)</td></tr><tr><td>건강보험 (3.595%)</td><td>100,660원</td><td>100,660원</td></tr><tr><td>장기요양보험</td><td>13,990원</td><td>13,220원</td></tr><tr><td>고용보험 (0.9%)</td><td>25,200원</td><td>25,200원</td></tr><tr><td>소득세 + 지방소득세</td><td>62,480원</td><td>62,480원</td></tr><tr><td><b>예상 실수령액</b></td><td><b>2,657,670원</b></td><td><b>2,665,440원</b></td></tr></table>
<p>2027년 공제액 약 34만 원 가운데 4대보험이 28만 원 정도로 대부분을 차지해요. 그래서 월급이 조금 오를 때 실수령액은 생각보다 덜 늘어나는 편이에요. 같은 조건에서 월급이 250만 원이면 2027년 실수령액은 약 223만 8천 원이에요.</p>
<h2>실수령액을 바꾸는 네 가지</h2>
<p><b>1. 비과세 항목.</b> 식대(월 20만 원까지), 자가운전보조금, 6세 이하 자녀 보육수당처럼 비과세로 처리되는 금액에는 4대보험과 소득세가 붙지 않아요. 같은 월급이어도 비과세 금액이 크면 실수령액이 늘어요.</p>
<p><b>2. 부양가족 수.</b> 소득세를 뗄 때 본인을 포함한 공제 대상 가족 수가 많을수록 세금이 줄어요. 4대보험료는 가족 수와 관계가 없어요.</p>
<p><b>3. 원천징수 비율.</b> 회사에 신청하면 간이세액의 80%, 100%, 120% 가운데 고를 수 있어요. 80%를 고르면 지금 받는 돈은 늘지만 연말정산 때 더 낼 수 있고, 120%는 그 반대예요. 1년 동안 내는 세금 총액은 같아요.</p>
<p><b>4. 국민연금 상한.</b> 국민연금은 기준소득월액 상한까지만 매기기 때문에 월급이 아주 높으면 연금 공제액은 더 늘지 않아요.</p>
<h2>급여명세서 볼 때 확인할 점</h2>
<p>명세서의 '지급 합계'에서 '공제 합계'를 뺀 금액이 통장에 들어오는 돈이에요. 이 계산기와 수만 원 이상 차이가 나면 비과세 처리, 부양가족 신고, 건강보험 정산분(매년 4월 전후)이 반영됐는지 확인해 보세요.</p>''',
"juhyu/":'''<h2>2027년 최저시급 10,700원 기준 (2027년 1월 1일부터)</h2>
<table><tr><td>주 15시간</td><td>주휴 3시간 → 월 약 837,000원</td></tr><tr><td>주 20시간</td><td>주휴 4시간 → 월 약 1,116,000원</td></tr><tr><td>주 30시간</td><td>주휴 6시간 → 월 약 1,673,000원</td></tr><tr><td>주 40시간</td><td>209시간 → 월 2,236,300원</td></tr></table>
<p>2027년 최저시급은 10,700원으로 2026년보다 380원(3.7%) 올라요. 위 계산기의 시급 칸은 2027년 1월 1일부터 10,700원으로 바뀌고, 그 전에는 직접 10,700을 넣으면 돼요. 알바 급여를 엑셀로 관리한다면 <a href="/payroll-template/">급여대장 무료 양식(2027 반영)</a>을 받아 쓰세요.</p>
<h2>주휴수당 계산 예시</h2>
<table><tr><td>시급 10,320원 · 주 15시간</td><td>주휴 3시간 → 주 30,960원 · 월 약 134,500원</td></tr><tr><td>시급 10,320원 · 주 20시간</td><td>주휴 4시간 → 주 41,280원 · 월 약 179,400원</td></tr><tr><td>시급 12,000원 · 주 30시간</td><td>주휴 6시간 → 주 72,000원 · 월 약 312,900원</td></tr><tr><td>시급 10,320원 · 주 40시간</td><td>주휴 8시간 → 주 82,560원</td></tr></table>
<p>주 20시간 일하는 아르바이트라면 주휴수당만으로 한 달에 약 18만 원이 더해져요. 월 급여를 계산할 때 주휴수당을 빼먹으면 최저임금 위반이 될 수 있으니 사장님과 근로자 모두 꼭 확인하세요.</p>
<h2>주휴수당을 받는 세 가지 조건</h2>
<p><b>1. 1주 소정근로시간이 15시간 이상.</b> 소정근로시간은 근로계약서에 정한 시간이에요. 어느 주에 일이 많아 15시간을 넘겼더라도 계약이 주 12시간이면 원칙적으로 대상이 아니에요. 반대로 계약이 주 15시간 이상이면 실제로 덜 일한 주가 있어도 그 주 출근일을 다 나왔다면 대상이에요.</p>
<p><b>2. 그 주에 정한 날을 모두 출근(개근).</b> 지각·조퇴는 결근이 아니에요. 회사 사정으로 쉬게 한 날이나 연차를 쓴 날도 결근으로 보지 않아요.</p>
<p><b>3. 다음 주에도 근로가 예정.</b> 고용노동부 해석상 마지막 주처럼 다음 주 근로가 예정되지 않은 경우에는 그 주 주휴수당이 생기지 않을 수 있어요.</p>
<h2>헷갈리기 쉬운 경우</h2>
<p><b>여러 곳에서 일하는 경우</b>에는 사업장마다 따로 따져요. A 매장 주 10시간, B 매장 주 10시간이면 두 곳 모두 대상이 아니에요.</p>
<p><b>근무시간이 주마다 다른 경우</b>에는 4주 평균으로 1주 소정근로시간을 계산하는 방식을 많이 써요. 이 계산기에는 그 평균 시간을 넣으면 돼요.</p>
<p><b>못 받은 주휴수당</b>은 임금이라 3년 안에 청구할 수 있어요. 근무 기록(출퇴근 메모, 근무표 사진, 급여 이체 내역)을 남겨 두면 고용노동부 진정 때 도움이 돼요.</p>''',
"severance/":'''<h2>퇴직금 계산 예시</h2>
<p>2023년 3월 2일 입사, 2026년 3월 2일 퇴사(재직 1,096일), 최근 3개월 급여 합계 900만 원, 연간 상여금 300만 원, 연차수당 60만 원인 경우예요.</p>
<table><tr><td>3개월 임금 총액</td><td>900만 원 + 300만 원 × 3/12 + 60만 원 × 3/12 = 990만 원</td></tr><tr><td>1일 평균임금</td><td>990만 원 ÷ 90일 = 110,000원</td></tr><tr><td>퇴직금</td><td>110,000원 × 30일 × 1,096 ÷ 365 ≒ <b>약 991만 원</b></td></tr></table>
<p>상여금과 연차수당을 빼고 월급만 넣으면 약 901만 원으로, 90만 원 가까이 적게 나와요. 상여금을 받는 회사라면 꼭 함께 넣으세요.</p>
<h2>평균임금에 들어가는 것과 빠지는 것</h2>
<p><b>들어가는 것:</b> 기본급, 고정적으로 받는 수당(직책·자격·식대 등), 연장·야간·휴일 근로수당, 정기 상여금, 퇴직 전 1년 동안 생긴 연차를 돈으로 받은 연차수당.</p>
<p><b>빠지는 것:</b> 경조사비처럼 은혜적으로 준 돈, 실비 변상 성격의 출장비, 일시적인 포상금.</p>
<p>최근 3개월 동안 육아휴직, 산재 휴업, 수습 기간처럼 평소보다 급여가 적은 기간이 있었다면 그 기간과 임금을 빼고 계산하도록 정해져 있어요. 이런 경우 계산기 결과보다 실제 퇴직금이 많을 수 있어요.</p>
<h2>퇴직 전에 챙길 것</h2>
<p><b>퇴사일 정하기.</b> 퇴직금은 마지막 근무일 다음 날을 퇴사일로 계산해요. 1년에서 하루라도 모자라면 퇴직금이 없으니, 1년 근무 직전이라면 날짜를 꼭 확인하세요.</p>
<p><b>퇴직연금 가입 여부.</b> 회사가 확정기여형(DC) 퇴직연금에 가입돼 있다면 이 계산 방식이 아니라 회사가 매년 넣은 부담금과 운용 수익이 퇴직급여가 돼요. 확정급여형(DB)은 이 계산 방식과 같아요.</p>
<p><b>지급 기한.</b> 퇴사 후 14일 안에 받아야 하고, 늦으면 연 20% 지연이자가 붙어요. 퇴직금은 개인형 퇴직연금(IRP) 계좌로 받는 것이 원칙이고, 바로 찾으면 퇴직소득세를 내요.</p>''',
"hourly/":'''<h2>2027년 최저시급 10,700원 기준 (2027년 1월 1일부터)</h2>
<table><tr><td>주 15시간</td><td>주휴 3시간 → 월 약 837,000원</td></tr><tr><td>주 20시간</td><td>주휴 4시간 → 월 약 1,116,000원</td></tr><tr><td>주 30시간</td><td>주휴 6시간 → 월 약 1,673,000원</td></tr><tr><td>주 40시간</td><td>209시간 → 월 2,236,300원</td></tr></table>
<p>2027년 최저시급은 10,700원으로 2026년보다 380원(3.7%) 올라요. 위 계산기의 시급 칸은 2027년 1월 1일부터 10,700원으로 바뀌고, 그 전에는 직접 10,700을 넣으면 돼요. 알바 급여를 엑셀로 관리한다면 <a href="/payroll-template/">급여대장 무료 양식(2027 반영)</a>을 받아 쓰세요.</p>
<h2>근무시간별 월 환산 예시 (2026년 최저시급 10,320원)</h2>
<table><tr><td>주 15시간</td><td>(15 + 3) × 4.345 ≒ 78.2시간 → 월 약 807,000원</td></tr><tr><td>주 20시간</td><td>(20 + 4) × 4.345 ≒ 104.3시간 → 월 약 1,076,000원</td></tr><tr><td>주 30시간</td><td>(30 + 6) × 4.345 ≒ 156.4시간 → 월 약 1,614,000원</td></tr><tr><td>주 40시간</td><td>209시간 → 월 2,156,880원</td></tr></table>
<p>금액에는 주휴수당이 들어가 있어요. 주 15시간 미만이면 주휴시간이 없어서 일한 시간만큼만 계산돼요.</p>
<h2>월급이 최저임금을 넘는지 확인하는 법</h2>
<p>월급을 월 소정근로시간(주 40시간이면 209시간)으로 나눈 값이 최저시급 이상이어야 해요. 이때 월급에는 기본급과 매달 고정으로 나오는 수당이 들어가고, 연장·야간·휴일 근로수당은 빠져요. 2024년부터는 매달 주는 정기 상여금과 식대·교통비 같은 복리후생비도 전액 최저임금 계산에 들어가요.</p>
<p>예를 들어 기본급 200만 원에 식대 20만 원을 받는 주 40시간 근로자는 220만 원 ÷ 209시간 ≒ 10,526원이라 2026년 최저시급(10,320원)은 넘지만 2027년 최저시급(10,700원)에는 못 미쳐요. 식대 없이 기본급 200만 원만 받는다면 시간당 약 9,569원이라 미달이에요.</p>
<h2>연장근로가 있을 때</h2>
<p>5인 이상 사업장에서 하루 8시간이나 주 40시간을 넘겨 일하면 넘은 시간에 통상시급의 50%를 더 줘야 해요. 오후 10시부터 오전 6시 사이 야간근로도 50% 가산이에요. 이 변환기는 소정근로시간 기준이라 연장·야간 수당은 따로 더해야 해요.</p>''',
"annual-leave/":'''<h2>근속연수별 연차 일수 한눈에 보기</h2>
<table><tr><td>입사 1년 미만</td><td>1개월 개근마다 1일, 최대 11일</td></tr><tr><td>1년 · 2년</td><td>15일</td></tr><tr><td>3년 · 4년</td><td>16일</td></tr><tr><td>5년 · 6년</td><td>17일</td></tr><tr><td>11년</td><td>20일</td></tr><tr><td>21년 이상</td><td>25일 (상한)</td></tr></table>
<p>입사 1년이 되는 날 15일이 한꺼번에 생기고, 그 전 1년 동안 생긴 최대 11일은 입사일로부터 1년 안에 써야 해요. 그래서 입사 첫 2년 동안 쓸 수 있는 연차는 최대 26일이에요.</p>
<h2>80% 출근 조건</h2>
<p>1년 이상 근로자가 15일을 받으려면 지난 1년 소정근로일의 80% 이상 출근해야 해요. 업무상 부상으로 쉰 기간, 출산전후휴가, 육아휴직 기간은 출근한 것으로 봐요. 80% 미만이면 개근한 달마다 1일씩만 생겨요.</p>
<h2>남은 연차는 어떻게 되나요?</h2>
<p>연차는 생긴 날로부터 1년 안에 쓰지 않으면 없어지지만, 회사 사정이나 회사가 쓰게 하지 않아서 못 쓴 연차는 연차수당(1일 통상임금 × 남은 일수)으로 받을 수 있어요. 다만 회사가 법에 정한 사용 촉진 절차(남은 일수 서면 통보와 사용 시기 지정 요청)를 거쳤는데도 쓰지 않았다면 수당이 없어요.</p>
<p>퇴사할 때 남은 연차는 수당으로 정산받아요. 퇴사 직전 1년 동안 생긴 연차수당은 퇴직금 평균임금에도 들어가요.</p>
<h2>회계연도 기준 회사라면</h2>
<p>많은 회사가 관리 편의상 1월 1일에 전 직원 연차를 한꺼번에 줘요. 중간에 입사한 해에는 근무한 기간만큼 비례해서 주는 방식이 흔해요. 회계연도 기준은 허용되지만, 퇴사할 때 입사일 기준으로 다시 계산해 더 적게 받았다면 그 차이를 받아야 해요. 이 계산기는 입사일 기준 일수를 보여 주니 비교용으로 써 보세요.</p>''',
"vat/":'''<h2>계산 예시</h2>
<table><tr><td>합계 110,000원 (VAT 포함)</td><td>공급가액 100,000원 + 부가세 10,000원</td></tr><tr><td>합계 55,000원</td><td>공급가액 50,000원 + 부가세 5,000원</td></tr><tr><td>합계 1,234,567원</td><td>공급가액 1,122,333원 + 부가세 112,234원</td></tr><tr><td>공급가액 3,000,000원 (VAT 별도)</td><td>부가세 300,000원 → 합계 3,300,000원</td></tr></table>
<p>합계가 11로 딱 나누어떨어지지 않으면 공급가액을 원 단위에서 내리고 나머지를 부가세로 잡아요. 세금계산서 실무에서 가장 흔한 처리 방식이에요.</p>
<h2>세금계산서·영수증 쓸 때 주의할 점</h2>
<p><b>견적서와 계약서에 'VAT 별도'인지 'VAT 포함'인지 꼭 적으세요.</b> 1,000만 원짜리 일을 'VAT 별도'로 생각하고 계약했는데 상대가 포함 금액으로 이해하면 90만 원 넘게 차이가 나요.</p>
<p><b>프리랜서 3.3%와는 다른 세금이에요.</b> 사업자등록이 없는 프리랜서가 받는 돈에서 떼는 3.3%는 소득세(3%)와 지방소득세(0.3%)예요. 부가세는 사업자가 물건이나 서비스를 팔 때 받아서 나라에 대신 내는 세금이에요.</p>
<p><b>면세 품목은 부가세가 없어요.</b> 가공하지 않은 농·축·수산물, 의료보건 용역, 교육 용역, 도서 등은 면세라 이 계산이 적용되지 않아요.</p>
<h2>부가세 신고 일정</h2>
<p>개인 일반과세자는 1년에 두 번, 1월(직전 7~12월분)과 7월(1~6월분) 25일까지 신고·납부해요. 내야 할 세금은 '판매할 때 받은 부가세 − 살 때 낸 부가세'라서, 사업용 지출의 세금계산서와 카드 영수증을 잘 모아 두면 세금이 줄어요.</p>''',
"loan/":'''<h2>1억 원, 연 4.5%, 30년 대출 비교</h2>
<table><tr><td>원리금균등</td><td>매달 약 507,000원 · 총이자 약 8,240만 원</td></tr><tr><td>원금균등</td><td>첫 달 약 653,000원에서 매달 줄어듦 · 총이자 약 6,770만 원</td></tr><tr><td>만기일시</td><td>매달 이자 375,000원 · 마지막에 원금 1억 원 · 총이자 1억 3,500만 원</td></tr></table>
<p>같은 돈을 빌려도 갚는 방식에 따라 총이자가 7천만 원 가까이 차이 나요. 원금을 빨리 줄일수록 이자가 줄어든다는 원리만 기억하면 돼요.</p>
<h2>어떤 방식을 고를까요?</h2>
<p><b>원리금균등</b>은 매달 내는 돈이 같아서 생활비 계획을 세우기 쉬워요. 주택담보대출에서 가장 흔한 방식이에요.</p>
<p><b>원금균등</b>은 초반 부담이 크지만 총이자가 가장 적어요. 지금 소득에 여유가 있고 앞으로 지출이 늘 예정이라면 유리해요.</p>
<p><b>만기일시</b>는 신용대출이나 전세자금대출에 많아요. 월 부담이 가장 적지만 만기에 원금을 한 번에 마련해야 하니, 만기 연장 조건과 금리 변동 위험을 꼭 확인하세요.</p>
<h2>이자를 줄이는 방법</h2>
<p>중도상환은 남은 원금을 줄여 이후 이자를 모두 줄여 줘요. 대출 후 3년이 지나면 중도상환수수료가 없는 상품이 많으니 계약서를 확인하세요. 금리인하요구권도 있어요. 취업, 승진, 연봉 인상, 신용점수 상승처럼 신용 상태가 좋아졌다면 은행에 금리를 내려 달라고 요청할 수 있고, 은행은 10영업일 안에 결과를 알려 줘야 해요.</p>''',
"savings/":'''<h2>월 50만 원, 연 3.5%, 12개월 적금 예시</h2>
<table><tr><td>원금</td><td>6,000,000원</td></tr><tr><td>세전 이자 (단리)</td><td>500,000 × 3.5% × (12×13÷2) ÷ 12 ≒ 113,750원</td></tr><tr><td>이자 세금 15.4%</td><td>17,510원</td></tr><tr><td><b>만기 수령액</b></td><td><b>약 6,096,240원</b></td></tr></table>
<p>연 3.5%라고 해서 600만 원의 3.5%인 21만 원이 나오지 않아요. 첫 달에 넣은 돈은 12개월, 마지막 달에 넣은 돈은 1개월만 이자가 붙기 때문에 실제 이자는 그 절반 정도예요.</p>
<h2>예금과 적금, 뭐가 나을까요?</h2>
<p>목돈이 이미 있다면 같은 금리에서는 예금이 이자를 더 많이 줘요. 600만 원을 연 3.5% 1년 예금에 넣으면 세전 이자는 21만 원이에요. 적금은 목돈이 없을 때 매달 돈을 모으는 습관을 만드는 상품이라, 금리 숫자만 보고 비교하면 안 돼요.</p>
<h2>우대금리 확인하기</h2>
<p>광고하는 최고 금리는 보통 급여이체, 카드 사용, 자동이체, 마케팅 동의 같은 조건을 모두 채웠을 때의 금리예요. 기본금리와 우대 조건을 따로 확인하고, 내가 실제로 채울 수 있는 금리를 계산기에 넣어 보세요. 월 납입 한도가 작은 고금리 적금은 금리가 높아도 받는 이자 금액이 작을 수 있어요.</p>
<h2>세금을 줄이는 방법</h2>
<p>일반 이자에는 15.4%가 붙지만 조합 예탁금(1.4%), 비과세종합저축(대상자만), ISA 계좌처럼 세금이 적거나 없는 상품도 있어요. 조건에 맞는지 은행에 확인해 보세요.</p>''',
"rent-convert/":'''<h2>계산 예시</h2>
<table><tr><td>보증금 5,000만 원을 월세로 (전환율 4.5%)</td><td>5,000만 원 × 4.5% ÷ 12 = 월 187,500원</td></tr><tr><td>보증금 1억 원을 월세로 (전환율 5%)</td><td>월 약 416,700원</td></tr><tr><td>월세 30만 원을 보증금으로 (전환율 4.5%)</td><td>30만 원 × 12 ÷ 4.5% = 8,000만 원</td></tr></table>
<h2>전환율 상한이 적용되는 경우</h2>
<p>주택임대차보호법의 전환율 상한(기준금리 + 2%)은 <b>계약 기간 중이거나 계약을 갱신하면서</b> 보증금 일부를 월세로 바꿀 때 적용돼요. 새로 계약할 때는 집주인과 세입자가 자유롭게 정할 수 있어요. 상한을 넘는 월세를 냈다면 넘은 부분은 돌려 달라고 할 수 있어요.</p>
<p>상가는 상가건물 임대차보호법에 따라 상한이 따로 있어요. 이 계산기는 주택 기준 설명이에요.</p>
<h2>전세와 월세, 어느 쪽이 나을까요?</h2>
<p>보증금을 맡기는 대신 그 돈을 다른 곳에 두면 얼마를 벌 수 있는지와 비교하면 돼요. 예를 들어 전환율이 4.5%인데 내 돈을 예금에 넣으면 세후 3% 정도라면, 보증금을 늘리고 월세를 줄이는 쪽이 이득이에요. 반대로 대출을 받아 보증금을 올려야 한다면 대출 금리와 전환율을 비교하세요.</p>
<p>보증금을 늘릴 때는 돌려받지 못할 위험도 함께 커져요. 등기부등본의 선순위 채권, 전세보증금 반환보증 가입 가능 여부, 확정일자를 꼭 확인하세요.</p>''',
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
    body=body+GUIDE.get(path,"")+promohtml(path)+faqhtml(path)
    canon=SITE+"/"+path
    html=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="naver-site-verification" content="cc3195177d9e8e3849e6598fbd73c68293322747" />
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canon}"><meta property="og:type" content="website">
<link rel="stylesheet" href="/assets/style.css?v=2027b">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5831081788127310" crossorigin="anonymous"></script></head><body>
<header><a href="/">바로툴</a><span>바로 쓰는 무료 계산기</span></header>
<main>{body}</main>
<footer>계산 결과는 참고용 추정치이며 법적 효력이 없습니다. 정확한 금액은 회사 급여 담당자, 국세청·고용노동부 안내를 확인하세요. 2026·2027년 기준.<br><a href="/about/">소개</a> · <a href="/privacy/">개인정보처리방침</a> · <a href="/contact/">문의</a> · © 바로툴</footer>
<script src="/assets/calc.js?v=2027a"></script><script src="/assets/motion.js?v=1"></script><script>const W=n=>(Math.round(n)||0).toLocaleString('ko-KR')+'원';const V=id=>+document.getElementById(id).value.replace(/[^0-9.]/g,'');{script}</script>
</body></html>'''
    p=pathlib.Path(path or ".")/"index.html"; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(html,encoding="utf-8")

page("", "바로툴 - 지금 현장 검색(실시간 인파·날씨·대기줄) · 월급 실수령액 계산기",
 "지금 가도 될까? 강남역·에버랜드·오사카 어디든 실시간 인파, 날씨, 대기줄, 버스·지하철 도착을 한눈에. 2027년 월급 실수령액·주휴수당·퇴직금 계산기도 회원가입 없이 무료.",
 '''<h1>지금 현장 검색과 무료 계산기</h1><p class="sub">어디든 지금 상황을 바로 확인하고, 2027년 요율 기준 계산기도 회원가입 없이 쓰세요.</p>
<div class="list"><a href="/now/"><b>지금 현장 검색 <span style="font-size:12px;color:#c0392b">NEW</span></b>어디든 검색하면 지금 날씨·인파·줄·교통 상황을 한눈에</a>
<a href="/salary/"><b>월급 실수령액 계산기 2027</b>4대보험과 소득세를 빼고 실제 받는 돈</a>
<a href="/salary-table/"><b>2027 연봉 실수령액표 <span style="font-size:12px;color:#c0392b">NEW</span></b>연봉 2,700만 원부터 1억 5천까지 한눈에</a>
<a href="/payroll-template/"><b>급여대장 엑셀 양식 (무료)</b>2027 최저시급 10,700원, 주휴수당 자동 계산</a><a href="/excel-formula-errors/"><b>엑셀 수식 오류 해결법</b>#N/A, #VALUE!, #REF! 원인과 해결 수식</a><a href="/kindergarten-graduation/"><b>유치원 상장 이름과 문구 24개</b>졸업장 문구, 졸업 편지, 답사, 사회자 말 예시</a><a href="/juhyu/"><b>주휴수당 계산기 2027</b>알바·단시간 근로자 주휴수당과 월 환산액</a>
<a href="/severance/"><b>퇴직금 계산기</b>입사일·퇴사일과 최근 3개월 급여로 퇴직금 추정</a>
<a href="/hourly/"><b>시급 ↔ 월급 변환</b>주휴 포함 월 209시간 기준 환산</a>
<a href="/annual-leave/"><b>연차 계산기</b>입사일로 올해 연차 일수 확인</a>
<a href="/vat/"><b>부가세 계산기</b>공급가액과 부가세 10% 나누기·더하기</a>
<a href="/loan/"><b>대출 이자 계산기</b>원리금균등·원금균등·만기일시 비교</a>
<a href="/savings/"><b>적금 이자 계산기</b>세후 만기 수령액</a>
<a href="/rent-convert/"><b>전월세 전환 계산기</b>보증금↔월세 환산</a></div>
<h2>바로툴 계산기는 이렇게 달라요</h2><div class="card"><p><b>2027년 기준으로 갱신했어요.</b> 2027년 최저시급 10,700원, 국민연금 5%, 건강보험 3.595%(근로자 몫)처럼 해마다 바뀌는 숫자를 그해 고시에 맞춰 바꿔요.</p><p><b>계산식과 예시를 함께 보여 줘요.</b> 결과 숫자만 보여 주지 않고, 어떤 식으로 계산했는지와 실제 금액을 넣은 예시, 자주 틀리는 부분을 각 계산기 아래에 정리했어요. 예를 들어 월급 300만 원(식대 20만 원 비과세)이면 2027년 실수령액은 약 266만 원이고, 주 20시간 일하는 아르바이트의 주휴수당은 최저시급 기준 한 달 약 18만 6천 원이에요.</p><p><b>입력한 숫자는 저장하지 않아요.</b> 모든 계산은 브라우저 안에서만 이뤄져요.</p></div>''')

page("salary/", "월급 실수령액 계산기 2027·2026 - 4대보험·소득세 공제 후 금액 | 바로툴",
 "2027년 국민연금 5%, 건강보험 3.595%, 장기요양 13.90% 요율로 월급 실수령액을 계산합니다. 2026년과 비교, 연봉·월급 모두 가능.",
 '''<h1>월급 실수령액 계산기</h1><p class="sub">2027년과 2026년 4대보험 요율, 근로소득 간이세액표 기준으로 계산해요.</p>
<div class="card"><div class="row"><div><label>기준 연도</label><select id="yr"><option>2027</option><option>2026</option></select></div><div><label>급여 구분</label><select id="mode"><option value="m">월급</option><option value="y">연봉</option></select></div></div>
<label>금액 (원)</label><input id="amt" inputmode="numeric" value="3,000,000">
<div class="row"><div><label>비과세액 (월, 식대 등)</label><input id="nt" inputmode="numeric" value="200,000"></div>
<div><label>부양가족 수 (본인 포함)</label><select id="fam"><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option></select></div></div>
<button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><div>예상 월 실수령액</div><div class="big" id="net"></div><div id="mv"></div><table id="tb"></table>
<p class="note">소득세는 2026년 2월 27일 개정된 간이세액표(원천징수 100%) 기준이에요. 2027년에 표가 바뀌면 다시 맞춰요. 자녀 세액공제는 반영하지 않았어요.</p></div>
<h2>2027년 근로자 부담 요율</h2><table><tr><td></td><td>2027년</td><td>2026년</td></tr><tr><td>국민연금</td><td>5%</td><td>4.75%</td></tr><tr><td>건강보험</td><td>3.595%</td><td>3.595%</td></tr><tr><td>장기요양보험</td><td>건강보험료의 13.90%</td><td>건강보험료의 13.14%</td></tr><tr><td>고용보험</td><td>0.9% (인상안 미확정)</td><td>0.9%</td></tr></table>
<p class="note">국민연금 기준소득월액은 41만~659만 원(2027년 6월까지). 출처: <a href="https://www.mohw.go.kr/menu.es?mid=a10714060000" rel="noopener">보건복지부 연금개혁 안내</a>, <a href="https://www.korea.kr/news/policyNewsView.do?newsId=156780681" rel="noopener">2027년 건강보험료율</a>, <a href="https://www.korea.kr/news/policyNewsView.do?newsId=148974757" rel="noopener">2027년 장기요양보험료율</a></p>
<p>연봉별 금액을 한 번에 보려면 <a href="/salary-table/">2027 연봉 실수령액표</a>를 보세요.</p>
<h2>계산 방법</h2><p>과세 대상 급여(월급 − 비과세액)에 각 요율을 곱해 4대보험을 구하고, 근로소득공제·인적공제·연금보험료공제를 뺀 과세표준에 기본세율을 적용해 연간 소득세를 구한 뒤 12로 나눠요. 지방소득세는 소득세의 10%예요.</p>''',
 '''document.getElementById('yr').value=BT.currentYear();document.getElementById('amt').addEventListener('input',e=>{const v=e.target.value.replace(/[^0-9]/g,'');e.target.value=v?(+v).toLocaleString('ko-KR'):''});
function go(){let a=V('amt');if(document.getElementById('mode').value==='y')a=a/12;const r=BT.netPay({monthly:a,nonTaxable:V('nt'),family:+document.getElementById('fam').value,year:+document.getElementById('yr').value});
document.getElementById('net').textContent=W(r.net);const rows=[['국민연금',r.pension],['건강보험',r.health],['장기요양',r.ltc],['고용보험',r.employ],['소득세',r.tax],['지방소득세',r.local],['공제 합계',r.total]];
document.getElementById('tb').innerHTML=rows.map(([k,v])=>`<tr><td>${k}</td><td>${W(v)}</td></tr>`).join('');document.getElementById('out').hidden=false;
BM.takeAway(document.getElementById('mv'),document.getElementById('net'),[{label:'내 통장',value:r.net,color:'#0f5132'},{label:'국민연금',value:r.pension,color:'#e09f3e'},{label:'건강·장기요양',value:r.health+r.ltc,color:'#c8553d'},{label:'고용보험',value:r.employ,color:'#8a6fa8'},{label:'소득세·지방세',value:r.tax+r.local,color:'#4a7fa5'}],`한 달 209시간 일한다고 보면, 그중 약 ${Math.round(r.total/(r.net+r.total)*209)}시간 일한 값이 보험료와 세금으로 나가요.`);}''')

# 2027 연봉 실수령액표: 숫자는 assets/calc.js 로 계산(node 필요)해 정적 표로 넣고, 조건을 바꾸면 같은 함수로 다시 그린다
TABLE_JS='''const YS=[];for(let y=2700;y<=6000;y+=100)YS.push(y);for(let y=6500;y<=10000;y+=500)YS.push(y);for(let y=11000;y<=15000;y+=1000)YS.push(y);
const rowsOf=(B,nt,fam)=>YS.map(y=>{const m=y*1e4/12,a=B.netPay({monthly:m,nonTaxable:nt,family:fam,year:2027}),b=B.netPay({monthly:m,nonTaxable:nt,family:fam,year:2026});return{y,m,total:a.total,net:a.net,diff:Math.round(a.net)-Math.round(b.net),a}});
const N=n=>Math.round(n).toLocaleString('ko-KR');const rowHtml=r=>`<tr><td>${r.y>=10000?(r.y/10000+'').replace(/\\.(\\d)$/,'억 $1천').replace(/^(\\d+)$/,'$1억'):N(r.y)+'만'}</td><td>${N(r.total)}</td><td><b>${N(r.net)}</b></td><td>${N(r.diff)}</td></tr>`;'''
def node(expr):
    out=subprocess.run(["node","-e",f"const B=require('./assets/calc.js');{TABLE_JS}console.log(JSON.stringify({expr}))"],capture_output=True,text=True,check=True).stdout
    return json.loads(out)
TROWS=node("rowsOf(B,200000,1)"); THTML="".join(node("rowsOf(B,200000,1).map(rowHtml)"))
T={x["y"]:x for x in TROWS}
won=lambda n:f"{round(n):,}원"
page("salary-table/", "2027 연봉 실수령액표 - 2,700만 원부터 1억 5천까지 월급 | 바로툴",
 f"2027년 4대보험 요율로 계산한 연봉별 월 실수령액표. 연봉 4,000만 원은 월 {won(T[4000]['net'])}. 부양가족·비과세를 바꿔 보고 2026년과 비교하세요.",
 f'''<h1>2027 연봉 실수령액표</h1><p class="sub">2027년 요율로 계산한 연봉별 월 실수령액이에요. 처음 표는 부양가족 본인 1명, 식대 월 20만 원 비과세 기준이에요.</p>
<div class="card"><div class="row"><div><label for="fam">가족 수 (본인 포함)</label><select id="fam"><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option></select></div><div><label for="nt">비과세액 (월)</label><select id="nt"><option value="200000">20만 원</option><option value="0">없음</option><option value="400000">40만 원</option></select></div></div><p class="note">조건을 바꾸면 아래 표가 바로 바뀌어요.</p></div>
<div class="card"><table class="pay"><thead><tr><th>연봉</th><th>월 공제액</th><th>월 실수령액</th><th>2026 대비</th></tr></thead><tbody id="tb">{THTML}</tbody></table>
<p class="note">단위: 원. 연봉을 12로 나눈 월급 기준이고 퇴직금·상여금은 넣지 않았어요. 자녀 세액공제는 반영하지 않았어요.</p></div>
<h2>연봉 4,000만 원이면 무엇이 빠지나요?</h2><table><tr><td>월급 (세전)</td><td>{won(T[4000]["m"])}</td></tr><tr><td>국민연금 (5%)</td><td>{won(T[4000]["a"]["pension"])}</td></tr><tr><td>건강보험 (3.595%)</td><td>{won(T[4000]["a"]["health"])}</td></tr><tr><td>장기요양보험</td><td>{won(T[4000]["a"]["ltc"])}</td></tr><tr><td>고용보험 (0.9%)</td><td>{won(T[4000]["a"]["employ"])}</td></tr><tr><td>소득세 + 지방소득세</td><td>{won(T[4000]["a"]["tax"]+T[4000]["a"]["local"])}</td></tr><tr><td><b>월 실수령액</b></td><td><b>{won(T[4000]["net"])}</b></td></tr></table>
<h2>2027년에 실수령액이 줄어드는 이유</h2><p>연봉이 그대로라면 2027년 실수령액은 2026년보다 조금 적어요. 국민연금 근로자 몫이 4.75%에서 5%로, 장기요양보험료가 건강보험료의 13.14%에서 13.90%로 오르기 때문이에요. 건강보험료율은 3.595%로 같아요. 연봉 4,000만 원이면 한 달에 {won(-T[4000]["diff"])}, 연봉 6,000만 원이면 {won(-T[6000]["diff"])} 줄어요.</p>
<p>국민연금은 월 659만 원까지만 매겨서, 그보다 많이 받으면 연금 공제액은 더 늘지 않아요. 이 상한은 2027년 6월까지이고 7월부터 적용할 금액은 아직 고시되지 않았어요.</p>
<h2>표를 볼 때 주의할 점</h2><p><b>퇴직금 포함 연봉인지 확인하세요.</b> 계약서의 연봉에 퇴직금이 들어 있다면 12가 아니라 13으로 나눈 금액이 월급이에요. 이때는 표보다 적게 받아요.</p>
<p><b>상여금을 따로 주는 회사</b>는 상여금이 나오는 달과 안 나오는 달의 실수령액이 달라요. 정확한 금액은 <a href="/salary/">월급 실수령액 계산기</a>에 그달 월급을 넣어 확인하세요.</p>
<p><b>아직 바뀔 수 있는 값이 있어요.</b> 고용보험은 근로자 몫을 1.0%로 올리는 정부안이 나왔지만 2026년 12월 22일 기준으로 확정되지 않아 현행 0.9%로 계산했어요. 소득세는 2026년 2월 27일 개정된 간이세액표(원천징수 100%) 기준이에요.</p>
<p>함께 쓰면 좋은 계산기: <a href="/salary/">월급 실수령액</a> · <a href="/hourly/">시급·월급 변환</a> · <a href="/severance/">퇴직금</a></p>
<p class="note">출처: <a href="https://www.mohw.go.kr/menu.es?mid=a10714060000" rel="noopener">보건복지부 연금개혁 안내</a>, <a href="https://www.korea.kr/news/policyNewsView.do?newsId=156780681" rel="noopener">2027년 건강보험료율</a>, <a href="https://www.korea.kr/news/policyNewsView.do?newsId=148974757" rel="noopener">2027년 장기요양보험료율</a>, 소득세법 시행령 별표 2</p>''',
 TABLE_JS+'''const go=()=>{document.getElementById('tb').innerHTML=rowsOf(BT,+document.getElementById('nt').value,+document.getElementById('fam').value).map(rowHtml).join('')};document.getElementById('fam').onchange=go;document.getElementById('nt').onchange=go;''')

page("juhyu/", "주휴수당 계산기 2026·2027 - 2027 최저시급 10,700원 | 바로툴",
 "주 15시간 이상 일하면 받는 주휴수당을 계산합니다. 2027년 최저시급 10,700원, 2026년 10,320원 기준 월 환산액까지.",
 '''<h1>주휴수당 계산기</h1><p class="sub">1주 소정근로시간이 15시간 이상이면 주휴수당을 받아요.</p>
<div class="card"><div class="row"><div><label>시급 (원)</label><input id="hw" inputmode="numeric" value="10320"></div><div><label>1주 근무시간</label><input id="wh" inputmode="decimal" value="20"></div></div>
<button onclick="go()">계산하기</button></div><div class="card" id="out" hidden><div>1주 주휴수당</div><div class="big" id="r1"></div><div id="mv"></div><table id="tb"></table></div>
<h2>계산 방법</h2><p>주휴수당 = (1주 근무시간 ÷ 40) × 8 × 시급. 주 40시간 이상이면 8시간분으로 고정돼요. 최저시급은 2027년 10,700원, 2026년 10,320원이에요. 출처: <a href="https://www.moel.go.kr/news/enews/report/enewsView.do?news_seq=19744" rel="noopener">고용노동부 2027년 최저임금 고시</a></p>''',
 '''document.getElementById('hw').value=BT.RATES[BT.currentYear()].minWage;function go(){const r=BT.juhyu({hourly:V('hw'),weeklyHours:V('wh')});const o=document.getElementById('out');o.hidden=false;
if(!r.eligible){document.getElementById('r1').textContent='대상 아님';document.getElementById('tb').innerHTML='<tr><td>주 15시간 미만은 주휴수당이 없어요.</td><td></td></tr>';document.getElementById('mv').innerHTML='';return}
document.getElementById('r1').textContent=W(r.pay);document.getElementById('tb').innerHTML=`<tr><td>주휴 인정 시간</td><td>${r.hours.toFixed(1)}시간</td></tr><tr><td>월 환산 주휴수당</td><td>${W(r.monthly)}</td></tr><tr><td>주휴 포함 월 예상 급여</td><td>${W(V('hw')*V('wh')*365/7/12+r.monthly)}</td></tr>`;
BM.count(document.getElementById('r1'));BM.stack(document.getElementById('mv'),[{label:'일한 시간',value:V('wh'),color:'#0f5132'},{label:'쉬어도 받는 시간',value:r.hours,color:'#e09f3e'}],h=>(+h.toFixed(1))+'시간',`${V('wh')}시간 일하고 ${+(V('wh')+r.hours).toFixed(1)}시간분을 받는 셈이에요.`)}''')

page("severance/", "퇴직금 계산기 2027 - 평균임금으로 바로 계산 | 바로툴",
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
document.getElementById('r1').textContent=W(r.pay);document.getElementById('tb').innerHTML=`<tr><td>재직일수</td><td>${r.days.toLocaleString()}일</td></tr><tr><td>1일 평균임금</td><td>${W(r.avgDaily)}</td></tr>`;BM.count(document.getElementById('r1'))}''')


page("vat/", "부가세 계산기 - 공급가액·부가세 10% 바로 계산 | 바로툴",
 "합계금액에서 공급가액과 부가세를 나누거나, 공급가액에 부가세 10%를 더해 계산합니다.",
 '''<h1>부가세 계산기</h1><p class="sub">부가가치세 10% 기준으로 계산해요.</p>
<div class="card"><label>계산 방식</label><select id="md"><option value="t">합계금액에서 나누기 (VAT 포함 금액 입력)</option><option value="s">공급가액에 더하기 (VAT 별도 금액 입력)</option></select>
<label>금액 (원)</label><input id="a" inputmode="numeric" value="110000"><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><table id="tb"></table></div>
<h2>계산 방법</h2><p>공급가액 = 합계금액 ÷ 1.1 (원 단위 내림 후 나머지를 부가세로), 부가세 = 공급가액 × 10%.</p>''',
 '''function go(){const a=V('a');let s,v;if(document.getElementById('md').value==='t'){s=Math.floor(a*10/11);v=a-s}else{s=a;v=Math.floor(a/10)}
document.getElementById('tb').innerHTML=`<tr><td>공급가액</td><td>${W(s)}</td></tr><tr><td>부가세</td><td>${W(v)}</td></tr><tr><td>합계</td><td>${W(s+v)}</td></tr>`;document.getElementById('out').hidden=false}''')

page("annual-leave/", "연차 계산기 2027 - 입사일로 연차휴가 일수 계산 | 바로툴",
 "입사일과 기준일로 근로기준법상 연차휴가 발생 일수를 계산합니다. 1년 미만 월차, 3년 이상 가산 연차 포함.",
 '''<h1>연차 계산기</h1><p class="sub">근로기준법 제60조 기준(입사일 기준)으로 계산해요. 5인 이상 사업장에 적용돼요.</p>
<div class="card"><div class="row"><div><label>입사일</label><input type="date" id="s" value="2023-03-02"></div><div><label>기준일</label><input type="date" id="e"></div></div><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><div>올해 발생 연차</div><div class="big" id="r1"></div><table id="tb"></table></div>
<h2>계산 방법</h2><p>1년 미만은 1개월 개근마다 1일(최대 11일). 1년 이상 80% 이상 출근 시 15일, 3년차부터 2년마다 1일씩 늘어 최대 25일이에요.</p>''',
 '''document.getElementById('e').valueAsDate=new Date();
function go(){const s=new Date(document.getElementById('s').value),e=new Date(document.getElementById('e').value);let m=(e.getFullYear()-s.getFullYear())*12+e.getMonth()-s.getMonth();if(e.getDate()<s.getDate())m--;const y=Math.floor(m/12);let d,info;
if(y<1){d=Math.min(Math.max(m,0),11);info='1년 미만 월 단위 연차'}else{d=Math.min(15+Math.floor((y-1)/2),25);info='근속 '+y+'년차 이상 연차'}
document.getElementById('r1').textContent=d+'일';document.getElementById('tb').innerHTML=`<tr><td>근속 개월</td><td>${m}개월</td></tr><tr><td>구분</td><td>${info}</td></tr>`;document.getElementById('out').hidden=false;BM.count(document.getElementById('r1'))}''')

page("hourly/", "시급 월급 변환 계산기 2026·2027 - 2027 최저월급 2,236,300원 | 바로툴",
 "시급을 주휴수당 포함 월급으로, 월급을 시급으로 바꿔 계산합니다. 2027년 최저시급 10,700원, 주 40시간이면 월 209시간 기준.",
 '''<h1>시급 ↔ 월급 변환 계산기</h1><p class="sub">주휴시간을 포함한 월 소정근로시간으로 환산해요. 2027년 최저시급 10,700원이면 주 40시간 기준 월 2,236,300원(2026년 10,320원은 2,156,880원)이에요.</p>
<div class="card"><label>변환 방향</label><select id="md"><option value="h">시급 → 월급</option><option value="m">월급 → 시급</option></select>
<div class="row"><div><label>금액 (원)</label><input id="a" inputmode="numeric" value="10320"></div><div><label>1주 근무시간</label><input id="wh" inputmode="decimal" value="40"></div></div><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><div id="lb"></div><div class="big" id="r1"></div><table id="tb"></table></div>
<h2>계산 방법</h2><p>월 소정근로시간 = (1주 근무시간 + 주휴시간) × 365 ÷ 7 ÷ 12. 주 40시간이면 (40+8)×4.345 ≒ 209시간이에요.</p>''',
 '''document.getElementById('a').value=BT.RATES[BT.currentYear()].minWage;function go(){const w=V('wh');const jh=w>=15?Math.min(w,40)/40*8:0;const mh=Math.round((w+jh)*365/7/12*10)/10;const mhr=w>=40?209:mh;const a=V('a');const isH=document.getElementById('md').value==='h';
const r=isH?a*mhr:a/mhr;document.getElementById('lb').textContent=isH?'월 환산 급여':'환산 시급';document.getElementById('r1').textContent=W(r);
document.getElementById('tb').innerHTML=`<tr><td>월 소정근로시간</td><td>${mhr}시간</td></tr><tr><td>주휴시간(주)</td><td>${jh.toFixed(1)}시간</td></tr>`+(isH?'':[2026,2027].filter(y=>y>=BT.currentYear()&&Math.round(r)<BT.RATES[y].minWage).map(y=>`<tr><td>⚠️ ${y}년 최저시급(${W(BT.RATES[y].minWage)}) 미달</td><td></td></tr>`).join(''));document.getElementById('out').hidden=false;BM.count(document.getElementById('r1'))}''')

page("loan/", "대출 이자 계산기 - 원리금균등·원금균등·만기일시 비교 | 바로툴",
 "대출금, 금리, 기간을 넣으면 상환 방식별 월 상환액과 총이자를 비교해 줍니다.",
 '''<h1>대출 이자 계산기</h1><p class="sub">상환 방식 3가지의 월 상환액과 총이자를 한 번에 비교해요.</p>
<div class="card"><label>대출금 (원)</label><input id="p" inputmode="numeric" value="100000000"><div class="row"><div><label>연 금리 (%)</label><input id="r" inputmode="decimal" value="4.5"></div><div><label>기간 (개월)</label><input id="n" inputmode="numeric" value="360"></div></div><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><div id="mv"></div><table id="tb"></table></div>
<h2>상환 방식 차이</h2><p><b>원리금균등</b>은 매달 같은 금액을 내고, <b>원금균등</b>은 원금을 똑같이 나눠 갚아 처음엔 많이 내고 점점 줄어요. <b>만기일시</b>는 이자만 내다가 마지막에 원금을 한 번에 갚아요. 총이자는 원금균등이 가장 적고 만기일시가 가장 많아요.</p>''',
 '''function go(){const P=V('p'),i=V('r')/100/12,n=V('n');const a=i?P*i/(1-Math.pow(1+i,-n)):P/n;const t1=a*n-P;const first2=P/n+P*i,t2=P*i*(n+1)/2;const t3=P*i*n;
document.getElementById('tb').innerHTML=`<tr><td><b>원리금균등</b> 월 상환액</td><td>${W(a)}</td></tr><tr><td>총이자</td><td>${W(t1)}</td></tr><tr><td><b>원금균등</b> 첫 달 상환액</td><td>${W(first2)}</td></tr><tr><td>총이자</td><td>${W(t2)}</td></tr><tr><td><b>만기일시</b> 월 이자</td><td>${W(P*i)}</td></tr><tr><td>총이자</td><td>${W(t3)}</td></tr>`;document.getElementById('out').hidden=false;
BM.race(document.getElementById('mv'),'갚는 동안 내는 총이자',[{label:'원금균등',value:t2,color:'#0f5132'},{label:'원리금균등',value:t1,color:'#e09f3e'},{label:'만기일시',value:t3,color:'#c8553d'}],`같은 돈을 빌려도 갚는 방식에 따라 이자가 최대 ${W(t3-t2)} 차이 나요.`)}''')

page("savings/", "적금 이자 계산기 - 세후 수령액(15.4% 과세) | 바로툴",
 "월 납입액, 금리, 기간으로 적금 만기 세후 수령액을 계산합니다. 단리·월복리, 일반과세 15.4%와 비과세 비교.",
 '''<h1>적금 이자 계산기</h1><p class="sub">매달 같은 금액을 넣는 정기적금 기준이에요.</p>
<div class="card"><label>월 납입액 (원)</label><input id="m" inputmode="numeric" value="500000"><div class="row"><div><label>연 금리 (%)</label><input id="r" inputmode="decimal" value="3.5"></div><div><label>기간 (개월)</label><input id="n" inputmode="numeric" value="12"></div></div>
<div class="row"><div><label>이자 방식</label><select id="k"><option value="s">단리</option><option value="c">월복리</option></select></div><div><label>과세</label><select id="t"><option value="0.154">일반과세 15.4%</option><option value="0.014">세금우대 1.4%</option><option value="0">비과세</option></select></div></div><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><div>만기 세후 수령액</div><div class="big" id="r1"></div><div id="mv"></div><table id="tb"></table></div>
<h2>계산 방법</h2><p>단리 적금 이자 = 월 납입액 × 연 금리 × n(n+1)/2 ÷ 12. 월복리는 매달 이자가 원금에 붙어요. 이자소득세는 일반과세 기준 15.4%(소득세 14% + 지방소득세 1.4%)예요.</p>''',
 '''function go(){const m=V('m'),r=V('r')/100,n=V('n'),tx=+document.getElementById('t').value;let it;if(document.getElementById('k').value==='s'){it=m*r*n*(n+1)/2/12}else{const i=r/12;let b=0;for(let k=0;k<n;k++)b=(b+m)*(1+i);it=b-m*n}
const tax=Math.floor(it*tx/10)*10;document.getElementById('r1').textContent=W(m*n+it-tax);document.getElementById('tb').innerHTML=`<tr><td>원금</td><td>${W(m*n)}</td></tr><tr><td>세전 이자</td><td>${W(it)}</td></tr><tr><td>이자 세금</td><td>${W(tax)}</td></tr>`;document.getElementById('out').hidden=false;
BM.count(document.getElementById('r1'));BM.stack(document.getElementById('mv'),[{label:'내가 넣은 돈',value:m*n,color:'#0f5132'},{label:'세금 뗀 이자',value:it-tax,color:'#e09f3e'}],W,`이자는 한 달 납입액의 약 ${((it-tax)/m).toFixed(1)}배예요.`)}''')

page("rent-convert/", "전월세 전환 계산기 - 보증금↔월세 환산 | 바로툴",
 "전세 보증금을 월세로, 월세를 보증금으로 바꿔 계산합니다. 전환율을 직접 넣어 비교하세요.",
 '''<h1>전월세 전환 계산기</h1><p class="sub">보증금 일부를 월세로 돌리거나, 월세를 보증금으로 바꿀 때 써요.</p>
<div class="card"><label>변환 방향</label><select id="md"><option value="a">보증금 → 월세</option><option value="b">월세 → 보증금</option></select><label id="la">월세로 돌릴 보증금 (원)</label><input id="a" inputmode="numeric" value="50000000">
<label>전환율 (연 %)</label><input id="r" inputmode="decimal" value="4.5"><p class="note">주택임대차보호법상 전환율 상한은 "한국은행 기준금리 + 2%"예요. 계약 시점의 기준금리를 확인해 넣어 주세요.</p><button onclick="go()">계산하기</button></div>
<div class="card" id="out" hidden><div id="lb"></div><div class="big" id="r1"></div></div>
<h2>계산 방법</h2><p>월세 = 전환할 보증금 × 전환율 ÷ 12. 보증금 = 월세 × 12 ÷ 전환율.</p>''',
 '''document.getElementById('md').onchange=e=>{document.getElementById('la').textContent=e.target.value==='a'?'월세로 돌릴 보증금 (원)':'보증금으로 바꿀 월세 (원)'};
function go(){const a=V('a'),r=V('r')/100;const isA=document.getElementById('md').value==='a';document.getElementById('lb').textContent=isA?'늘어나는 월세':'늘어나는 보증금';document.getElementById('r1').textContent=W(isA?a*r/12:a*12/r);document.getElementById('out').hidden=false;BM.count(document.getElementById('r1'))}''')

page("about/", "바로툴 소개 | 바로툴", "바로툴은 회원가입 없이 바로 쓰는 무료 생활·업무 계산기 사이트입니다.",
 '''<h1>바로툴 소개</h1><div class="card"><p>바로툴은 월급, 알바비, 퇴직금, 연차, 세금처럼 자주 헷갈리는 숫자를 회원가입 없이 바로 계산할 수 있게 만든 무료 계산기 사이트예요.</p>
<p>모든 계산은 여러분의 브라우저 안에서만 이뤄지고, 입력한 금액은 서버로 전송되거나 저장되지 않아요.</p>
<h2>계산 기준과 출처</h2><p>4대보험 요율은 국민연금공단·국민건강보험공단·고용노동부 고시를, 소득세는 국세청 근로소득 간이세액표 산출 방식을, 주휴수당·연차·퇴직금은 근로기준법과 근로자퇴직급여 보장법을 기준으로 해요. 각 계산기 아래에는 계산식과 실제 숫자를 넣은 예시, 자주 틀리는 부분을 함께 적어 두었어요.</p>
<h2>이런 분들을 위해 만들었어요</h2><p>첫 월급 명세서를 보고 공제액이 왜 이렇게 많은지 궁금한 직장인, 알바비에 주휴수당이 들어갔는지 확인하고 싶은 아르바이트생, 직원 급여를 직접 계산하는 작은 가게 사장님, 대출·적금 상품을 비교하는 분들이 숫자 하나 때문에 여러 사이트를 돌아다니지 않도록 한곳에 모았어요.</p>
<p>요율과 기준은 매년 바뀌는 법령과 정부 고시를 확인해 갱신해요. 현재 2026년과 2027년 기준을 함께 담고 있어요. 계산 결과는 참고용이며, 틀린 부분이나 필요한 계산기가 있으면 <a href="/contact/">문의</a>로 알려 주세요.</p></div>''')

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
urls="".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in ["","now/","salary/","salary-table/","juhyu/","severance/","hourly/","annual-leave/","vat/","loan/","savings/","rent-convert/","payroll-template/","excel-formula-errors/","kindergarten-graduation/","about/","contact/","privacy/"])
pathlib.Path("sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
pathlib.Path("ads.txt").write_text("google.com, pub-5831081788127310, DIRECT, f08c47fec0942fa0\n")
pathlib.Path("CNAME").write_text("barotool.kr\n")

# payroll-template/, excel-formula-errors/, kindergarten-graduation/ 는 손으로 쓴 정적 페이지(이 스크립트가 만들지 않음)
