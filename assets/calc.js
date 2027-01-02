// barotool.kr 계산 로직 (2026·2027년 기준). 브라우저와 Node 양쪽에서 사용.
// 출처
//  2027 최저시급 10,700원: 고용노동부 고시(2026-08-05) moel.go.kr news_seq=19744
//  2027 국민연금 10%(근로자 5%): 보건복지부 mohw.go.kr mid=a10714060000
//  2027 건강보험 7.19% 동결: 제15차 건정심(2026-09-08) korea.kr newsId=156780681
//  2027 장기요양 소득 대비 0.9994%: 제5차 장기요양위원회 korea.kr newsId=148974757
//  고용보험(실업급여) 2027년 2.0%(근로자 1.0%), 2026년 1.8%(근로자 0.9%): 2026-12-29 국무회의 의결 moel.go.kr news_seq=20490
//  국민연금 기준소득월액 41만~659만: 2027년 6월까지. 7월 이후 값은 고시되면 갱신
const RATES = {
  2026: { year: 2026, pension: 0.0475, pensionMin: 410000, pensionMax: 6590000, health: 0.03595, ltcOfHealth: 0.9448 / 7.19, employ: 0.009, minWage: 10320 },
  2027: { year: 2027, pension: 0.05, pensionMin: 410000, pensionMax: 6590000, health: 0.03595, ltcOfHealth: 0.9994 / 7.19, employ: 0.01, minWage: 10700 },
};
// 오늘 날짜에 맞는 기준 연도 (2027년 1월 1일부터 자동으로 2027)
const currentYear = (d = new Date()) => (d.getFullYear() >= 2027 ? 2027 : 2026);
const floor10 = (x) => Math.floor(x / 10 + 1e-7) * 10; // 1e-7: 280만×0.9%가 25,199.99…로 떨어지는 부동소수 오차 방지

function insurance(monthly, year = currentYear()) {
  const R = RATES[year];
  const base = Math.min(Math.max(monthly, R.pensionMin), R.pensionMax);
  const pension = floor10(base * R.pension);
  const health = floor10(monthly * R.health);
  const ltc = floor10(health * R.ltcOfHealth);
  const employ = floor10(monthly * R.employ);
  return { pension, health, ltc, employ };
}

function earnedDeduction(g) {
  if (g <= 5e6) return g * 0.7;
  if (g <= 15e6) return 3.5e6 + (g - 5e6) * 0.4;
  if (g <= 45e6) return 7.5e6 + (g - 15e6) * 0.15;
  if (g <= 1e8) return 12e6 + (g - 45e6) * 0.05;
  return Math.min(14.75e6 + (g - 1e8) * 0.02, 20e6);
}
// 근로소득 간이세액표(소득세법 시행령 별표 2, 2026-02-27 개정)의 세액을 재현한다.
// 특별소득공제 등은 별표 2에 적힌 식, 연금보험료(4.5%, 상한 449만 원)와 근로소득세액공제 한도는
// 표의 세액과 맞춰 역산한 값. 표가 개정되면 test/calc.test.js 의 표 값부터 바꿀 것.
function specialDeduction(g, fam) {
  const [base, r1, r2, r3] = fam >= 3 ? [5e6, 0.07, 0.05, 0.03] : fam === 2 ? [3.6e6, 0.04, 0.02, 0.01] : [3.1e6, 0.04, 0.015, 0.005];
  let d;
  if (g <= 30e6) d = base + g * r1;
  else if (g <= 45e6) d = base + g * r1 - (g - 30e6) * 0.05;
  else if (g <= 70e6) d = base + g * r2;
  else d = base + g * r3;
  if (fam >= 3 && g > 40e6) d += (g - 40e6) * 0.04;
  return d;
}
function basicTax(t) {
  const b = [[14e6,.06,0],[50e6,.15,1.26e6],[88e6,.24,5.76e6],[150e6,.35,15.44e6]];
  for (const [lim, r, d] of b) if (t <= lim) return Math.max(t * r - d, 0);
}
function earnedCredit(tax, g) {
  const c = tax <= 5e5 ? tax * 0.55 : 275000 + (tax - 5e5) * 0.3;
  const lim = g <= 55e6 ? 660000 : g <= 70e6 ? Math.max(630000, 660000 - (g - 55e6) * 0.5) : Math.max(500000, 630000 - (g - 70e6) * 0.5);
  return Math.min(c, lim);
}
function tableTax(mid, fam) {
  const g = mid * 12;
  const pension = Math.min(mid, 4490000) * 0.045 * 12;
  const taxBase = g - earnedDeduction(g) - 1.5e6 * fam - pension - specialDeduction(g, fam);
  if (taxBase <= 0) return 0;
  const t = basicTax(taxBase);
  const m = floor10((t - earnedCredit(t, g)) / 12);
  return m < 1000 ? 0 : m;
}
// 월 소득세. fam = 본인 포함 공제대상 가족 수
function incomeTax(monthlyTaxable, fam = 1) {
  const m = monthlyTaxable;
  if (m < 1e7) {
    const w = m < 1.5e6 ? 5000 : m < 3e6 ? 10000 : 20000; // 표의 구간 폭, 구간 가운데 값으로 계산
    return tableTax(Math.floor(m / w) * w + w / 2, fam);
  }
  const s = tableTax(1e7, fam); // 1,000만 원 초과는 별표 2의 가산식
  let add = 0;
  if (m > 87e6) add = 31034600 + (m - 87e6) * 0.45;
  else if (m > 45e6) add = 13394600 + (m - 45e6) * 0.42;
  else if (m > 30e6) add = 7394600 + (m - 30e6) * 0.40;
  else if (m > 28e6) add = 6610600 + (m - 28e6) * 0.98 * 0.40;
  else if (m > 14e6) add = 1397000 + (m - 14e6) * 0.98 * 0.38;
  else if (m > 1e7) add = 25000 + (m - 1e7) * 0.98 * 0.35;
  return floor10(s + add);
}

function netPay({ monthly, nonTaxable = 200000, family = 1, year = currentYear() }) {
  const taxable = Math.max(monthly - nonTaxable, 0);
  const ins = insurance(taxable, year);
  const tax = incomeTax(taxable, family);
  const local = floor10(tax * 0.1);
  const total = ins.pension + ins.health + ins.ltc + ins.employ + tax + local;
  return { ...ins, tax, local, total, net: monthly - total };
}

function juhyu({ hourly, weeklyHours }) {
  if (weeklyHours < 15) return { eligible: false, pay: 0, monthly: 0 };
  const h = Math.min(weeklyHours, 40);
  const pay = Math.round((h / 40) * 8 * hourly);
  return { eligible: true, hours: (h / 40) * 8, pay, monthly: Math.round(pay * 365 / 7 / 12) };
}

function severance({ start, end, last3Pay, annualBonus = 0, annualLeavePay = 0 }) {
  const d0 = new Date(start), d1 = new Date(end);
  const days = Math.round((d1 - d0) / 864e5);
  if (!(days >= 365)) return { eligible: false, days };
  const p0 = new Date(d1); p0.setMonth(p0.getMonth() - 3);
  const periodDays = Math.round((d1 - p0) / 864e5);
  const wage = last3Pay + annualBonus * 3 / 12 + annualLeavePay * 3 / 12;
  const avgDaily = wage / periodDays;
  return { eligible: true, days, periodDays, avgDaily: Math.round(avgDaily), pay: Math.round(avgDaily * 30 * days / 365) };
}

const api = { RATES, currentYear, insurance, incomeTax, netPay, juhyu, severance };
if (typeof module !== 'undefined') module.exports = api; else window.BT = api;
