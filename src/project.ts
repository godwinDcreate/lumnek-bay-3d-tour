// Repeats the Blender camera so floors can be outlined on top of each rendered frame.
// Numbers match blender/sunset.py.
import { FLOORS, FRAMES } from './data';

type P = [number, number];
const PIVOT: P = [0, -2];
const START: P = [42 * 1.08, -104 * 1.08];
const CAM_Z = 20;
const F = 35 / 36;
const DIST = Math.hypot(...START);
const SHIFT = ((24 - CAM_Z) / DIST) * F;

function outline(w: number, d: number, wave: number, phase: number, n = 80): P[] {
  const r = d / 2;
  const x = w / 2 - r;
  const total = 4 * x + 2 * Math.PI * r;
  return Array.from({ length: n }, (_, i) => {
    const s = (i / n) * total;
    let p: P, nm: P;
    if (s < 2 * x) { p = [-x + s, -r]; nm = [0, -1]; }
    else if (s < 2 * x + Math.PI * r) { const a = (s - 2 * x) / r - Math.PI / 2; nm = [Math.cos(a), Math.sin(a)]; p = [x + nm[0] * r, nm[1] * r]; }
    else if (s < 4 * x + Math.PI * r) { p = [x - (s - 2 * x - Math.PI * r), r]; nm = [0, 1]; }
    else { const a = (s - 4 * x - Math.PI * r) / r + Math.PI / 2; nm = [Math.cos(a), Math.sin(a)]; p = [-x + nm[0] * r, nm[1] * r]; }
    const k = wave * Math.sin((i / n) * Math.PI * 6 + phase);
    return [p[0] + nm[0] * k, p[1] + nm[1] * k];
  });
}

function hull(pts: P[]): P[] {
  const s = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const half = (list: P[]) => {
    const h: P[] = [];
    for (const p of list) {
      while (h.length > 1) {
        const [a, b] = [h[h.length - 2], h[h.length - 1]];
        if ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > 0) break;
        h.pop();
      }
      h.push(p);
    }
    h.pop();
    return h;
  };
  return [...half(s), ...half(s.reverse())];
}

// SVG points in a 160 x 100 box, one string per floor (index 0 = floor 1).
export function floorShapes(frame: number): string[] {
  const a = (frame / FRAMES) * Math.PI * 2;
  const cam: P = [PIVOT[0] + START[0] * Math.cos(a) - START[1] * Math.sin(a), PIVOT[1] + START[0] * Math.sin(a) + START[1] * Math.cos(a)];
  const f: P = [(PIVOT[0] - cam[0]) / DIST, (PIVOT[1] - cam[1]) / DIST];
  return Array.from({ length: FLOORS }, (_, i) => {
    const pts: P[] = [];
    for (const z of [6 + i * 3.2, 6 + (i + 1) * 3.2]) {
      for (const [x, y] of outline(30, 17, 1, i * 0.55)) {
        const dx = x - cam[0], dy = y - cam[1];
        const depth = dx * f[0] + dy * f[1];
        const u = ((dx * f[1] - dy * f[0]) / depth) * F;
        const v = ((z - CAM_Z) / depth) * F - SHIFT;
        pts.push([80 + u * 160, 50 - v * 160]);
      }
    }
    return hull(pts).map((p) => p.map((n) => n.toFixed(2)).join(',')).join(' ');
  });
}
