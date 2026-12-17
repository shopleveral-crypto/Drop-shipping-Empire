// Spring-loaded car window breaker: an isometric explainer figure.
// Build: node build.mjs            -> window-breaker.html (dark)
//        node build.mjs --light    -> window-breaker-light.html
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "../../.claude/skills/anatomy/kit/iso-kit.mjs";
import * as G from "../../.claude/skills/anatomy/kit/lathe.mjs";
import { kitScript } from "../../.claude/skills/anatomy/scripts/inline-kit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const theme = process.argv.includes("--light") ? "light" : "dark";

const WIDTH = 600;
const HEIGHT = 540;

// World units: 2 units = 1 mm on the hammer (92 x 17 mm tube, 31 mm suction cup).
const MM = 2;

// Bench
const PLATE = { x: -100, y: -106, w: 200, d: 192, r: 8 };
const PLATE_H = 12;
const FOOT_H = 5;

// Glass sample: tempered side-window glass, 4 mm thick, on a rubber mat
const MAT = { x: -62, y: -40, w: 124, d: 100, r: 3 };
const MAT_H = 2;
const GLASS = { x: -56, y: -34, w: 112, d: 88, r: 2 };
const GLASS_Z = MAT_H;
const GLASS_H = 4 * MM;
const GLASS_TOP = GLASS_Z + GLASS_H;

// Hammer, in its own frame: z = 0 is the bottom face of the nose.
const R = 8.5 * MM; // tube radius
const R_IN = R - 2.4; // bore
const NOSE_H = 12;
const CUT_Z = 146; // the cutaway stops here; above it the tube is whole
const CAP_Z = 172;
const CAP_H = 12;
const TOP = CAP_Z + CAP_H; // 184 = 92 mm
const TAB_H = 40;

// Plunger (moves up by t inside the body as you press)
const TIP_LEN = 14; // how far the carbide tip stands below the nose at rest
const ROD_R = 3;
const ROD_TOP = 34;
const ANVIL = [ROD_TOP, ROD_TOP + 6]; // shoulder disc
const ANVIL_R = 10;
const PIN_R = 2.4;
const PIN_LEN = 10; // = the press travel before release (5 mm)
const TRAVEL = PIN_LEN;
// Slug (hammer weight) rests on the pin tip until the travel runs out
const SLUG_H = 40;
const SLUG_R = 12.5;
const SLUG_REST = ANVIL[1] + PIN_LEN; // slug bottom at rest
const STOP_Z = 160; // main spring seat under the cap
const SPRING_R = 11;

// Where the body sits in the world (z of nose bottom)
const CONTACT = GLASS_TOP + TIP_LEN; // nose bottom when the tip just touches the glass
const LIFT = 34;
const REST = CONTACT + LIFT;

// Stand: column at the back, a sliding head with an arm and a split collar on the tube
const COLUMN = [0, -84];
const COLUMN_R = 7;
const COLUMN_TOP = REST + TOP + 12;
const COLLAR = [150, 164]; // collar band on the tube, body frame
const COLLAR_R = R + 3.2;
const CUP_Z = 128; // suction cup neck, body frame

const P = k.fitProjection(
  [...k.boxCorners(PLATE, -PLATE_H - FOOT_H, 0), [COLUMN[0], COLUMN[1], COLUMN_TOP + 4], [0, 0, REST + TOP + TAB_H], [-R - 16, 0, REST + CUP_Z + 31]],
  WIDTH,
  HEIGHT,
  { pad: 18, azimuth: 40 },
);

const at = (point) => k.iso(point, P);
const S = (paths, style) => k.solidSvg(paths, style);
const L = (d, style) => k.lineSvg(d, style);
const D = (points, style) => k.dotsSvg(points, style);
const byDepth = (points) => [...points].sort((a, b) => k.depthOf([a[0], a[1], 0], P) - k.depthOf([b[0], b[1], 0], P));
const [VX, VY] = k.towardViewer(P);
const BACK = Math.atan2(-VY, -VX); // floor angle pointing away from the viewer

// A vertical coil spring split into its back and front halves (the kit's coil lies along x or y).
function vcoil(cx, cy, r, z0, z1, turns, proj) {
  const per = 18;
  const count = Math.max(2, Math.round(turns * per));
  const [vx, vy] = towardViewer(proj);
  const back = [];
  const front = [];
  let run = [];
  let near = null;
  for (let i = 0; i <= count; i++) {
    const s = i / count;
    const a = s * turns * Math.PI * 2;
    const c = Math.cos(a);
    const n = Math.sin(a);
    const flat = iso([cx + r * c, cy + r * n, z0 + (z1 - z0) * s], proj);
    const facing = c * vx + n * vy > 0;
    if (near === null) near = facing;
    if (facing !== near) {
      run.push(flat);
      (near ? front : back).push(pathOf(run));
      run = [flat];
      near = facing;
      continue;
    }
    run.push(flat);
  }
  if (run.length > 1) (near ? front : back).push(pathOf(run));
  return { back: back.join(""), front: front.join("") };
}
const { iso, pathOf, towardViewer } = k;

