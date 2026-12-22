/* One camera over one world. The film is a pure function of time: no tweens that remember, no state between frames.
     screen = (world - camera) * zoom + anchor
   You give the camera a few [time, value] knots for x, y and zoom. It passes through them on one smooth path. */

/** Smooth curve through [t, v] knots (monotone cubic): no overshoot, speed is zero only where v turns round
    or where a segment is flat. `start` and `end` scale the speed at the two ends (0 = from rest). */
function curve(knots, { start = 1, end = 1 } = {}) {
  const n = knots.length, h = [], d = [];
  for (let i = 0; i < n - 1; i++) { h.push(knots[i + 1][0] - knots[i][0]); d.push((knots[i + 1][1] - knots[i][1]) / h[i]); }
  const m = knots.map((_, i) => {
    if (i === 0) return d[0] * start;
    if (i === n - 1) return d[n - 2] * end;
    if (d[i - 1] * d[i] <= 0) return 0;
    const w1 = 2 * h[i] + h[i - 1], w2 = h[i] + 2 * h[i - 1];
    return (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
  });
  return (t) => {
    if (t <= knots[0][0]) return knots[0][1];
    if (t >= knots[n - 1][0]) return knots[n - 1][1];
    let i = 0; while (t > knots[i + 1][0]) i++;
    const s = (t - knots[i][0]) / h[i], s2 = s * s, s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * knots[i][1] + (s3 - 2 * s2 + s) * h[i] * m[i]
      + (-2 * s3 + 3 * s2) * knots[i + 1][1] + (s3 - s2) * h[i] * m[i + 1];
  };
}

/** keys: { x, y, zoom } each a list of knots. Zoom is curved in log space, so a push feels even. */
function oneCamera({ x, y, zoom }, { anchor = [540, 960] } = {}) {
  const cx = curve(x), cy = curve(y), lz = curve(zoom.map(([t, z]) => [t, Math.log(z)]));
  const at = (t) => ({ x: cx(t), y: cy(t), z: Math.exp(lz(t)) });
  return {
    at,
    /** move the world element. It must be at left 0, top 0 with transform-origin 0 0. */
    apply(world, t) { const c = at(t); world.style.transform = `translate(${anchor[0] - c.x * c.z}px, ${anchor[1] - c.y * c.z}px) scale(${c.z})`; },
    /** world point to screen point, for things drawn above the world (pointer, captions) */
    project(t, wx, wy) { const c = at(t); return [(wx - c.x) * c.z + anchor[0], (wy - c.y) * c.z + anchor[1]]; },
    /** how fast the picture moves at t, in screen px per second (zoom counted at the frame edge) */
    speed(t, dt = 1 / 30) {
      const a = at(t), b = at(t + dt);
      return Math.hypot((b.x - a.x) * a.z, (b.y - a.y) * a.z, Math.log(b.z / a.z) * anchor[0]) / dt;
    },
  };
}
