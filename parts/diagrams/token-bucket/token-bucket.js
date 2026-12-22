/* Token-bucket rate limiter as a film diagram. The whole run is worked out once from the arrival times,
   then draw(t) shows any moment of it, in any order. Plain script, no dependencies. */
function tokenBucket(host, {
  capacity = 5,            // most tokens the bucket holds (up to 8 are drawn)
  rate = 1.25,             // tokens added per second
  start = 3,               // tokens in the bucket at t = 0
  queueMax = 4,            // how many requests may wait
  arrivals = [],           // times (s) at which a request arrives
  duration = 10,
} = {}) {
  const clamp = (v) => Math.max(0, Math.min(1, v));
  const lerp = (a, b, u) => a + (b - a) * u;
  const out = (k) => 1 - (1 - k) ** 3;

  /* ---------- simulate ---------- */
  const tokens = Array.from({ length: start }, (_, i) => ({ born: -1, slot: i, taken: Infinity }));
  const requests = arrivals.slice().sort((a, b) => a - b).map((at) => ({ at, served: Infinity, rejected: false }));
  const bucket = tokens.slice(), queue = [];      // newest token leaves first; the queue is first in, first out
  let head = 0, next = 0, refill = 1;
  const serve = (r, t) => { r.served = t; bucket.pop().taken = t; };
  while (true) {
    const tr = refill / rate, ta = next < requests.length ? requests[next].at : Infinity, t = Math.min(tr, ta);
    if (t > duration) break;
    if (tr <= ta) {
      refill++;
      if (bucket.length < capacity) { const k = { born: t, slot: bucket.length, taken: Infinity }; tokens.push(k); bucket.push(k); }
      if (head < queue.length && bucket.length) serve(queue[head++], t + 0.35);   // after the drop has landed
    } else {
      const r = requests[next++];
      if (bucket.length && head === queue.length) serve(r, t + 0.3);
      else if (queue.length - head < queueMax) queue.push(r);
      else r.rejected = true;
    }
  }

  /* ---------- draw ---------- */
  const NS = "http://www.w3.org/2000/svg";
  host.insertAdjacentHTML("beforeend", `<svg xmlns="${NS}" width="700" height="500" viewBox="0 0 700 500" font-family="'Geist Mono', ui-monospace, monospace" font-size="34" style="display:block;overflow:visible">
    <path d="M30 92L60 372Q63 396 88 396H308Q332 396 336 372L366 92" fill="none" style="stroke:var(--paper,#F2F3F5)" stroke-width="8" stroke-linecap="round"/>
    <text x="90" y="40" style="fill:var(--muted,#98A0AC)">+${rate} tokens / sec</text>
    <path d="M440 299H372" style="stroke:var(--muted,#98A0AC)" stroke-width="6" stroke-linecap="round" stroke-dasharray="14 14"/>
    <g class="tok"></g><g class="req"></g>
    <text class="left" x="198" y="448" text-anchor="middle" style="fill:var(--paper,#F2F3F5)"></text>
    <text class="wait" x="491" y="448" text-anchor="middle" style="fill:var(--warn,#FFB454)"></text></svg>`);
  const svg = host.lastElementChild;
  const make = (parent, html) => { const g = document.createElementNS(NS, "g"); g.innerHTML = html; svg.querySelector(parent).appendChild(g); return g; };
  const tokenEls = tokens.map(() => make(".tok", `<circle r="25" style="fill:var(--paper,#F2F3F5)"/>`));
  const requestEls = requests.map(() => make(".req", `<rect width="62" height="62" rx="16" stroke-width="4"/><text x="31" y="41" font-size="27" font-weight="600" text-anchor="middle">req</text>`));
  const put = (el, x, y, o) => { el.setAttribute("transform", `translate(${x} ${y})`); el.setAttribute("opacity", o); };
  const look = (el, kind) => {
    const [fill, stroke, ink] = { fresh: ["var(--surface,#1C2027)", "var(--paper,#F2F3F5)", "var(--paper,#F2F3F5)"],
      waiting: ["var(--warn,#FFB454)", "var(--warn,#FFB454)", "var(--ink,#101216)"],
      away: ["var(--muted,#98A0AC)", "var(--muted,#98A0AC)", "var(--ink,#101216)"] }[kind];
    el.firstChild.style.fill = fill; el.firstChild.style.stroke = stroke; el.lastChild.style.fill = ink;
  };
  const slot = (i) => [140 + (i % 4) * 58, 362 - Math.floor(i / 4) * 52];

  return { el: svg, draw(t) {
    let left = 0;
    tokens.forEach((k, i) => {
      const [x, y] = slot(k.slot), f = clamp((t - k.born) / 0.35), go = clamp((t - k.taken + 0.22) / 0.22) ** 2;
      if (t >= k.born && t < k.taken - 0.22) left++;
      put(tokenEls[i], lerp(x, 471, go), lerp(lerp(90, y, f * f), 299, go), t < k.born || t >= k.taken ? 0 : 1);
    });
    let ahead = 0, waiting = 0;                 // requests arrive in order, so one pass gives each its place in line
    requests.forEach((r, i) => {
      const el = requestEls[i];
      if (t < r.at) return put(el, 700, 268, 0);
      const inK = out(clamp((t - r.at) / 0.25)), fadeIn = clamp((t - r.at) / 0.1);
      if (r.rejected) {                         // it comes up to the queue, turns grey and backs out
        const back = clamp((t - r.at - 0.5) / 0.7);
        look(el, t < r.at + 0.4 ? "waiting" : "away");
        return put(el, lerp(700, 570, inK) + 130 * back * back, 344, fadeIn * (1 - clamp((back - 0.6) / 0.4)));
      }
      const gone = clamp((t - r.served) / 0.25);
      if (r.served - r.at <= 0.31) {            // served at once: it waits at the mouth, then goes in
        look(el, "fresh");
        return put(el, lerp(lerp(640, 440, inK), 360, gone), 268, fadeIn * (1 - gone));
      }
      const place = ahead;
      if (t < r.served) { waiting++; }
      if (gone < 1) ahead += 1 - gone;
      look(el, "waiting");
      put(el, lerp(lerp(640, 440, inK), 360, gone), 110 + 78 * place, fadeIn * (1 - gone));
    });
    svg.querySelector(".left").textContent = `tokens left: ${left}`;
    svg.querySelector(".wait").textContent = waiting ? `${waiting} waiting` : "";
  } };
}