// Half of a ring (annulus) around a vertical axis: `side` is the floor angle at its middle.
function halfRing(cx, cy, r0, r1, side, steps = 36) {
  const out = [];
  for (let i = 0; i <= steps; i++) {
    const a = side - Math.PI / 2 + (Math.PI * i) / steps;
    out.push([cx + r1 * Math.cos(a), cy + r1 * Math.sin(a)]);
  }
  for (let i = steps; i >= 0; i--) {
    const a = side - Math.PI / 2 + (Math.PI * i) / steps;
    out.push([cx + r0 * Math.cos(a), cy + r0 * Math.sin(a)]);
  }
  return out;
}
const halfShell = (z, h, r0, r1, side, bevel = 0) => k.extrude(halfRing(0, 0, r0, r1, side), z, h, P, { convex: false, bevel });

// ---------- static scene ----------

function plate() {
  const out = [`<path class="iso-halo" d="${k.haloOf(PLATE, -PLATE_H - FOOT_H, PLATE_H, P)}"/>`];
  for (const [x, y] of byDepth(k.corners(PLATE, 22))) {
    out.push(S(k.cylinder(x, y, 7, -PLATE_H - FOOT_H, 1.6, P, 28), { tone: "lo" }));
    out.push(S(k.cylinder(x, y, 5.4, -PLATE_H - FOOT_H + 1.6, FOOT_H - 1.6, P, 28), { tone: "mid" }));
  }
  out.push(S(k.slabOf(PLATE, -PLATE_H, PLATE_H, P, 8, 1.6), { tone: "mid" }));
  out.push(L(k.planOutline(k.insetPlan(PLATE, 5), 0, P), { tone: "lo" }));
  const screws = k.corners(PLATE, 10);
  out.push(L(screws.map(([x, y]) => k.ring(x, y, 2.2, 0, P, 16)).join(""), { tone: "lo" }));
  out.push(D(screws.map(([x, y]) => at([x, y, 0])), { size: 0.5 }));
  // ruler strip along the front edge, in mm
  const strip = { x: -84, y: PLATE.y + PLATE.d - 16, w: 168, d: 7, r: 1 };
  out.push(S(k.slabOf(strip, 0, 0.6, P, 3), { tone: "lo", crease: "none" }));
  const ticks = k.topTicks(strip.x + 4, strip.x + strip.w - 4, MM * 2, 5, strip.y + 0.8, 0.6, [2, 3.6], P);
  out.push(L(ticks.minor, { tone: "lo" }), L(ticks.major, { tone: "mid" }));
  out.push(D([at([strip.x + 2, strip.y + 3.5, 0.6]), at([strip.x + strip.w - 2, strip.y + 3.5, 0.6])], { size: 0.45 }));
  // label plate, front right
  const label = { x: 50, y: -98, w: 34, d: 14, r: 1.4 };
  out.push(S(k.slabOf(label, 0, 0.8, P, 4), { tone: "lo", crease: "none" }));
  out.push(L(k.planOutline(k.insetPlan(label, 1.6), 0.8, P, 4), { tone: "faint" }));
  [[4, 26], [4, 20], [4, 14]].forEach(([x0, len], i) =>
    out.push(L(k.lineOnTop([label.x + x0, label.y + 4.5 + i * 2.6], [label.x + x0 + len, label.y + 4.5 + i * 2.6], 0.8, P), { tone: "lo", free: true })),
  );
  out.push(D([at([label.x + 2.6, label.y + label.d / 2, 0.8]), at([label.x + label.w - 2.6, label.y + label.d / 2, 0.8])], { size: 0.4 }));
  return out.join("");
}

function column() {
  const out = [];
  const [x, y] = COLUMN;
  const foot = { x: x - 20, y: y - 14, w: 40, d: 28, r: 4 };
  out.push(S(k.slabOf(foot, 0, 8, P, 6, 0.8), { tone: "mid" }));
  out.push(L(k.planOutline(k.insetPlan(foot, 3), 8, P, 6), { tone: "faint" }));
  const bolts = k.corners(foot, 5);
  out.push(L(bolts.map(([bx, by]) => k.ring(bx, by, 1.8, 8, P, 14)).join(""), { tone: "lo" }));
  out.push(D(bolts.map(([bx, by]) => at([bx, by, 8])), { size: 0.45 }));
  out.push(S(k.cylinder(x, y, COLUMN_R + 2.4, 8, 6, P, 32), { tone: "mid" }));
  out.push(S(k.cylinder(x, y, COLUMN_R, 14, COLUMN_TOP - 14, P, 40), { tone: "mid", crease: "none" }));
  // depth marks hang from the stop collar near the top of the column
  out.push(S(k.cylinder(x, y, COLUMN_R + 1.6, COLUMN_TOP, 4, P, 32, 0.4), { tone: "mid" }));
  return out.join("");
}

