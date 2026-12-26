// 계산 결과를 움직임으로 보여 주는 공통 코드. 움직임 줄이기 설정이면 바로 최종 값을 보여 준다.
(function () {
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const won = n => Math.round(n).toLocaleString('ko-KR') + '원';
  const out = x => 1 - Math.pow(1 - x, 4);
  const inOut = x => (x < .5 ? 8 * x ** 4 : 1 - Math.pow(-2 * x + 2, 4) / 2);
  const clamp = x => Math.max(0, Math.min(1, x));
  const running = new Map();

  // draw(초)를 dur초 동안 부른다. 화면을 누르거나 탭이 가려지면 바로 끝낸다.
  function play(key, dur, draw) {
    running.get(key)?.();
    if (still.matches || document.hidden) return draw(dur);
    let done = false, start;
    const finish = () => { if (done) return; done = true; running.delete(key); clearTimeout(timer); document.removeEventListener('visibilitychange', finish); draw(dur); };
    const timer = setTimeout(finish, dur * 1000 + 400);
    running.set(key, finish);
    document.addEventListener('visibilitychange', finish);
    draw(0);
    requestAnimationFrame(function step(now) {
      if (done) return;
      start ??= now;
      const t = (now - start) / 1000;
      if (t >= dur) return finish();
      draw(t); requestAnimationFrame(step);
    });
  }

  function legend(parts, fmt) {
    return '<ul class="legend">' + parts.map(p => `<li><i style="background:${p.color}"></i>${p.label}<b>${fmt(p.value)}</b></li>`).join('') + '</ul>';
  }

  // 전체에서 몫이 하나씩 떨어져 나가고 남는 금액(parts[0])이 큰 숫자로 줄어든다.
  function takeAway(box, big, parts, note) {
    const total = parts.reduce((s, p) => s + p.value, 0);
    if (!(total > 0) || parts.some(p => p.value < 0)) { box.innerHTML = ''; return; }
    box.innerHTML = `<div class="split" aria-hidden="true">${parts.map(p => `<span style="background:${p.color}"></span>`).join('')}</div>${legend(parts, won)}<p class="note">${note}</p>`;
    const seg = [...box.querySelectorAll('.split span')], li = [...box.querySelectorAll('.legend li')];
    const wait = .35, each = .5, gap = .3;
    play(box, wait + gap * (parts.length - 2) + each, t => {
      let left = total;
      parts.forEach((p, i) => {
        if (!i) return;
        const k = inOut(clamp((t - wait - gap * (i - 1)) / each));
        left -= p.value * k;
        seg[i].style.width = p.value * k / total * 100 + '%';
        li[i].style.opacity = .25 + .75 * k;
      });
      seg[0].style.width = left / total * 100 + '%';
      big.textContent = won(left);
    });
  }

  // 몫이 차례로 쌓인다.
  function stack(box, parts, fmt, note) {
    const total = parts.reduce((s, p) => s + p.value, 0);
    if (!(total > 0)) { box.innerHTML = ''; return; }
    box.innerHTML = `<div class="split" aria-hidden="true">${parts.map(p => `<span style="background:${p.color}"></span>`).join('')}</div>${legend(parts, fmt)}<p class="note">${note}</p>`;
    const seg = [...box.querySelectorAll('.split span')], li = [...box.querySelectorAll('.legend li')];
    play(box, .35 * (parts.length - 1) + .7, t => parts.forEach((p, i) => {
      const k = out(clamp((t - .35 * i) / .7));
      seg[i].style.width = p.value * k / total * 100 + '%'; li[i].style.opacity = .25 + .75 * k;
    }));
  }

  // 여러 값을 같은 자로 견준다.
  function race(box, title, rows, note) {
    const max = Math.max(...rows.map(r => r.value));
    if (!(max > 0)) { box.innerHTML = ''; return; }
    box.innerHTML = `<div class="race"><b>${title}</b>${rows.map(r => `<div><span>${r.label}</span><em></em><u><i style="background:${r.color}"></i></u></div>`).join('')}</div><p class="note">${note}</p>`;
    const num = [...box.querySelectorAll('em')], bar = [...box.querySelectorAll('u i')];
    play(box, 1.3, t => rows.forEach((r, i) => {
      const k = out(clamp((t - .12 * i) / 1));
      num[i].textContent = won(r.value * k); bar[i].style.width = r.value * k / max * 100 + '%';
    }));
  }

  // '1,234원'처럼 이미 적힌 결과를 0에서부터 세어 올린다.
  function count(el) {
    const m = /^([\d,]+)(원|일)$/.exec(el.textContent);
    if (!m) return;
    const end = +m[1].replace(/,/g, '');
    play(el, .8, t => { el.textContent = Math.round(end * out(clamp(t / .8))).toLocaleString('ko-KR') + m[2]; });
  }

  window.BM = { takeAway, stack, race, count };
})();
