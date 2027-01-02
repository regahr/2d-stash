/* Chat UI parts for code-rendered films. Every draw function is a pure function of time (seconds):
   the same t gives the same picture, so a film can be seeked frame by frame. Plain script, no dependencies. */
const ChatUI = (() => {
  const clamp = (v) => Math.max(0, Math.min(1, v));
  const lerp = (a, b, u) => a + (b - a) * u;
  const outCubic = (k) => 1 - (1 - k) ** 3;
  const inOutSine = (k) => 0.5 - Math.cos(Math.PI * k) / 2;
  const bump = (t, t0, t1) => Math.sin(Math.PI * clamp((t - t0) / (t1 - t0)));
  const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const add = (host, html) => { host.insertAdjacentHTML("beforeend", html); return host.lastElementChild; };

  /** Input box that types `text` between `start` and `end`, then blinks the caret and presses Send at `sendAt`. */
  function composer(host, { text, start = 0.3, end = 2.3, sendAt = 3, placeholder = "Ask anything" }) {
    const el = add(host, `<div class="cu cu-composer"><div class="cu-text"></div>
      <svg class="cu-send" viewBox="0 0 104 104"><path d="M52 74V32M34 49L52 31L70 49"/></svg></div>`);
    const box = el.querySelector(".cu-text"), send = el.querySelector(".cu-send");
    return { el, draw(t) {
      const n = t >= sendAt ? 0 : Math.floor(text.length * clamp((t - start) / (end - start)) + 1e-6);
      const caret = t < sendAt && t > start - 0.2 && (t < end || Math.floor((t - end) / 0.4) % 2 === 1);
      box.innerHTML = (n ? esc(text.slice(0, n)) : "") + (caret ? '<span class="cu-caret"></span>' : "")
        + (n ? "" : `<span class="cu-placeholder">${esc(placeholder)}</span>`);
      send.style.transform = `scale(${1 - 0.1 * bump(t, sendAt - 0.1, sendAt + 0.2)})`;
    } };
  }

  /** Sent message. It rises `from` pixels into place, starting at `at`. */
  function bubble(host, { text, at = 0, dur = 1, from = 400 }) {
    const el = add(host, `<div class="cu cu-bubble">${esc(text)}</div>`);
    return { el, draw(t) {
      const k = outCubic(clamp((t - at) / dur));
      el.style.visibility = t < at ? "hidden" : "visible";
      el.style.transform = `translateY(${from * (1 - k)}px) scale(${lerp(1.09, 1, k)})`;
    } };
  }

  /** Answer that arrives word by word between `t0` and `t1`. `lines` are broken by hand so nothing reflows. */
  function stream(host, { lines, t0, t1, fade = 0.16 }) {
    const el = add(host, `<div class="cu cu-stream">${lines.map((l) =>
      l.split(" ").map((w, i, all) => `<span>${esc(w)}${i < all.length - 1 ? " " : ""}</span>`).join("")).join("<br>")}</div>`);
    const words = [...el.querySelectorAll("span")];
    const step = (t1 - t0 - fade) / Math.max(1, words.length - 1);
    return { el, draw(t) {
      words.forEach((s, i) => {
        const k = outCubic(clamp((t - t0 - i * step) / fade));
        s.style.opacity = k; s.style.transform = `translateY(${(1 - k) * 8}px)`;
      });
    } };
  }

  /** Saved chats with a New chat button. Rows rise one after another from `at`; New chat is pressed at `pressAt`. */
  function rail(host, { title = "Chats", chats, active = 0, at = 0, pressAt = Infinity }) {
    const el = add(host, `<div class="cu cu-rail"><div class="cu-title">${esc(title)}</div>
      <div class="cu-new"><svg width="40" height="40"><path d="M20 4V36M4 20H36"/></svg>New chat</div>
      ${chats.map((c, i) => `<div class="cu-row${i === active ? " on" : ""}">${esc(c)}</div>`).join("")}</div>`);
    const rows = [...el.querySelectorAll(".cu-row")], button = el.querySelector(".cu-new");
    return { el, button, draw(t) {
      rows.forEach((r, i) => {
        const k = outCubic(clamp((t - at - i * 0.08) / 0.4));
        r.style.opacity = k; r.style.transform = `translateY(${24 * (1 - k)}px)`;
      });
      button.style.transform = `scale(${1 - 0.05 * bump(t, pressAt, pressAt + 0.3)})`;
    } };
  }

  /** Arrow pointer. It glides from `from` to the click point `to` (both [x, y] in host pixels), clicks, then leaves. */
  function pointer(host, { from, to, exit = from, at = 0, clickAt = 1, leaveAt = clickAt + 0.4, fill = "#fff", stroke = "#101216" }) {
    const el = add(host, `<svg width="80" height="100" viewBox="-5 -5 80 100" style="position:absolute;left:0;top:0;overflow:visible">
      <path d="M0 0L6 82Q8 90 14 84L32 64L60 62Q69 60 62 54Z" fill="${fill}" stroke="${stroke}" stroke-width="5" stroke-linejoin="round"/></svg>`);
    return { el, draw(t) {
      const a = outCubic(clamp((t - at) / (clickAt - at - 0.1))), side = inOutSine(a);
      const b = clamp((t - leaveAt) / 0.6) ** 2;
      // x and y use different eases, so the path is a slight arc and not a ruler line
      const x = lerp(lerp(from[0], to[0], a), exit[0], b), y = lerp(lerp(from[1], to[1], side), exit[1], b);
      el.style.display = t < at || t > leaveAt + 0.6 ? "none" : "";
      el.style.transformOrigin = "5px 5px";
      el.style.transform = `translate(${x - 5}px, ${y - 5}px) scale(${1 - 0.1 * bump(t, clickAt, clickAt + 0.22)})`;
    } };
  }

  return { composer, bubble, stream, rail, pointer };
})();