function glass() {
  const out = [];
  out.push(`<path class="iso-halo" d="${k.haloOf(k.insetPlan(MAT, -3), 0, 0.1, P)}" style="filter:blur(3px)"/>`);
  out.push(S(k.slabOf(MAT, 0, MAT_H, P, 4), { tone: "lo", crease: "faint" }));
  // rubber mat grip ribs, edge to edge across the visible margin
  for (let i = 0; i < 9; i++) {
    const x = MAT.x + 8 + i * 13.5;
    out.push(L(k.lineOnTop([x, GLASS.y + GLASS.d], [x, MAT.y + MAT.d], MAT_H, P), { tone: "faint" }));
  }
  out.push(S(k.slabOf(GLASS, GLASS_Z, GLASS_H, P, 3, 0.8), { tone: "mid", crease: "faint" }));
  // a soft glint on the glass top, edge to edge
  out.push(L(k.lineOnTop([GLASS.x + 22, GLASS.y], [GLASS.x, GLASS.y + 26], GLASS_TOP, P), { tone: "faint" }));
  out.push(L(k.lineOnTop([GLASS.x + 34, GLASS.y], [GLASS.x, GLASS.y + 40], GLASS_TOP, P), { tone: "faint" }));
  // four corner clamps hold the pane to the mat
  for (const [cx, cy] of byDepth(k.corners(GLASS, 0))) {
    const plan = { x: cx - 7, y: cy - 7, w: 14, d: 14, r: 2 };
    out.push(S(k.slabOf(plan, GLASS_TOP, 3, P, 3, 0.4), { tone: "mid" }));
    out.push(S(k.cylinder(cx, cy, 2.6, GLASS_TOP + 3, 2.4, P, 18), { tone: "mid" }));
    out.push(L(k.knurl(cx, cy, 2.6, GLASS_TOP + 3, GLASS_TOP + 5.4, 14, P), { tone: "lo" }));
  }
  return out.join("");
}

// Cracks in tempered glass: radial cracks from the strike point to the edges, cut into small
// dice by rings between neighbouring radials. Every crack ends on the pane's edge or on another crack.
function cracks() {
  const lines = [];
  const N = 16;
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const angles = Array.from({ length: N }, (_, i) => (i / N) * Math.PI * 2 + (rnd() - 0.5) * 0.25);
  const half = [GLASS.w / 2 - 0.6, GLASS.d / 2 - 0.6];
  const cx = 0;
  const cy = GLASS.y + GLASS.d / 2;
  const toEdge = (a) => {
    const c = Math.cos(a);
    const n = Math.sin(a);
    const t = Math.min(Math.abs(c) > 1e-6 ? half[0] / Math.abs(c) : 1e9, Math.abs(n) > 1e-6 ? half[1] / Math.abs(n) : 1e9);
    return t;
  };
  const radials = angles.map((a) => {
    const reach = toEdge(a);
    const pts = [];
    const steps = 6;
    for (let s = 0; s <= steps; s++) {
      const r = (reach * s) / steps;
      const wob = s === 0 || s === steps ? 0 : (rnd() - 0.5) * 0.08;
      pts.push([cx + r * Math.cos(a + wob), cy + r * Math.sin(a + wob)]);
    }
    return { a, reach, pts };
  });
  for (const rad of radials) lines.push(k.onTop(rad.pts, GLASS_TOP + 0.05, P));
  // cross cracks between neighbours, at growing radii; each joins two radials
  const rings = [5, 10, 16, 23, 31, 40];
  for (let i = 0; i < N; i++) {
    const A = radials[i];
    const B = radials[(i + 1) % N];
    for (const r of rings) {
      const ra = r * (0.9 + rnd() * 0.2);
      const rb = r * (0.9 + rnd() * 0.2);
      if (ra > A.reach - 1 || rb > B.reach - 1) continue;
      const pa = [cx + ra * Math.cos(A.a), cy + ra * Math.sin(A.a)];
      const pb = [cx + rb * Math.cos(B.a), cy + rb * Math.sin(B.a)];
      lines.push(k.onTop([pa, pb], GLASS_TOP + 0.05, P));
    }
  }
  return lines.join("");
}

// ---------- the hammer ----------
// Everything below is built with the nose bottom at z = REST and moved as groups.

const Z = (z) => REST + z;
const AX = G.frameAlong([0, 0, 0], [0, 0, 1]);
const frameAt = (z) => G.frameAlong([0, 0, Z(z)], [0, 0, 1]);

