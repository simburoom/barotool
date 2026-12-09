// barotool.kr 계산 로직 (2026년 기준). 브라우저와 Node 양쪽에서 사용.
const R = {
  year: 2026,
  pension: 0.0475, pensionMin: 410000, pensionMax: 6590000, // 2026.7~2027.6 기준소득월액
  health: 0.03595, ltcOfHealth: 0.9448 / 7.19, employ: 0.009,
  minWage: 10320,
};
const floor10 = (x) => Math.floor(x / 10) * 10;

function insurance(monthly) {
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
// 간이세액표 작성 기준의 특별소득공제 등 (근사)
function specialDeduction(g, fam) {
  const [base, r1, r2, r3] = fam >= 3 ? [5e6, 0.07, 0.05, 0.03] : fam === 2 ? [3.6e6, 0.04, 0.015, 0.005] : [3.1e6, 0.04, 0.015, 0.005];
  let d;
  if (g <= 30e6) d = base + g * r1;
  else if (g <= 45e6) d = base + g * r1 - (g - 30e6) * 0.05;
  else if (g <= 70e6) d = base + g * r2;
  else if (g <= 120e6) d = base + g * r3;
  else d = base + g * r3;
  if (fam >= 3 && g > 40e6) d += (g - 40e6) * 0.04;
  return Math.max(d, 0);
}
function basicTax(t) {
  const b = [[14e6,.06,0],[50e6,.15,1.26e6],[88e6,.24,5.76e6],[150e6,.35,15.44e6],[300e6,.38,19.94e6],[500e6,.40,25.94e6],[1e9,.42,35.94e6],[Infinity,.45,65.94e6]];
  for (const [lim, r, d] of b) if (t <= lim) return Math.max(t * r - d, 0);
}
function earnedCredit(tax, g) {
  let c = tax <= 1.3e6 ? tax * 0.55 : 715000 + (tax - 1.3e6) * 0.3;
  let lim;
  if (g <= 33e6) lim = 740000;
  else if (g <= 70e6) lim = Math.max(660000, 740000 - (g - 33e6) * 0.008);
  else if (g <= 120e6) lim = Math.max(500000, 660000 - (g - 70e6) * 0.005);
  else lim = Math.max(200000, 500000 - (g - 120e6) * 0.5);
  return Math.min(c, lim);
}
// 월 소득세(간이세액 근사). fam = 본인 포함 공제대상 가족 수
function incomeTax(monthlyTaxable, fam = 1) {
  const g = monthlyTaxable * 12;
  const ins = insurance(monthlyTaxable);
  const taxBase = g - earnedDeduction(g) - 1.5e6 * fam - ins.pension * 12 - specialDeduction(g, fam);
  if (taxBase <= 0) return 0;
  const t = basicTax(taxBase);
  const annual = Math.max(t - earnedCredit(t, g), 0);
  const m = floor10(annual / 12);
  return m < 1000 ? 0 : m;
}

function netPay({ monthly, nonTaxable = 200000, family = 1 }) {
  const taxable = Math.max(monthly - nonTaxable, 0);
  const ins = insurance(taxable);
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

const api = { R, insurance, incomeTax, netPay, juhyu, severance };
if (typeof module !== 'undefined') module.exports = api; else window.BT = api;
