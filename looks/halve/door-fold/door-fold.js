/* The Halve mark opening like a door and folding shut along its stepped line. Both return SVG markup for a
   1080 x 1920 frame and are pure functions of time. The mark is Halve brand: not under CC BY (see the README). */
const DoorFold = (() => {
  const PAPER = "M0 0H64V12H44V24H30V36H16V48H0Z", LIME = "M0 52H20V40H34V28H48V16H64V64H0Z";
  const clamp = (v) => Math.max(0, Math.min(1, v));
  const out = (k) => 1 - (1 - k) ** 2;
  const inOut = (k) => (k < 0.5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2);
  const inn = (k) => k ** 2.2;

  /** one half of the mark: scaled from 64 units, clipped to the round, tilted by `skew` degrees */
  const half = (d, fill, x, y, size, skew, id) => `<g transform="translate(${x} ${y}) translate(${size / 2} 0) skewY(${skew}) translate(${-size / 2} 0) scale(${size / 64})">
    <clipPath id="${id}"><circle cx="32" cy="32" r="32"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${fill}"/></g></g>`;

  /** The camera goes through the mark: it grows while the halves slide apart along the steps. 0 to `dur` seconds. */
  function door(t, { dur = 1.8, from = 520, to = 2400, cx = 540, cy = 760, spread = [1050, 1000] } = {}) {
    const k = inn(clamp(t / dur));
    const size = from + (to - from) * k, x = cx - size / 2, y = cy - size / 2, dx = spread[0] * k, dy = spread[1] * k;
    return half(PAPER, "#F1F2F0", x - dx, y - dy, size, 0, "doorP") + half(LIME, "#D4FF3F", x + dx, y + dy, size, 0, "doorL");
  }

  /** The halves open a little, the stepped line flashes, then they close and settle. About 1.8 seconds. */
  function fold(t, { size = 520, cx = 540, cy = 760, gap = 26, tilt = 2.5 } = {}) {
    const open = out(clamp(t / 0.2)) * (1 - inOut(clamp((t - 0.35) / 1.45)));
    const flash = 0.9 * out(clamp((t - 0.05) / 0.15)) * (1 - clamp((t - 0.22) / 0.33));
    const x = cx - size / 2, y = cy - size / 2, dx = gap * open;
    return half(PAPER, "#F1F2F0", x - dx, y, size, tilt * open, "foldP") + half(LIME, "#D4FF3F", x + dx, y, size, -tilt * open, "foldL")
      + `<g transform="translate(${x} ${y}) scale(${size / 64})"><path d="M2 50H18V38H32V26H46V14H62" fill="none" stroke="#D4FF3F" stroke-width="0.55" opacity="${flash}"/></g>`;
  }
  return { door, fold };
})();