function plungerLow() {
  // carbide tip and the rod below the nose
  const out = [];
  const F = frameAt(-TIP_LEN);
  out.push(S(G.solidOf([[0, 0.6], [1.4, 2, 1], [7, 4.2], [TIP_LEN + 4, 4.2]], F, P), { tone: "hi", lit: true }));
  return out.join("");
}

function nose() {
  const out = [];
  const F = frameAt(0);
  out.push(S(G.solidOf([[0, R - 2.6], [1.6, R - 0.6, 1], [3, R], [NOSE_H, R]], F, P), { tone: "mid", crease: "none" }));
  out.push(L(G.arcOf(F, 5, R, P), { tone: "faint" }));
  return out.join("");
}

function backShell() {
  // the back half of the tube over the cutaway: its inner wall and the two cut faces show
  const out = [];
  out.push(S(halfShell(Z(NOSE_H), CUT_Z - NOSE_H, R_IN, R, BACK, 0.4), { tone: "mid", crease: "lo" }));
  // the nose's top face inside the bore, where the reset spring seats
  out.push(L(k.ring(0, 0, ROD_R + 2.6, Z(NOSE_H), P, 32), { tone: "lo" }));
  return out.join("");
}

function plungerHigh() {
  const out = [];
  const F = frameAt(NOSE_H);
  out.push(S(G.disc(0, ROD_TOP - NOSE_H, ROD_R, F, P, { rims: "last" }), { tone: "hi", crease: "none" }));
  const A = frameAt(ANVIL[0]);
  out.push(S(G.solidOf([[0, ANVIL_R - 1], [1, ANVIL_R], [5, ANVIL_R], [6, ANVIL_R - 1]], A, P), { tone: "hi" }));
  out.push(L(G.arcOf(A, 3, ANVIL_R, P), { tone: "faint" }));
  const Pn = frameAt(ANVIL[1]);
  out.push(S(G.solidOf([[0, PIN_R], [PIN_LEN - 1.2, PIN_R], [PIN_LEN, PIN_R - 1.2]], Pn, P), { tone: "hi" }));
  return out.join("");
}

function slug() {
  const out = [];
  const F = frameAt(0);
  out.push(S(G.solidOf([[0, SLUG_R - 1.2], [1.2, SLUG_R], [SLUG_H - 1.2, SLUG_R], [SLUG_H, SLUG_R - 1.2]], F, P), { tone: "hi" }));
  out.push(L(G.arcOf(F, 8, SLUG_R, P) + G.arcOf(F, SLUG_H - 8, SLUG_R, P), { tone: "faint" }));
  // the bore the pin drops into, off-centre on the bottom (seen as a groove line on the side)
  return out.join("");
}

function upperTube() {
  const out = [];
  const F = frameAt(CUT_Z);
  out.push(S(G.disc(0, CAP_Z - CUT_Z, R, F, P, { rims: "last" }), { tone: "mid", crease: "none" }));
  // sandblasted finish: soft knurl-free bands
  out.push(L(G.arcOf(F, CAP_Z - CUT_Z - 4, R, P), { tone: "lo" }));
  // the cut edge of the front wall, at CUT_Z: inner bore visible as a ring on the cut face
  out.push(L(k.ring(0, 0, R_IN, Z(CUT_Z), P, 48), { tone: "lo" }));
  return out.join("");
}

function collarBack() {
  return S(halfShell(Z(COLLAR[0]), COLLAR[1] - COLLAR[0], R, COLLAR_R, BACK), { tone: "mid", crease: "lo" });
}
function collarFront() {
  const out = [];
  out.push(S(halfShell(Z(COLLAR[0]), COLLAR[1] - COLLAR[0], R, COLLAR_R, BACK + Math.PI, 0.4), { tone: "mid", crease: "lo" }));
  // the clamp screw on the front lug
  const a = BACK + Math.PI + 0.9;
  const lx = (COLLAR_R + 3) * Math.cos(a);
  const ly = (COLLAR_R + 3) * Math.sin(a);
  out.push(S(k.cylinder(lx, ly, 3.4, Z(COLLAR[0]) + 2, COLLAR[1] - COLLAR[0] - 4, P, 18), { tone: "mid" }));
  out.push(S(k.cylinder(lx, ly, 2.4, Z(COLLAR[1]) - 2, 4, P, 16), { tone: "mid" }));
  out.push(L(k.knurl(lx, ly, 2.4, Z(COLLAR[1]) - 2, Z(COLLAR[1]) + 2, 12, P), { tone: "lo" }));
  return out.join("");
}

function head() {
  // the sliding head on the column and the arm out to the collar
  const out = [];
  const [x, y] = COLUMN;
  const z0 = Z(COLLAR[0]) - 6;
  const block = { x: x - 13, y: y - 11, w: 26, d: 22, r: 3 };
  out.push(S(k.slabOf(block, z0, 28, P, 5, 0.6), { tone: "mid" }));
  out.push(L(k.planOutline(k.insetPlan(block, 2.6), z0 + 28, P, 5), { tone: "faint" }));
  out.push(D(k.corners(block, 4).map(([bx, by]) => at([bx, by, z0 + 28])), { size: 0.45 }));
  // lock knob on the side of the head
  const kn = G.frameAlong([x - 13, y, z0 + 14], [-1, 0, 0]);
  out.push(S(G.disc(0, 3, 2.6, kn, P), { tone: "mid" }));
  out.push(S(G.disc(3, 8, 5.2, kn, P, { bevel: 0.4 }), { tone: "mid" }));
  out.push(L(G.ribsOf(kn, 3, 8, 5.2, 22, P, { seams: true }), { tone: "lo" }));
  const arm = { x: -6, y: y + 11, w: 12, d: -y - 11 - COLLAR_R + 1.5, r: 1.5 };
  out.push(S(k.slabOf(arm, Z(COLLAR[0]) + 1, COLLAR[1] - COLLAR[0] - 2, P, 3, 0.4), { tone: "mid" }));
  out.push(D([at([0, arm.y + 5, Z(COLLAR[1]) - 1]), at([0, arm.y + arm.d - 4, Z(COLLAR[1]) - 1])], { size: 0.45 }));
  return out.join("");
}

function suctionCup() {
  // on the -x side of the tube: neck, then a flared rubber cup (31 mm across)
  const F = G.frameAlong([-R + 0.5, 0, Z(CUP_Z)], [-1, 0, 0]);
  const out = [];
  out.push(S(G.solidOf([[0, 5], [7, 5], [8, 7, 1], [11, 17, 1], [13.5, 28, 1], [15, 31], [16, 31]], F, P), { tone: "lo" }));
  out.push(L(G.arcOf(F, 3.5, 5, P), { tone: "faint" }));
  return out.join("");
}

function cap() {
  const out = [];
  const F = frameAt(CAP_Z);
  out.push(S(G.solidOf([[0, R], [CAP_H - 2, R], [CAP_H, R - 2, 1]], F, P), { tone: "mid", crease: "none" }));
  out.push(L(G.arcOf(F, 0.01, R, P), { tone: "lo" }));
  out.push(L(G.ribsOf(F, 2, CAP_H - 3, R, 48, P, { seams: true }), { tone: "lo" }));
  return out.join("");
}

function tab() {
  const out = [];
  // belt-cutter tab (black plastic): a flat tab with a slot; the blade sits inside the slot
  const tab = { x: -3, y: -11, w: 6, d: 22, r: 3 };
  out.push(S(k.slabOf(tab, Z(TOP), TAB_H, P, 6, 0.4), { tone: "lo" }));
  const slot = { x: -3, y: -3, w: 6, d: 6, r: 2.5 };
  // the slot: a notch cut across the tab, shown as its outline on the near face
  const sx = tab.x + tab.w;
  out.push(L(k.pathOf([at([sx, slot.y, Z(TOP) + TAB_H]), at([sx, slot.y, Z(TOP) + 16]), at([sx, slot.y + slot.d, Z(TOP) + 16]), at([sx, slot.y + slot.d, Z(TOP) + TAB_H])]), { tone: "hi" }));
  out.push(L(k.segment([sx, slot.y, Z(TOP) + 20], [sx, slot.y + slot.d, Z(TOP) + 24], P), { tone: "lit" }));
  out.push(D([at([sx, -8, Z(TOP) + 8]), at([sx, 8, Z(TOP) + 8])], { size: 0.45 }));
  return out.join("");
}

// ---------- assemble ----------

const springs = (t, released) => {
  const slugBottom = released ? ANVIL[1] + t : SLUG_REST + t;
  const main = vcoil(0, 0, SPRING_R, Z(slugBottom + SLUG_H), Z(STOP_Z), 9, P);
  const reset = vcoil(0, 0, ROD_R + 2.6, Z(NOSE_H), Z(ANVIL[0] + t), 5, P);
  return { main, reset, slugBottom };
};
const s0 = springs(0, false);

const g = (part, inner, by = [0, 0, 0]) => `<g data-part="${part}" transform="${k.translateAlong(P, by)}">${inner}</g>`;

const svg = k.figureSvg({
  width: WIDTH,
  height: HEIGHT,
  label:
    "חתך של מנפץ חלונות לרכב עם קפיץ, מוחזק זקוף במתקן לחיצה מעל דוגמה של זכוכית מחוסמת מדלת רכב. לחיצת הקצה על הזכוכית דוחפת את הבוכנה פנימה לתוך הצינור ודורכת את הקפיץ הראשי שמעל משקולת פלדה. בסוף המהלך המשקולת מחליקה מהפין, הקפיץ יורה אותה על הבוכנה, קצה הקרביד פוגע בנקודה אחת בזכוכית, והזכוכית מתפרקת לחתיכות קטנות.",
  body: [
    plate(),
    column(),
    glass(),
    `<g data-part="cracks" opacity="0">${L(cracks(), { tone: "lit" })}</g>`,
    `<g data-part="body">`,
    g("plunger-low", plungerLow()),
    `<g class="wb-skin">${nose()}</g>`,
    suctionCup(),
    `<g class="wb-skin">${backShell()}</g>`,
    `<path data-part="reset-back" class="iso-line" data-tone="lo" d="${s0.reset.back}"/>`,
    g("plunger-high", plungerHigh()),
    `<path data-part="reset-front" class="iso-line" data-tone="mid" d="${s0.reset.front}"/>`,
    `<path data-part="main-back" class="iso-line" data-tone="lo" d="${s0.main.back}"/>`,
    g("slug", slug(), [0, 0, SLUG_REST]),
    `<path data-part="main-front" class="iso-line" data-tone="mid" d="${s0.main.front}"/>`,
    head(),
    collarBack(),
    `<g class="wb-skin">${upperTube()}</g>`,
    collarFront(),
    `<g class="wb-skin">${cap()}</g>`,
    tab(),
    `</g>`,
  ],
});

const live = `
const P = ${JSON.stringify(P)};
const REST = ${REST}, CONTACT = ${CONTACT}, TRAVEL = ${TRAVEL}, SLUG_H = ${SLUG_H}, SLUG_REST = ${SLUG_REST};
const NOSE_H = ${NOSE_H}, ANVIL0 = ${ANVIL[0]}, ANVIL1 = ${ANVIL[1]}, STOP_Z = ${STOP_Z}, SPRING_R = ${SPRING_R}, ROD_R = ${ROD_R};
const LIFT = REST - CONTACT, REACH = LIFT + TRAVEL;
${vcoil.toString()}
const stage = document.querySelector(".iso-stage");
const svg = stage.querySelector("svg");
const $ = (name) => svg.querySelector('[data-part="' + name + '"]');
const body = $("body"), low = $("plunger-low"), high = $("plunger-high"), slugEl = $("slug"), cracksEl = $("cracks");
const resetB = $("reset-back"), resetF = $("reset-front"), mainB = $("main-back"), mainF = $("main-front");
const readout = document.querySelector("[data-readout]");
const still = matchMedia("(prefers-reduced-motion: reduce)");
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
// state: push = how far the body has come down from rest (0 .. LIFT + TRAVEL)
let push = 0, target = 0, released = false, drop = 0, dropRate = 0, crack = 0;
let frame = 0, last = 0, clock = 0, touring = !still.matches, visible = false, idle = 0;
// tour: come down, press through the travel, fire, hold, lift away, glass is swapped
const tour = (t) => {
  const c = t % 7.2;
  if (c < 1.4) return 0;
  if (c < 2.6) return LIFT * ((c - 1.4) / 1.2);
  if (c < 4.2) return LIFT + (TRAVEL + 3) * ((c - 2.6) / 1.6);
  if (c < 5.4) return REACH + 3;
  return 0;
};
function draw() {
  const t = clamp(push - LIFT, 0, TRAVEL); // plunger travel into the body
  const dz = -Math.min(push, REACH);
  body.setAttribute("transform", translateAlong(P, [0, 0, dz]));
  low.setAttribute("transform", translateAlong(P, [0, 0, t]));
  high.setAttribute("transform", translateAlong(P, [0, 0, t]));
  const slugBottom = SLUG_REST + t - drop;
  slugEl.setAttribute("transform", translateAlong(P, [0, 0, slugBottom]));
  const main = vcoil(0, 0, SPRING_R, REST + slugBottom + SLUG_H, REST + STOP_Z, 9, P);
  const reset = vcoil(0, 0, ROD_R + 2.6, REST + NOSE_H, REST + ANVIL0 + t, 5, P);
  mainB.setAttribute("d", main.back); mainF.setAttribute("d", main.front);
  resetB.setAttribute("d", reset.back); resetF.setAttribute("d", reset.front);
  cracksEl.setAttribute("opacity", crack.toFixed(3));
  const mm = (t / 2).toFixed(1);
  let text;
  if (released) text = "שוחרר · המשקולת פוגעת בקצה · הזכוכית נשברת";
  else if (push < LIFT - 0.05) text = "יורד · הקצה " + ((LIFT - push) / 2).toFixed(1) + " מ״מ מעל הזכוכית";
  else text = "נלחץ · הקפיץ נדרך " + mm + " מתוך " + (TRAVEL / 2).toFixed(1) + " מ״מ";
  if (readout.textContent !== text) readout.textContent = text;
  stage.setAttribute("aria-valuenow", String(Math.round(push)));
  stage.setAttribute("aria-valuetext", text);
}
function tick(now) {
  const dt = last ? Math.min((now - last) / 1000, 1 / 30) : 1 / 60;
  last = now;
  const calm = still.matches;
  if (touring) { clock += dt; target = tour(clock); }
  push = calm ? target : push + (target - push) * (1 - Math.exp(-dt / 0.22));
  if (Math.abs(target - push) < 0.01) push = target;
  const t = clamp(push - LIFT, 0, TRAVEL);
  if (!released && t >= TRAVEL - 0.15) { released = true; dropRate = 0; }
  if (released) {
    // the main spring fires the slug down onto the anvil: fast, then it rests there
    dropRate += 9000 * dt;
    drop = Math.min(PIN_LEN_, drop + dropRate * dt);
    if (drop >= PIN_LEN_) { drop = PIN_LEN_; }
    if (drop >= PIN_LEN_ * 0.98) crack = calm ? 1 : crack + (1 - crack) * (1 - Math.exp(-dt / 0.05));
    if (push < LIFT * 0.6) { released = false; }
  } else {
    // lifting away: the reset spring and main spring re-cock the slug, the next pane goes in
    drop = calm ? 0 : drop * Math.exp(-dt / 0.12);
    if (drop < 0.01) drop = 0;
    crack = calm ? 0 : crack * Math.exp(-dt / 0.35);
    if (crack < 0.003) crack = 0;
  }
  draw();
  const settled = !touring && push === target && (released ? crack > 0.997 : drop === 0 && crack === 0);
  frame = visible && !settled ? requestAnimationFrame(tick) : 0;
}
const PIN_LEN_ = ${PIN_LEN};
const run = () => { if (!frame && visible) { last = 0; frame = requestAnimationFrame(tick); } };
const steer = (next) => { touring = false; target = clamp(next, 0, REACH + 3); clearTimeout(idle); idle = setTimeout(() => { touring = !still.matches; clock = 0; run(); }, 4000); run(); };
new IntersectionObserver((entries) => { visible = entries[entries.length - 1].isIntersecting; if (visible) run(); }, { rootMargin: "120px 0px" }).observe(stage);
stage.addEventListener("pointermove", (event) => {
  const box = svg.getBoundingClientRect();
  const share = clamp(((event.clientY - box.top) / box.height - 0.2) / 0.6, 0, 1);
  steer(share * (REACH + 3));
});
stage.addEventListener("pointerleave", () => steer(0));
stage.addEventListener("keydown", (event) => {
  let to = null;
  if (event.key === "ArrowDown") to = target + 4;
  if (event.key === "ArrowUp") to = target - 4;
  if (event.key === "Home") to = 0;
  if (event.key === "End") to = REACH;
  if (to === null) return;
  event.preventDefault();
  steer(to);
});
draw();
`;

const FINISHES = [
  { id: "black", name: "שחור" },
  { id: "red", name: "אדום" },
];
const SWATCHES = FINISHES.map((f, i) => `<button type="button" role="radio" class="wb-swatch" data-finish="${f.id}" aria-checked="${i === 0}" aria-label="${f.name}"><span></span>${f.name}</button>`).join("");
// Anodised finishes: each re-inks only the aluminium parts (class wb-skin), in both themes.
const FINISH_CSS = `
.wb-wrap{position:relative}
.wb-swatches{position:absolute;top:6px;inset-inline-end:0;display:flex;gap:8px;z-index:1}
.wb-swatch{display:flex;align-items:center;gap:6px;font:inherit;font-size:12px;color:var(--anatomy-muted);background:none;border:1px solid var(--anatomy-faint);border-radius:999px;padding:3px 10px 3px 8px;cursor:pointer}
.wb-swatch[aria-checked="true"]{color:var(--anatomy-strong);border-color:var(--anatomy-mid)}
.wb-swatch span{width:12px;height:12px;border-radius:50%;box-shadow:inset 0 0 0 1px #0000002e}
.wb-swatch[data-finish="black"] span{background:#1d1d20}
.wb-swatch[data-finish="red"] span{background:#c42e33}
.wb-swatch:focus-visible{outline:2px solid var(--anatomy-mid);outline-offset:2px}
.iso[data-finish="black"] .wb-skin{--anatomy-paper:#080808;--anatomy-face:#0a0a0a;--anatomy-top:#141414;--anatomy-shade-0:#060606;--anatomy-shade-1:#080808;--anatomy-shade-2:#0b0b0b;--anatomy-shade-3:#0e0e0e;--anatomy-mid:#5c5c5c;--anatomy-lo:#2e2e2e;--anatomy-faint:#202020}
.iso[data-theme="light"][data-finish="black"] .wb-skin{--anatomy-paper:#303033;--anatomy-face:#303033;--anatomy-top:#4a4a4e;--anatomy-shade-0:#28282b;--anatomy-shade-1:#2e2e31;--anatomy-shade-2:#353538;--anatomy-shade-3:#3d3d41;--anatomy-mid:#111114;--anatomy-lo:#5e5e62;--anatomy-faint:#545458}
.iso[data-finish="red"] .wb-skin{--anatomy-paper:#4a0f11;--anatomy-face:#5a1214;--anatomy-top:#a8292d;--anatomy-shade-0:#5a1214;--anatomy-shade-1:#6e171a;--anatomy-shade-2:#821c20;--anatomy-shade-3:#962226;--anatomy-mid:#d9575b;--anatomy-lo:#b5373b;--anatomy-faint:#7a1a1d}
.iso[data-theme="light"][data-finish="red"] .wb-skin{--anatomy-paper:#c42e33;--anatomy-face:#c42e33;--anatomy-top:#ea6266;--anatomy-shade-0:#b3262b;--anatomy-shade-1:#c42e33;--anatomy-shade-2:#d4383d;--anatomy-shade-3:#e04a4f;--anatomy-mid:#6e1215;--anatomy-lo:#e8777a;--anatomy-faint:#de6064}
`;
const FINISH_JS = `
const root = document.querySelector(".iso");
const pick = (id) => {
  root.setAttribute("data-finish", id);
  document.querySelectorAll(".wb-swatch").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.finish === id)));
};
document.querySelectorAll(".wb-swatch").forEach((b) => b.addEventListener("click", () => pick(b.dataset.finish)));
document.querySelector(".wb-swatches").addEventListener("keydown", (e) => {
  if (!["ArrowLeft", "ArrowRight"].includes(e.key)) return;
  e.preventDefault();
  const list = [...document.querySelectorAll(".wb-swatch")];
  const at = list.findIndex((b) => b.getAttribute("aria-checked") === "true");
  const next = list[(at + 1) % list.length];
  pick(next.dataset.finish); next.focus();
});
pick(new URLSearchParams(location.search).get("color") === "red" ? "red" : "black");
`;

const plateBody = k.plateHtml({
  fig: "איור 1",
  title: "מנפץ חלונות עם קפיץ",
  hint: "הזיזו את העכבר למטה כדי ללחוץ",
  readout: "יורד · הקצה 17.0 מ״מ מעל הזכוכית",
  keys: [
    { mark: "lit", label: "קצה הקרביד והסדקים שהוא יוצר" },
    { mark: "raised", label: "בוכנה, פין ומשקולת פלדה בתוך צינור של 17 על 92 מ״מ" },
    { mark: "dim", label: "כוס יניקה מגומי, 31 מ״מ, להצמדה לחלון או ללוח המחוונים" },
    { mark: "red", label: "צבע גוף האלומיניום: שחור או אדום, לבחירה בכפתורים שבפינה" },
  ],
  caption:
    "לוחצים את הקצה על הזכוכית, והבוכנה נדחפת לתוך הצינור ודורכת את הקפיץ הראשי שמעל משקולת פלדה. אחרי כ-5 מ״מ של מהלך המשקולת מחליקה מהפין, הקפיץ יורה אותה על הבוכנה, וכל המכה מתרכזת בנקודת קרביד זעירה אחת. זכוכית צד מחוסמת נמצאת במתח פנימי, ולכן פגיעה בנקודה אחת מפרקת את כל החלון לחתיכות קטנות. אין צורך להניף את היד, כך שזה עובד גם במקום צפוף. המהלך והחלקים הפנימיים מצוירים כדי להמחיש את אופן הפעולה ולא נמדדו מהמוצר עצמו. השמשה הקדמית עשויה זכוכית רבודה ולא תישבר כך.",
  body: `<div class="wb-wrap"><div class="wb-swatches" role="radiogroup" aria-label="צבע">${SWATCHES}</div><div class="iso-stage" tabindex="0" role="slider" aria-label="מנפץ חלונות: מקשי החצים לוחצים אותו אל הזכוכית" aria-valuemin="0" aria-valuemax="${LIFT + TRAVEL}" aria-valuenow="0">${svg}</div></div>`,
});

const name = theme === "light" ? "window-breaker-light.html" : "window-breaker.html";
writeFileSync(join(HERE, name), k.pageHtml({ title: "מנפץ חלונות עם קפיץ", theme, body: plateBody, script: kitScript() + live + FINISH_JS }).replace('<html lang="en">', '<html lang="he" dir="rtl">').replace("</head>", "<style>[dir=rtl] .iso *{letter-spacing:0!important}" + FINISH_CSS + "</style></head>"));
console.log("wrote", name);
