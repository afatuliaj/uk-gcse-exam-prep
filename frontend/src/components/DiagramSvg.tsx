import React from 'react';
import { View } from 'react-native';
import Svg, { Circle, Line, Path, Polygon, Rect, Text as SvgText } from 'react-native-svg';

import { colors } from '../theme';
import { DiagramSpec } from '../types';

const STROKE = colors.text;
const ACCENT = colors.primaryLight;
const LABEL = 13;

interface Drawing {
  w: number;
  h: number;
  el: React.ReactNode;
}

function rectangle(p: Record<string, any>): Drawing {
  const width = Number(p.width) || 10;
  const height = Number(p.height) || 6;
  const unit = p.unit ? ` ${p.unit}` : '';
  const s = 150 / Math.max(width, height);
  const rw = Math.max(60, width * s);
  const rh = Math.max(40, height * s);
  const padX = 46;
  const padY = 26;
  const x = padX;
  const y = padY;
  return {
    w: rw + padX + 24,
    h: rh + padY + 34,
    el: (
      <>
        <Rect x={x} y={y} width={rw} height={rh} fill="none" stroke={STROKE} strokeWidth={2} />
        <SvgText x={x + rw / 2} y={y + rh + 22} fontSize={LABEL} fill={STROKE} textAnchor="middle">
          {`${width}${unit}`}
        </SvgText>
        <SvgText x={x - 8} y={y + rh / 2 + 4} fontSize={LABEL} fill={STROKE} textAnchor="end">
          {`${height}${unit}`}
        </SvgText>
      </>
    ),
  };
}

function rightTriangle(p: Record<string, any>): Drawing {
  const unit = p.unit ? ` ${p.unit}` : '';
  const base = Number(p.base) || 4; // visual scale only
  const height = Number(p.height) || 3;
  const s = 150 / Math.max(base, height);
  const tb = Math.max(70, base * s);
  const th = Math.max(55, height * s);
  const padX = 46;
  const padY = 26;
  const ax = padX;
  const ay = padY + th; // right-angle corner (bottom-left)
  const bx = padX;
  const by = padY; // top
  const cx = padX + tb;
  const cy = padY + th; // bottom-right
  // A side/angle value may be a number, or "?" for the unknown. undefined = not labelled.
  const hypVal = p.hyp !== undefined ? p.hyp : p.unknown === 'hypotenuse' ? '?' : undefined;
  const fmt = (v: any) => (v === '?' ? '?' : `${v}${unit}`);
  const isQ = (v: any) => v === '?';
  const H = Math.sqrt(tb * tb + th * th);
  const els: React.ReactNode[] = [
    <Polygon key="tri" points={`${ax},${ay} ${bx},${by} ${cx},${cy}`} fill="none" stroke={STROKE} strokeWidth={2} />,
    <Path key="ra" d={`M${ax} ${ay - 12} h12 v12`} fill="none" stroke={ACCENT} strokeWidth={2} />,
  ];
  if (p.base !== undefined)
    els.push(<SvgText key="b" x={ax + tb / 2} y={ay + 22} fontSize={LABEL} fill={isQ(p.base) ? ACCENT : STROKE} textAnchor="middle">{fmt(p.base)}</SvgText>);
  if (p.height !== undefined)
    els.push(<SvgText key="h" x={ax - 8} y={ay - th / 2 + 4} fontSize={LABEL} fill={isQ(p.height) ? ACCENT : STROKE} textAnchor="end">{fmt(p.height)}</SvgText>);
  if (hypVal !== undefined)
    els.push(<SvgText key="hy" x={ax + tb / 2 + 10} y={ay - th / 2 - 3} fontSize={LABEL} fill={isQ(hypVal) ? ACCENT : STROKE} textAnchor="start">{fmt(hypVal)}</SvgText>);
  if (p.angle !== undefined) {
    // angle marker at the bottom-right vertex C, between the base and the hypotenuse
    const p1x = cx - 20;
    const p1y = cy;
    const p2x = cx + (20 * (bx - cx)) / H;
    const p2y = cy + (20 * (by - cy)) / H;
    els.push(<Path key="ang" d={`M${p1x} ${p1y} A 20 20 0 0 1 ${p2x} ${p2y}`} fill="none" stroke={ACCENT} strokeWidth={1.5} />);
    els.push(
      <SvgText key="al" x={cx - 30} y={cy - 8} fontSize={LABEL} fill={ACCENT} textAnchor="end">
        {isQ(p.angle) ? 'x' : `${p.angle}°`}
      </SvgText>,
    );
  }
  return { w: tb + padX + 34, h: th + padY + 34, el: <>{els}</> };
}

function circle(p: Record<string, any>): Drawing {
  const radius = Number(p.radius) || 5;
  const unit = p.unit ? ` ${p.unit}` : '';
  const R = 60;
  const pad = 30;
  const cx = R + pad;
  const cy = R + pad;
  return {
    w: 2 * (R + pad),
    h: 2 * (R + pad),
    el: (
      <>
        <Circle cx={cx} cy={cy} r={R} fill="none" stroke={STROKE} strokeWidth={2} />
        <Line x1={cx} y1={cy} x2={cx + R} y2={cy} stroke={ACCENT} strokeWidth={2} />
        <Circle cx={cx} cy={cy} r={3} fill={STROKE} />
        <SvgText x={cx + R / 2} y={cy - 8} fontSize={LABEL} fill={STROKE} textAnchor="middle">
          {`r = ${radius}${unit}`}
        </SvgText>
      </>
    ),
  };
}

function triangle(p: Record<string, any>): Drawing {
  const unit = p.unit ? ` ${p.unit}` : '';
  const ax = 34;
  const ay = 150;
  const bx = 214;
  const by = 150;
  const cx = 100;
  const cy = 34;
  const L = p.labels || {};
  const els: React.ReactNode[] = [
    <Polygon key="t" points={`${ax},${ay} ${bx},${by} ${cx},${cy}`} fill="none" stroke={STROKE} strokeWidth={2} />,
    <SvgText key="A" x={ax - 11} y={ay + 6} fontSize={12} fontWeight="600" fill={STROKE}>A</SvgText>,
    <SvgText key="B" x={bx + 4} y={by + 6} fontSize={12} fontWeight="600" fill={STROKE}>B</SvgText>,
    <SvgText key="C" x={cx - 4} y={cy - 6} fontSize={12} fontWeight="600" fill={STROKE}>C</SvgText>,
  ];
  if (L.ab) els.push(<SvgText key="ab" x={(ax + bx) / 2} y={ay + 20} fontSize={LABEL} fill={STROKE} textAnchor="middle">{`${L.ab}${unit}`}</SvgText>);
  if (L.ac) els.push(<SvgText key="ac" x={(ax + cx) / 2 - 10} y={(ay + cy) / 2} fontSize={LABEL} fill={STROKE} textAnchor="end">{`${L.ac}${unit}`}</SvgText>);
  if (L.bc) els.push(<SvgText key="bc" x={(bx + cx) / 2 + 8} y={(by + cy) / 2} fontSize={LABEL} fill={STROKE} textAnchor="start">{`${L.bc}${unit}`}</SvgText>);
  // Angle labels at each vertex. `angles: {a,b,c}` (number or "?"), or legacy `angle` = angle at A.
  const ang = p.angles || (p.angle !== undefined ? { a: p.angle } : {});
  const angFmt = (v: any) => (v === '?' ? 'x' : `${v}°`);
  if (ang.a !== undefined) els.push(<SvgText key="anga" x={ax + 22} y={ay - 9} fontSize={LABEL} fill={ACCENT} textAnchor="start">{angFmt(ang.a)}</SvgText>);
  if (ang.b !== undefined) els.push(<SvgText key="angb" x={bx - 22} y={ay - 9} fontSize={LABEL} fill={ACCENT} textAnchor="end">{angFmt(ang.b)}</SvgText>);
  if (ang.c !== undefined) els.push(<SvgText key="angc" x={cx} y={cy + 24} fontSize={LABEL} fill={ACCENT} textAnchor="middle">{angFmt(ang.c)}</SvgText>);
  return { w: 244, h: 176, el: <>{els}</> };
}

function coordinateGrid(p: Record<string, any>): Drawing {
  const points: any[] = p.points || [];
  const lines: any[] = p.lines || [];
  // Auto-fit the axis range to whatever the question plots (origin always shown).
  const xs = [0];
  const ys = [0];
  points.forEach((pt) => {
    xs.push(Number(pt.x));
    ys.push(Number(pt.y));
  });
  lines.forEach((ln) => {
    xs.push(Number(ln.from[0]), Number(ln.to[0]));
    ys.push(Number(ln.from[1]), Number(ln.to[1]));
  });
  const xmin = Math.floor(Math.min(...xs)) - 1;
  const xmax = Math.ceil(Math.max(...xs)) + 1;
  const ymin = Math.floor(Math.min(...ys)) - 1;
  const ymax = Math.ceil(Math.max(...ys)) + 1;
  const spanX = xmax - xmin;
  const spanY = ymax - ymin;
  const u = Math.min(24, Math.max(7, 150 / Math.max(spanX, spanY)));
  const pad = 20;
  const toPx = (x: number, y: number): [number, number] => [pad + (x - xmin) * u, pad + (ymax - y) * u];
  const [ox0] = toPx(0, ymin);
  const [, oy0] = toPx(xmin, 0);
  const gridW = spanX * u;
  const gridH = spanY * u;
  const showTicks = Math.max(spanX, spanY) <= 12;
  const els: React.ReactNode[] = [];
  for (let gx = xmin; gx <= xmax; gx++) {
    const [px] = toPx(gx, 0);
    els.push(<Line key={`v${gx}`} x1={px} y1={pad} x2={px} y2={pad + gridH} stroke="#e4e1d8" strokeWidth={1} />);
  }
  for (let gy = ymin; gy <= ymax; gy++) {
    const [, py] = toPx(0, gy);
    els.push(<Line key={`h${gy}`} x1={pad} y1={py} x2={pad + gridW} y2={py} stroke="#e4e1d8" strokeWidth={1} />);
  }
  // axes through the origin
  els.push(<Line key="xa" x1={pad} y1={oy0} x2={pad + gridW} y2={oy0} stroke={STROKE} strokeWidth={1.5} />);
  els.push(<Line key="ya" x1={ox0} y1={pad} x2={ox0} y2={pad + gridH} stroke={STROKE} strokeWidth={1.5} />);
  if (showTicks) {
    for (let gx = xmin + 1; gx < xmax; gx++) {
      if (gx === 0) continue;
      const [px] = toPx(gx, 0);
      els.push(<SvgText key={`tx${gx}`} x={px} y={oy0 + 12} fontSize={8} fill={colors.textMuted} textAnchor="middle">{gx}</SvgText>);
    }
    for (let gy = ymin + 1; gy < ymax; gy++) {
      if (gy === 0) continue;
      const [, py] = toPx(0, gy);
      els.push(<SvgText key={`ty${gy}`} x={ox0 - 5} y={py + 3} fontSize={8} fill={colors.textMuted} textAnchor="end">{gy}</SvgText>);
    }
  }
  lines.forEach((ln: any, i: number) => {
    const [x1, y1] = toPx(ln.from[0], ln.from[1]);
    const [x2, y2] = toPx(ln.to[0], ln.to[1]);
    els.push(<Line key={`l${i}`} x1={x1} y1={y1} x2={x2} y2={y2} stroke={ACCENT} strokeWidth={2} />);
  });
  points.forEach((pt: any, i: number) => {
    const [x, y] = toPx(pt.x, pt.y);
    els.push(<Circle key={`p${i}`} cx={x} cy={y} r={4} fill={ACCENT} />);
    if (pt.label !== undefined && pt.label !== null && pt.label !== '') {
      const right = x > pad + gridW / 2; // flip label inward near the right/top edges
      const up = y < pad + 14;
      els.push(
        <SvgText key={`pl${i}`} x={right ? x - 6 : x + 6} y={up ? y + 14 : y - 6} fontSize={11} fontWeight="600" textAnchor={right ? 'end' : 'start'} fill={STROKE}>
          {`${pt.label}(${pt.x}, ${pt.y})`}
        </SvgText>,
      );
    }
  });
  return { w: gridW + pad * 2 + 10, h: gridH + pad * 2, el: <>{els}</> };
}

function angle(p: Record<string, any>): Drawing {
  const deg = Number(p.degrees) || 50;
  const cx = 40;
  const cy = 128;
  const r = 96;
  const rad = (deg * Math.PI) / 180;
  const x2 = cx + r * Math.cos(-rad);
  const y2 = cy + r * Math.sin(-rad);
  return {
    w: 190,
    h: 150,
    el: (
      <>
        <Line x1={cx} y1={cy} x2={cx + r} y2={cy} stroke={STROKE} strokeWidth={2} />
        <Line x1={cx} y1={cy} x2={x2} y2={y2} stroke={STROKE} strokeWidth={2} />
        <Path d={`M${cx + 26} ${cy} A 26 26 0 0 0 ${cx + 26 * Math.cos(-rad)} ${cy + 26 * Math.sin(-rad)}`} fill="none" stroke={ACCENT} strokeWidth={1.6} />
        <SvgText x={cx + 42} y={cy - 12} fontSize={LABEL} fill={ACCENT}>{p.unknown ? 'x' : `${deg}°`}</SvgText>
      </>
    ),
  };
}

function cuboid(p: Record<string, any>): Drawing {
  const w = Number(p.width) || 4;
  const h = Number(p.height) || 5;
  const d = Number(p.depth) || 8;
  const unit = p.unit ? ` ${p.unit}` : '';
  const fx = 30;
  const fy = 66;
  const fw = 104;
  const fh = 70;
  const dx = 42;
  const dy = 34;
  const ln = (a: number[], b: number[], dash?: boolean, key?: string) => (
    <Line key={key} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={STROKE} strokeWidth={1.8} strokeDasharray={dash ? '4 3' : undefined} />
  );
  const F = { tl: [fx, fy], tr: [fx + fw, fy], br: [fx + fw, fy + fh], bl: [fx, fy + fh] };
  const B = { tl: [fx + dx, fy - dy], tr: [fx + fw + dx, fy - dy], br: [fx + fw + dx, fy + fh - dy], bl: [fx + dx, fy + fh - dy] };
  return {
    w: fx + fw + dx + 28,
    h: fy + fh + 26,
    el: (
      <>
        <Rect x={fx} y={fy} width={fw} height={fh} fill="none" stroke={STROKE} strokeWidth={1.8} />
        {ln(F.tl, B.tl, false, 'e1')}
        {ln(F.tr, B.tr, false, 'e2')}
        {ln(F.br, B.br, false, 'e3')}
        {ln(B.tl, B.tr, false, 'e4')}
        {ln(B.tr, B.br, false, 'e5')}
        {ln(F.bl, B.bl, true, 'e6')}
        {ln(B.tl, B.bl, true, 'e7')}
        {ln(B.bl, B.br, true, 'e8')}
        <SvgText x={fx + fw / 2} y={fy + fh + 18} fontSize={LABEL} fill={STROKE} textAnchor="middle">{`${w}${unit}`}</SvgText>
        <SvgText x={fx - 8} y={fy + fh / 2 + 4} fontSize={LABEL} fill={STROKE} textAnchor="end">{`${h}${unit}`}</SvgText>
        <SvgText x={(F.tr[0] + B.tr[0]) / 2 + 6} y={(F.tr[1] + B.tr[1]) / 2 - 2} fontSize={LABEL} fill={STROKE} textAnchor="start">{`${d}${unit}`}</SvgText>
      </>
    ),
  };
}

function sector(p: Record<string, any>): Drawing {
  const radius = Number(p.radius) || 5;
  const deg = Math.min(Math.max(Number(p.angle) || 60, 10), 330);
  const unit = p.unit ? ` ${p.unit}` : '';
  const R = 66;
  const pad = 30;
  const cx = pad + 4;
  const cy = pad + R;
  const rad = (deg * Math.PI) / 180;
  const ax = cx + R;
  const ay = cy;
  const bx = cx + R * Math.cos(-rad);
  const by = cy + R * Math.sin(-rad);
  const largeArc = deg > 180 ? 1 : 0;
  const d = `M${cx} ${cy} L${ax} ${ay} A ${R} ${R} 0 ${largeArc} 0 ${bx} ${by} Z`;
  const midR = (deg / 2) * (Math.PI / 180);
  return {
    w: cx + R + 46,
    h: R + pad * 2,
    el: (
      <>
        <Path d={d} fill={colors.primarySoft} stroke={STROKE} strokeWidth={1.8} />
        <SvgText x={(cx + ax) / 2} y={cy + 16} fontSize={LABEL} fill={STROKE} textAnchor="middle">{`${radius}${unit}`}</SvgText>
        <SvgText x={cx + 26 * Math.cos(-midR)} y={cy + 26 * Math.sin(-midR) + 4} fontSize={12} fill={ACCENT} textAnchor="middle">{p.unknown ? 'θ' : `${deg}°`}</SvgText>
      </>
    ),
  };
}

function polygon(p: Record<string, any>): Drawing {
  const n = Math.min(Math.max(Number(p.sides) || 5, 3), 12);
  const unit = p.unit ? ` ${p.unit}` : '';
  const R = 62;
  const pad = 28;
  const cx = R + pad;
  const cy = R + pad;
  const off = n % 2 === 0 ? Math.PI / n : 0; // even n → flat top/bottom; odd n → point up
  const pts: [number, number][] = [];
  for (let i = 0; i < n; i++) {
    const a = -Math.PI / 2 + off + (i * 2 * Math.PI) / n;
    pts.push([cx + R * Math.cos(a), cy + R * Math.sin(a)]);
  }
  const ptsStr = pts.map((q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(' ');
  const els: React.ReactNode[] = [
    <Polygon key="poly" points={ptsStr} fill="none" stroke={STROKE} strokeWidth={2} />,
  ];
  if (p.side) {
    // label the bottom-most edge
    let lo = 0;
    for (let i = 1; i < n; i++) if (pts[i][1] > pts[lo][1]) lo = i;
    const a = pts[lo];
    const b = pts[(lo + 1) % n];
    els.push(
      <SvgText key="side" x={(a[0] + b[0]) / 2} y={Math.max(a[1], b[1]) + 16} fontSize={LABEL} fill={STROKE} textAnchor="middle">
        {`${p.side}${unit}`}
      </SvgText>,
    );
  }
  return { w: 2 * (R + pad), h: 2 * (R + pad) + (p.side ? 12 : 0), el: <>{els}</> };
}

// ------------------------------------------------------ statistics charts ---

const GRID = '#eceade';

/** Round an axis maximum up to a readable value and return its tick step. */
function niceMax(v: number): [number, number] {
  if (v <= 0) return [1, 1];
  const mag = 10 ** Math.floor(Math.log10(v));
  for (const m of [1, 2, 2.5, 5, 10]) {
    const top = m * mag;
    if (top >= v) return [top, top / (m === 2.5 ? 5 : m === 1 ? 5 : m === 2 ? 4 : 5)];
  }
  return [10 * mag, 2 * mag];
}

/** Shared plot frame: axes, horizontal gridlines and y-axis numbers. */
function frame(x0: number, y0: number, w: number, h: number, top: number, step: number, xLabel?: string, yLabel?: string) {
  const els: React.ReactNode[] = [];
  for (let v = 0; v <= top + 1e-9; v += step) {
    const y = y0 - (v / top) * h;
    els.push(<Line key={`g${v}`} x1={x0} y1={y} x2={x0 + w} y2={y} stroke={GRID} strokeWidth={1} />);
    els.push(
      <SvgText key={`gl${v}`} x={x0 - 6} y={y + 3.5} fontSize={9} fill={colors.textMuted} textAnchor="end">
        {Number.isInteger(v) ? v : v.toFixed(1)}
      </SvgText>,
    );
  }
  els.push(<Line key="ya" x1={x0} y1={y0 - h} x2={x0} y2={y0} stroke={STROKE} strokeWidth={1.5} />);
  els.push(<Line key="xa" x1={x0} y1={y0} x2={x0 + w} y2={y0} stroke={STROKE} strokeWidth={1.5} />);
  if (xLabel) els.push(<SvgText key="xl" x={x0 + w / 2} y={y0 + 34} fontSize={10.5} fill={colors.textMuted} textAnchor="middle">{xLabel}</SvgText>);
  if (yLabel)
    els.push(
      <SvgText key="yl" x={x0 - 32} y={y0 - h / 2} fontSize={10.5} fill={colors.textMuted} textAnchor="middle" transform={`rotate(-90, ${x0 - 32}, ${y0 - h / 2})`}>
        {yLabel}
      </SvgText>,
    );
  return els;
}

function barChart(p: Record<string, any>): Drawing {
  const cats: string[] = (p.categories || []).map(String);
  const vals: number[] = (p.values || []).map(Number);
  const n = Math.max(cats.length, vals.length) || 1;
  const x0 = 44;
  const plotW = 232;
  const plotH = 140;
  const y0 = plotH + 18;
  const [top, step] = niceMax(Math.max(...vals, 1));
  const slot = plotW / n;
  const bw = Math.min(slot * 0.62, 40);
  const els = frame(x0, y0, plotW, plotH, top, step, p.x_label, p.y_label);
  vals.forEach((v, i) => {
    const h = (v / top) * plotH;
    const x = x0 + slot * i + (slot - bw) / 2;
    els.push(<Rect key={`b${i}`} x={x} y={y0 - h} width={bw} height={h} fill={colors.primarySoft} stroke={colors.primaryDark} strokeWidth={1.4} />);
    els.push(
      <SvgText key={`c${i}`} x={x + bw / 2} y={y0 + 14} fontSize={9.5} fill={STROKE} textAnchor="middle">
        {cats[i] ?? ''}
      </SvgText>,
    );
  });
  return { w: x0 + plotW + 14, h: y0 + 44, el: <>{els}</> };
}

function histogram(p: Record<string, any>): Drawing {
  const bars: any[] = p.bars || [];
  const x0 = 46;
  const plotW = 226;
  const plotH = 140;
  const y0 = plotH + 18;
  const lo = Math.min(...bars.map((b) => Number(b.from)));
  const hi = Math.max(...bars.map((b) => Number(b.to)));
  const span = hi - lo || 1;
  const dens = bars.map((b) => Number(b.frequency) / (Number(b.to) - Number(b.from)));
  const [top, step] = niceMax(Math.max(...dens, 1));
  const els = frame(x0, y0, plotW, plotH, top, step, p.x_label || 'x', p.y_label || 'Frequency density');
  bars.forEach((b, i) => {
    const bx = x0 + ((Number(b.from) - lo) / span) * plotW;
    const bw = ((Number(b.to) - Number(b.from)) / span) * plotW;
    const h = (dens[i] / top) * plotH;
    els.push(<Rect key={`h${i}`} x={bx} y={y0 - h} width={bw} height={h} fill={colors.primarySoft} stroke={colors.primaryDark} strokeWidth={1.4} />);
  });
  // x-axis boundary labels
  const bounds = [lo, ...bars.map((b) => Number(b.to))];
  bounds.forEach((v, i) => {
    const x = x0 + ((v - lo) / span) * plotW;
    els.push(<SvgText key={`bx${i}`} x={x} y={y0 + 13} fontSize={9} fill={colors.textMuted} textAnchor="middle">{v}</SvgText>);
  });
  return { w: x0 + plotW + 14, h: y0 + 44, el: <>{els}</> };
}

function scatterPlot(p: Record<string, any>): Drawing {
  const pts: number[][] = (p.points || []).map((q: any) => [Number(q[0]), Number(q[1])]);
  const x0 = 46;
  const plotW = 226;
  const plotH = 148;
  const y0 = plotH + 18;
  const xs = pts.map((q) => q[0]);
  const ys = pts.map((q) => q[1]);
  const xlo = Math.min(...xs);
  const xhi = Math.max(...xs);
  const [ytop, ystep] = niceMax(Math.max(...ys, 1));
  const xspan = xhi - xlo || 1;
  const px = (x: number) => x0 + ((x - xlo) / xspan) * plotW * 0.94 + plotW * 0.03;
  const py = (y: number) => y0 - (y / ytop) * plotH;
  const els = frame(x0, y0, plotW, plotH, ytop, ystep, p.x_label, p.y_label);
  if (p.line_of_best_fit && pts.length > 1) {
    const n = pts.length;
    const mx = xs.reduce((a, b) => a + b, 0) / n;
    const my = ys.reduce((a, b) => a + b, 0) / n;
    const den = xs.reduce((a, x) => a + (x - mx) ** 2, 0) || 1;
    const m = pts.reduce((a, [x, y]) => a + (x - mx) * (y - my), 0) / den;
    const c = my - m * mx;
    els.push(<Line key="lobf" x1={px(xlo)} y1={py(m * xlo + c)} x2={px(xhi)} y2={py(m * xhi + c)} stroke={ACCENT} strokeWidth={1.8} />);
  }
  pts.forEach(([x, y], i) => els.push(<Circle key={`p${i}`} cx={px(x)} cy={py(y)} r={3.2} fill={colors.primaryDark} />));
  [xlo, xhi].forEach((v, i) =>
    els.push(<SvgText key={`xt${i}`} x={px(v)} y={y0 + 13} fontSize={9} fill={colors.textMuted} textAnchor="middle">{v}</SvgText>),
  );
  return { w: x0 + plotW + 14, h: y0 + 44, el: <>{els}</> };
}

function cumulativeFrequency(p: Record<string, any>): Drawing {
  const pts: number[][] = (p.points || []).map((q: any) => [Number(q[0]), Number(q[1])]);
  const x0 = 46;
  const plotW = 226;
  const plotH = 148;
  const y0 = plotH + 18;
  const xs = pts.map((q) => q[0]);
  const xlo = Math.min(...xs, 0);
  const xhi = Math.max(...xs);
  const [ytop, ystep] = niceMax(Math.max(...pts.map((q) => q[1]), 1));
  const span = xhi - xlo || 1;
  const px = (x: number) => x0 + ((x - xlo) / span) * plotW;
  const py = (y: number) => y0 - (y / ytop) * plotH;
  const els = frame(x0, y0, plotW, plotH, ytop, ystep, p.x_label, p.y_label || 'Cumulative frequency');
  const d = pts.map(([x, y], i) => `${i === 0 ? 'M' : 'L'}${px(x).toFixed(1)} ${py(y).toFixed(1)}`).join(' ');
  els.push(<Path key="cf" d={d} fill="none" stroke={ACCENT} strokeWidth={2.2} />);
  pts.forEach(([x, y], i) => els.push(<Circle key={`cp${i}`} cx={px(x)} cy={py(y)} r={2.6} fill={colors.primaryDark} />));
  [xlo, xhi].forEach((v, i) =>
    els.push(<SvgText key={`cx${i}`} x={px(v)} y={y0 + 13} fontSize={9} fill={colors.textMuted} textAnchor="middle">{v}</SvgText>),
  );
  return { w: x0 + plotW + 14, h: y0 + 44, el: <>{els}</> };
}

function boxPlot(p: Record<string, any>): Drawing {
  const plots: any[] = p.plots || [{ min: p.min, lq: p.lq, median: p.median, uq: p.uq, max: p.max, label: p.label }];
  const x0 = 40;
  const plotW = 224;
  const all = plots.flatMap((b) => [Number(b.min), Number(b.max)]);
  const lo = Math.min(...all);
  const hi = Math.max(...all);
  const span = hi - lo || 1;
  const pad = span * 0.08;
  const sx = (v: number) => x0 + ((v - (lo - pad)) / (span + 2 * pad)) * plotW;
  const rowH = 54;
  const top = 16;
  const els: React.ReactNode[] = [];
  plots.forEach((b, i) => {
    const cy = top + rowH * i + 20;
    const bh = 26;
    const mn = sx(Number(b.min));
    const lq = sx(Number(b.lq));
    const md = sx(Number(b.median));
    const uq = sx(Number(b.uq));
    const mx = sx(Number(b.max));
    els.push(<Line key={`w${i}`} x1={mn} y1={cy} x2={mx} y2={cy} stroke={STROKE} strokeWidth={1.4} />);
    els.push(<Line key={`wl${i}`} x1={mn} y1={cy - 9} x2={mn} y2={cy + 9} stroke={STROKE} strokeWidth={1.6} />);
    els.push(<Line key={`wr${i}`} x1={mx} y1={cy - 9} x2={mx} y2={cy + 9} stroke={STROKE} strokeWidth={1.6} />);
    els.push(<Rect key={`bx${i}`} x={lq} y={cy - bh / 2} width={Math.max(uq - lq, 1)} height={bh} fill={colors.primarySoft} stroke={STROKE} strokeWidth={1.6} />);
    els.push(<Line key={`md${i}`} x1={md} y1={cy - bh / 2} x2={md} y2={cy + bh / 2} stroke={colors.primaryDark} strokeWidth={2.2} />);
    if (b.label) els.push(<SvgText key={`lb${i}`} x={x0} y={cy - bh / 2 - 7} fontSize={10} fill={colors.textMuted}>{String(b.label)}</SvgText>);
  });
  const axisY = top + rowH * plots.length + 6;
  els.push(<Line key="ax" x1={x0} y1={axisY} x2={x0 + plotW} y2={axisY} stroke={STROKE} strokeWidth={1.4} />);
  const ticks = 5;
  for (let i = 0; i <= ticks; i++) {
    const v = lo - pad + ((span + 2 * pad) * i) / ticks;
    const x = sx(v);
    els.push(<Line key={`t${i}`} x1={x} y1={axisY} x2={x} y2={axisY + 4} stroke={STROKE} strokeWidth={1} />);
    els.push(<SvgText key={`tl${i}`} x={x} y={axisY + 15} fontSize={9} fill={colors.textMuted} textAnchor="middle">{Math.round(v)}</SvgText>);
  }
  if (p.x_label) els.push(<SvgText key="xl" x={x0 + plotW / 2} y={axisY + 31} fontSize={10.5} fill={colors.textMuted} textAnchor="middle">{p.x_label}</SvgText>);
  return { w: x0 + plotW + 16, h: axisY + (p.x_label ? 40 : 24), el: <>{els}</> };
}

function pieChart(p: Record<string, any>): Drawing {
  const cats: string[] = (p.categories || []).map(String);
  const vals: number[] = (p.values || []).map(Number);
  const total = vals.reduce((a, b) => a + b, 0) || 1;
  const R = 62;
  const cx = R + 16;
  const cy = R + 16;
  const FILLS = [colors.primarySoft, '#cfe9d8', '#a9d8bd', '#83c7a2', colors.track, '#dcd7cb'];
  const els: React.ReactNode[] = [];
  let a0 = -Math.PI / 2;
  vals.forEach((v, i) => {
    const a1 = a0 + (v / total) * 2 * Math.PI;
    const large = a1 - a0 > Math.PI ? 1 : 0;
    const x1 = cx + R * Math.cos(a0);
    const y1 = cy + R * Math.sin(a0);
    const x2 = cx + R * Math.cos(a1);
    const y2 = cy + R * Math.sin(a1);
    els.push(
      <Path key={`s${i}`} d={`M${cx} ${cy} L${x1.toFixed(1)} ${y1.toFixed(1)} A ${R} ${R} 0 ${large} 1 ${x2.toFixed(1)} ${y2.toFixed(1)} Z`} fill={FILLS[i % FILLS.length]} stroke={STROKE} strokeWidth={1.4} />,
    );
    a0 = a1;
  });
  // legend
  const lx = 2 * R + 30;
  cats.forEach((c, i) => {
    const ly = 22 + i * 19;
    els.push(<Rect key={`lg${i}`} x={lx} y={ly - 9} width={11} height={11} fill={FILLS[i % FILLS.length]} stroke={STROKE} strokeWidth={1} />);
    els.push(
      <SvgText key={`lt${i}`} x={lx + 17} y={ly} fontSize={10.5} fill={STROKE}>
        {`${c} (${vals[i]})`}
      </SvgText>,
    );
  });
  return { w: lx + 120, h: Math.max(2 * (R + 16), 22 + cats.length * 19 + 10), el: <>{els}</> };
}

/** Probability tree, or a frequency tree when `counts` is true. Two stages. */
function treeDiagram(p: Record<string, any>): Drawing {
  const first: any[] = p.first || [];
  const second: any[][] = p.second || [];
  const counts = p.counts === true;
  const n1 = first.length || 2;
  const n2 = second[0]?.length || 0;
  const leaves = n2 ? n1 * n2 : n1;
  const rowH = 34;
  const H = Math.max(leaves * rowH + 26, 110);
  const xRoot = 16;
  const x1 = n2 ? 118 : 190;
  const x2 = 242;
  const els: React.ReactNode[] = [];
  const yRoot = H / 2;
  const yOf = (i: number, total: number) => 20 + ((i + 0.5) * (H - 34)) / total;
  const branch = (ax: number, ay: number, bx: number, by: number, label: string, value: any, key: string) => {
    els.push(<Line key={`${key}l`} x1={ax} y1={ay} x2={bx} y2={by} stroke={STROKE} strokeWidth={1.5} />);
    if (value !== undefined && value !== null && value !== '')
      els.push(
        <SvgText key={`${key}p`} x={(ax + bx) / 2} y={(ay + by) / 2 - 4} fontSize={10} fill={ACCENT} textAnchor="middle">
          {String(value)}
        </SvgText>,
      );
    els.push(
      <SvgText key={`${key}t`} x={bx + 5} y={by + 3.5} fontSize={10.5} fontWeight="600" fill={STROKE}>
        {label}
      </SvgText>,
    );
  };
  if (counts && p.total !== undefined) {
    els.push(<SvgText key="root" x={xRoot} y={yRoot + 3.5} fontSize={10.5} fontWeight="600" fill={STROKE}>{String(p.total)}</SvgText>);
  }
  first.forEach((b, i) => {
    const y1 = n2 ? yOf(i, n1) : yOf(i, n1);
    branch(xRoot + (counts ? 22 : 6), yRoot, x1, y1, String(b.label ?? ''), b.p ?? b.n, `f${i}`);
    (second[i] || []).forEach((c: any, j: number) => {
      const yl = yOf(i * n2 + j, leaves);
      branch(x1 + 26, y1, x2, yl, String(c.label ?? ''), c.p ?? c.n, `s${i}${j}`);
    });
  });
  return { w: (n2 ? x2 : x1) + 74, h: H, el: <>{els}</> };
}

/** Venn diagram with 2 or 3 sets; region values are printed inside. */
function venn(p: Record<string, any>): Drawing {
  const sets: string[] = (p.sets || ['A', 'B']).map(String);
  const r: Record<string, any> = p.regions || {};
  const three = sets.length >= 3;
  const W = three ? 250 : 250;
  const H = three ? 210 : 170;
  const R = three ? 58 : 62;
  const els: React.ReactNode[] = [];
  els.push(<Rect key="uni" x={6} y={6} width={W - 12} height={H - 12} fill="none" stroke={STROKE} strokeWidth={1.3} />);
  els.push(<SvgText key="unil" x={13} y={19} fontSize={10.5} fill={colors.textMuted}>{p.universal_label || 'ξ'}</SvgText>);
  const txt = (k: string, x: number, y: number) =>
    r[k] !== undefined ? els.push(<SvgText key={`r${k}`} x={x} y={y} fontSize={12} fontWeight="600" fill={colors.primaryDark} textAnchor="middle">{String(r[k])}</SvgText>) : null;
  if (!three) {
    const cxA = 96;
    const cxB = 154;
    const cy = H / 2 + 4;
    els.push(<Circle key="cA" cx={cxA} cy={cy} r={R} fill="none" stroke={STROKE} strokeWidth={1.6} />);
    els.push(<Circle key="cB" cx={cxB} cy={cy} r={R} fill="none" stroke={STROKE} strokeWidth={1.6} />);
    els.push(<SvgText key="lA" x={cxA - R + 6} y={cy - R + 2} fontSize={12} fontWeight="700" fill={STROKE}>{sets[0]}</SvgText>);
    els.push(<SvgText key="lB" x={cxB + R - 14} y={cy - R + 2} fontSize={12} fontWeight="700" fill={STROKE}>{sets[1]}</SvgText>);
    txt(sets[0], cxA - 34, cy + 4);
    txt(sets[1], cxB + 34, cy + 4);
    txt(sets[0] + sets[1], (cxA + cxB) / 2, cy + 4);
    txt('none', W - 26, H - 18);
  } else {
    const cx = W / 2;
    const cyTop = 78;
    const dy = 34;
    const dx = 34;
    const C = [
      [cx, cyTop],
      [cx - dx, cyTop + dy],
      [cx + dx, cyTop + dy],
    ];
    sets.slice(0, 3).forEach((s, i) => {
      els.push(<Circle key={`c${i}`} cx={C[i][0]} cy={C[i][1]} r={R} fill="none" stroke={STROKE} strokeWidth={1.6} />);
    });
    els.push(<SvgText key="l0" x={C[0][0]} y={C[0][1] - R - 4} fontSize={12} fontWeight="700" fill={STROKE} textAnchor="middle">{sets[0]}</SvgText>);
    els.push(<SvgText key="l1" x={C[1][0] - R - 4} y={C[1][1] + R} fontSize={12} fontWeight="700" fill={STROKE} textAnchor="end">{sets[1]}</SvgText>);
    els.push(<SvgText key="l2" x={C[2][0] + R + 4} y={C[2][1] + R} fontSize={12} fontWeight="700" fill={STROKE} textAnchor="start">{sets[2]}</SvgText>);
    txt(sets[0], C[0][0], C[0][1] - 22);
    txt(sets[1], C[1][0] - 26, C[1][1] + 26);
    txt(sets[2], C[2][0] + 26, C[2][1] + 26);
    txt(sets[0] + sets[1], cx - 30, cyTop + 24);
    txt(sets[0] + sets[2], cx + 30, cyTop + 24);
    txt(sets[1] + sets[2], cx, C[1][1] + 34);
    txt(sets[0] + sets[1] + sets[2], cx, cyTop + 42);
    txt('none', W - 26, H - 18);
  }
  return { w: W, h: H, el: <>{els}</> };
}

function stemLeaf(p: Record<string, any>): Drawing {
  const rows: any[] = p.rows || [];
  const rowH = 19;
  const x0 = 26;
  const xBar = 62;
  const top = 22;
  const els: React.ReactNode[] = [];
  els.push(<SvgText key="hs" x={x0 + 12} y={top - 6} fontSize={9.5} fill={colors.textMuted} textAnchor="end">Stem</SvgText>);
  els.push(<SvgText key="hl" x={xBar + 10} y={top - 6} fontSize={9.5} fill={colors.textMuted}>Leaf</SvgText>);
  rows.forEach((r, i) => {
    const y = top + 14 + i * rowH;
    els.push(<SvgText key={`s${i}`} x={xBar - 10} y={y} fontSize={12} fill={STROKE} textAnchor="end">{String(r.stem)}</SvgText>);
    els.push(
      <SvgText key={`l${i}`} x={xBar + 10} y={y} fontSize={12} fill={STROKE} letterSpacing="3">
        {(r.leaves || []).join(' ')}
      </SvgText>,
    );
  });
  const bottom = top + 14 + rows.length * rowH;
  els.push(<Line key="bar" x1={xBar} y1={top - 2} x2={xBar} y2={bottom - 8} stroke={STROKE} strokeWidth={1.4} />);
  if (p.key) els.push(<SvgText key="key" x={x0} y={bottom + 12} fontSize={10} fill={colors.textMuted}>{`Key: ${p.key}`}</SvgText>);
  return { w: 262, h: bottom + (p.key ? 22 : 8), el: <>{els}</> };
}

function twoWayTable(p: Record<string, any>): Drawing {
  const cols: string[] = (p.col_headers || []).map(String);
  const rows: string[] = (p.row_headers || []).map(String);
  const cells: any[][] = p.cells || [];
  const nC = cols.length + 1;
  const nR = rows.length + 1;
  // Columns shrink as they multiply so a 6x6 sample space still fits a phone.
  const cw = Math.max(30, Math.min(74, 280 / Math.max(nC, 2)));
  const ch = cw < 40 ? 22 : 26;
  const fs = cw < 40 ? 9 : 10;
  const x0 = 8;
  const y0 = 10;
  const els: React.ReactNode[] = [];
  for (let i = 0; i <= nC; i++)
    els.push(<Line key={`v${i}`} x1={x0 + i * cw} y1={y0} x2={x0 + i * cw} y2={y0 + nR * ch} stroke={STROKE} strokeWidth={1.2} />);
  for (let j = 0; j <= nR; j++)
    els.push(<Line key={`h${j}`} x1={x0} y1={y0 + j * ch} x2={x0 + nC * cw} y2={y0 + j * ch} stroke={STROKE} strokeWidth={1.2} />);
  const put = (c: number, r: number, s: string, bold = false) =>
    els.push(
      <SvgText key={`t${c}-${r}`} x={x0 + c * cw + cw / 2} y={y0 + r * ch + ch / 2 + fs / 2.6} fontSize={fs} fontWeight={bold ? '700' : '400'} fill={STROKE} textAnchor="middle">
        {s}
      </SvgText>,
    );
  if (p.corner) put(0, 0, String(p.corner), true);
  cols.forEach((c, i) => put(i + 1, 0, c, true));
  rows.forEach((r, j) => put(0, j + 1, r, true));
  cells.forEach((row, j) => row.forEach((v, i) => put(i + 1, j + 1, v === null || v === undefined ? '' : String(v))));
  return { w: x0 * 2 + nC * cw, h: y0 * 2 + nR * ch, el: <>{els}</> };
}

// ---------------------------------------------------------------- science ---

/** Genetics Punnett square: parent1/parent2 genotypes -> 2x2 offspring grid. */
function punnett(p: Record<string, any>): Drawing {
  // Split a genotype into its gene pairs: "Tt" -> [[T,t]], "RrYy" -> [[R,r],[Y,y]].
  const parseG = (g: string, fallback: string) => {
    const s = String(g || fallback).replace(/\s/g, '');
    const pairs: string[][] = [];
    for (let i = 0; i < s.length; i += 2) pairs.push([s.charAt(i), s.charAt(i + 1) || s.charAt(i)]);
    return pairs.length ? pairs : [['T', 't']];
  };
  // Every gamete = one allele from each gene pair (monohybrid -> 2, dihybrid -> 4).
  const gametesOf = (pairs: string[][]): string[] => {
    let out: string[] = [''];
    pairs.forEach((pr) => {
      const next: string[] = [];
      out.forEach((prefix) => pr.forEach((al) => next.push(prefix + al)));
      out = next;
    });
    return out;
  };
  const rank = (c: string) => (c === c.toUpperCase() ? 0 : 1);
  const top = gametesOf(parseG(p.parent1, 'Tt'));
  const side = gametesOf(parseG(p.parent2, 'Tt'));
  // Pair the gametes gene by gene, dominant allele first: RY + ry -> RrYy.
  const combo = (a: string, b: string) => {
    let out = '';
    for (let i = 0; i < Math.max(a.length, b.length); i++) {
      out += [a.charAt(i), b.charAt(i)].filter(Boolean).sort((m, n) => rank(m) - rank(n)).join('');
    }
    return out;
  };
  const cols = top.length;
  const rows = side.length;
  const big = cols > 2 || rows > 2;
  const cell = big ? 46 : 44;
  const fs = big ? 13 : 16;
  const pad = 26;
  const gx = pad + 4;
  const gy = pad + 4;
  const els: React.ReactNode[] = [];
  top.forEach((c, i) =>
    els.push(
      <SvgText key={`th${i}`} x={gx + cell * (i + 1.5)} y={gy + cell * 0.62} fontSize={fs} fontWeight="700" fill={STROKE} textAnchor="middle">
        {c}
      </SvgText>,
    ),
  );
  side.forEach((c, j) =>
    els.push(
      <SvgText key={`sh${j}`} x={gx + cell * 0.5} y={gy + cell * (j + 1.62)} fontSize={fs} fontWeight="700" fill={STROKE} textAnchor="middle">
        {c}
      </SvgText>,
    ),
  );
  // `blank` prints an empty grid for the student to fill in (as real papers do)
  // so the figure never gives away a genotype/ratio/probability answer.
  const blank = p.blank === true;
  side.forEach((rc, j) =>
    top.forEach((cc, i) => {
      const x = gx + cell * (i + 1);
      const y = gy + cell * (j + 1);
      els.push(
        <Rect key={`c${i}${j}`} x={x} y={y} width={cell} height={cell} fill={blank ? colors.surface : colors.primarySoft} stroke={STROKE} strokeWidth={1.5} />,
      );
      if (!blank) {
        els.push(
          <SvgText key={`ct${i}${j}`} x={x + cell / 2} y={y + cell / 2 + fs / 2.6} fontSize={fs} fontWeight="700" fill={colors.primaryDark} textAnchor="middle">
            {combo(cc, rc)}
          </SvgText>,
        );
      }
    }),
  );
  return { w: gx + cell * (cols + 1) + pad, h: gy + cell * (rows + 1) + pad, el: <>{els}</> };
}

/** Chemistry reaction profile: exothermic or endothermic, with Ea and dH. */
function reactionProfile(p: Record<string, any>): Drawing {
  const endo = String(p.type || 'exothermic').toLowerCase().startsWith('endo');
  const W = 286;
  const H = 208;
  const padL = 40;
  const padB = 32;
  const padT = 16;
  const padR = 12;
  const x0 = padL;
  const y0 = H - padB;
  const plotW = W - padL - padR;
  const plotH = H - padB - padT;
  const fr = endo ? 0.22 : 0.58; // reactant energy fraction
  const fp = endo ? 0.58 : 0.20; // product energy fraction
  const yR = y0 - fr * plotH;
  const yP = y0 - fp * plotH;
  const yPeak = y0 - (Math.max(fr, fp) + 0.30) * plotH;
  const xA = x0 + 6;
  const xB = x0 + plotW * 0.26;
  const xM = x0 + plotW * 0.5;
  const xC = x0 + plotW * 0.74;
  const xD = x0 + plotW - 4;
  const d =
    `M${xA} ${yR} L${xB} ${yR}` +
    ` C${xB + 22} ${yR}, ${xM - 26} ${yPeak}, ${xM} ${yPeak}` +
    ` C${xM + 26} ${yPeak}, ${xC - 22} ${yP}, ${xC} ${yP}` +
    ` L${xD} ${yP}`;
  const arrow = (x: number, yTop: number, yBot: number, key: string) => (
    <>
      <Line key={`${key}l`} x1={x} y1={yTop} x2={x} y2={yBot} stroke={ACCENT} strokeWidth={1.4} />
      <Path key={`${key}a`} d={`M${x - 3.5} ${yTop + 6} L${x} ${yTop} L${x + 3.5} ${yTop + 6}`} fill="none" stroke={ACCENT} strokeWidth={1.4} />
      <Path key={`${key}b`} d={`M${x - 3.5} ${yBot - 6} L${x} ${yBot} L${x + 3.5} ${yBot - 6}`} fill="none" stroke={ACCENT} strokeWidth={1.4} />
    </>
  );
  const xEa = xM - 6;
  const xDh = xD - 26;
  return {
    w: W,
    h: H,
    el: (
      <>
        <Line x1={x0} y1={padT - 4} x2={x0} y2={y0} stroke={STROKE} strokeWidth={1.5} />
        <Line x1={x0} y1={y0} x2={x0 + plotW} y2={y0} stroke={STROKE} strokeWidth={1.5} />
        <SvgText x={x0 - 26} y={padT + plotH / 2} fontSize={11} fill={colors.textMuted} textAnchor="middle" transform={`rotate(-90, ${x0 - 26}, ${padT + plotH / 2})`}>
          Energy
        </SvgText>
        <SvgText x={x0 + plotW / 2} y={y0 + 22} fontSize={11} fill={colors.textMuted} textAnchor="middle">
          Progress of reaction
        </SvgText>
        <Line x1={xB} y1={yR} x2={xDh + 14} y2={yR} stroke="#d8d4ca" strokeWidth={1} strokeDasharray="3 3" />
        <Line x1={xM} y1={yPeak} x2={xEa - 16} y2={yPeak} stroke="#d8d4ca" strokeWidth={1} strokeDasharray="3 3" />
        <Path d={d} fill="none" stroke={STROKE} strokeWidth={2.2} />
        {arrow(xEa, yPeak, yR, 'ea')}
        {arrow(xDh, Math.min(yR, yP), Math.max(yR, yP), 'dh')}
        <SvgText x={xEa - 6} y={(yPeak + yR) / 2 + 4} fontSize={12} fill={ACCENT} textAnchor="end">
          {p.activation_energy !== undefined ? `Ea = ${p.activation_energy}` : 'Ea'}
        </SvgText>
        <SvgText x={xDh + 6} y={(yR + yP) / 2 + 4} fontSize={12} fill={ACCENT} textAnchor="start">
          {p.enthalpy_change !== undefined ? `ΔH = ${p.enthalpy_change}` : 'ΔH'}
        </SvgText>
        <SvgText x={xA} y={yR - 8} fontSize={11} fill={STROKE} textAnchor="start">
          {p.reactants || 'Reactants'}
        </SvgText>
        <SvgText x={xD} y={yP - 8} fontSize={11} fill={STROKE} textAnchor="end">
          {p.products || 'Products'}
        </SvgText>
      </>
    ),
  };
}

/** Generic labelled graph: decay / rise-to-plateau / peak / linear / s-curve. */
function lineGraph(p: Record<string, any>): Drawing {
  const W = 268;
  const H = 190;
  const padL = 44;
  const padB = 34;
  const padT = 14;
  const padR = 12;
  const x0 = padL;
  const y0 = H - padB;
  const plotW = W - padL - padR;
  const plotH = H - padB - padT;
  const shape = String(p.curve || 'decay');
  const f = (t: number): number => {
    switch (shape) {
      case 'rise':
        return 1 - Math.exp(-3.2 * t);
      case 'linear':
        return t;
      case 'peak':
        return Math.exp(-((t - 0.45) ** 2) / (2 * 0.16 ** 2));
      case 's_curve':
        return 1 / (1 + Math.exp(-11 * (t - 0.45)));
      case 'decay':
      default:
        return Math.exp(-3.2 * t);
    }
  };
  const pts: string[] = [];
  const N = 48;
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const x = x0 + t * plotW;
    const y = y0 - Math.max(0, Math.min(1, f(t))) * plotH * 0.92;
    pts.push(`${i === 0 ? 'M' : 'L'}${x.toFixed(1)} ${y.toFixed(1)}`);
  }
  const els: React.ReactNode[] = [];
  // optional half-life guide lines (decay only)
  if (shape === 'decay' && p.half_life_marks) {
    for (let k = 1; k <= 2; k++) {
      const frac = 1 / 2 ** k;
      const t = -Math.log(frac) / 3.2;
      if (t > 1) break;
      const x = x0 + t * plotW;
      const y = y0 - frac * plotH * 0.92;
      els.push(<Line key={`hv${k}`} x1={x} y1={y} x2={x} y2={y0} stroke="#d8d4ca" strokeWidth={1} strokeDasharray="3 3" />);
      els.push(<Line key={`hh${k}`} x1={x0} y1={y} x2={x} y2={y} stroke="#d8d4ca" strokeWidth={1} strokeDasharray="3 3" />);
    }
  }
  // graph-paper gridlines, as printed on real exam graphs
  const grid: React.ReactNode[] = [];
  const COLS = 6;
  const ROWS = 5;
  for (let i = 1; i <= COLS; i++) {
    const x = x0 + (plotW * i) / COLS;
    grid.push(<Line key={`gv${i}`} x1={x} y1={padT - 2} x2={x} y2={y0} stroke="#eceade" strokeWidth={1} />);
  }
  for (let j = 0; j < ROWS; j++) {
    const y = padT - 2 + ((y0 - padT + 2) * j) / ROWS;
    grid.push(<Line key={`gh${j}`} x1={x0} y1={y} x2={x0 + plotW} y2={y} stroke="#eceade" strokeWidth={1} />);
  }
  return {
    w: W,
    h: H,
    el: (
      <>
        {grid}
        {els}
        <Line x1={x0} y1={padT - 2} x2={x0} y2={y0} stroke={STROKE} strokeWidth={1.5} />
        <Line x1={x0} y1={y0} x2={x0 + plotW} y2={y0} stroke={STROKE} strokeWidth={1.5} />
        <Path d={pts.join(' ')} fill="none" stroke={ACCENT} strokeWidth={2.2} />
        <SvgText x={x0 + plotW / 2} y={y0 + 22} fontSize={11} fill={colors.textMuted} textAnchor="middle">
          {p.x_label || 'Time'}
        </SvgText>
        <SvgText x={x0 - 28} y={padT + plotH / 2} fontSize={11} fill={colors.textMuted} textAnchor="middle" transform={`rotate(-90, ${x0 - 28}, ${padT + plotH / 2})`}>
          {p.y_label || 'Value'}
        </SvgText>
      </>
    ),
  };
}

/** Chemistry Maxwell-Boltzmann distribution: 1 or 2 temperature curves, optional Ea line. */
function maxwellBoltzmann(p: Record<string, any>): Drawing {
  const W = 286;
  const H = 196;
  const padL = 40;
  const padB = 32;
  const padT = 16;
  const padR = 14;
  const x0 = padL;
  const y0 = H - padB;
  const plotW = W - padL - padR;
  const plotH = H - padB - padT;
  const VMAX = 3.2;
  // g(v) = v^2 e^(-v^2/T) / T^1.5 keeps the area constant, so a higher T gives a
  // lower, broader peak shifted right -- the physically correct comparison.
  const g = (v: number, T: number) => (v * v * Math.exp(-(v * v) / T)) / T ** 1.5;
  const peak = Math.exp(-1); // max of g at T = 1
  const curve = (T: number) => {
    const pts: string[] = [];
    const N = 60;
    for (let i = 0; i <= N; i++) {
      const v = (i / N) * VMAX;
      const x = x0 + (v / VMAX) * plotW;
      const y = y0 - (g(v, T) / peak) * plotH * 0.88;
      pts.push(`${i === 0 ? 'M' : 'L'}${x.toFixed(1)} ${y.toFixed(1)}`);
    }
    return pts.join(' ');
  };
  const two = Number(p.curves ?? 2) >= 2;
  const showEa = p.show_ea !== false;
  const vEa = 1.95;
  const xEa = x0 + (vEa / VMAX) * plotW;
  return {
    w: W,
    h: H,
    el: (
      <>
        <Line x1={x0} y1={padT - 2} x2={x0} y2={y0} stroke={STROKE} strokeWidth={1.5} />
        <Line x1={x0} y1={y0} x2={x0 + plotW} y2={y0} stroke={STROKE} strokeWidth={1.5} />
        <Path d={curve(1)} fill="none" stroke={STROKE} strokeWidth={2.1} />
        {two ? <Path d={curve(1.9)} fill="none" stroke={ACCENT} strokeWidth={2.1} strokeDasharray="5 3" /> : null}
        {showEa ? <Line x1={xEa} y1={padT} x2={xEa} y2={y0} stroke={colors.textMuted} strokeWidth={1.3} strokeDasharray="4 3" /> : null}
        {showEa ? (
          <SvgText x={xEa + 5} y={padT + 12} fontSize={12} fill={colors.textMuted} textAnchor="start">
            {p.ea_label || 'Ea'}
          </SvgText>
        ) : null}
        {two ? (
          <SvgText x={x0 + plotW * 0.30} y={padT + 16} fontSize={11} fill={STROKE} textAnchor="middle">
            {p.low_label || 'T₁'}
          </SvgText>
        ) : null}
        {two ? (
          <SvgText x={x0 + plotW * 0.58} y={padT + 44} fontSize={11} fill={ACCENT} textAnchor="middle">
            {p.high_label || 'T₂ (higher)'}
          </SvgText>
        ) : null}
        <SvgText x={x0 + plotW / 2} y={y0 + 22} fontSize={11} fill={colors.textMuted} textAnchor="middle">
          {p.x_label || 'Energy'}
        </SvgText>
        <SvgText x={x0 - 26} y={padT + plotH / 2} fontSize={10.5} fill={colors.textMuted} textAnchor="middle" transform={`rotate(-90, ${x0 - 26}, ${padT + plotH / 2})`}>
          {p.y_label || 'Number of molecules'}
        </SvgText>
      </>
    ),
  };
}

/** Physics circuit: a cell plus components in series, or two parallel branches. */
function circuit(p: Record<string, any>): Drawing {
  const comps: any[] = (p.components || []).slice(0, 3);
  const parallel = String(p.arrangement || 'series') === 'parallel';
  const W = 268;
  const H = parallel ? 178 : 150;
  const L = 30;
  const R = W - 26;
  const T = 34;
  const B = H - 30;
  const els: React.ReactNode[] = [];
  const wire = (x1: number, y1: number, x2: number, y2: number, key: string) => (
    <Line key={key} x1={x1} y1={y1} x2={x2} y2={y2} stroke={STROKE} strokeWidth={1.8} />
  );
  // cell on the left edge
  const cy = (T + B) / 2;
  els.push(wire(L, T, L, cy - 12, 'cl1'));
  els.push(wire(L, cy + 12, L, B, 'cl2'));
  els.push(<Line key="cellLong" x1={L - 11} y1={cy - 12} x2={L + 11} y2={cy - 12} stroke={STROKE} strokeWidth={2.4} />);
  els.push(<Line key="cellShort" x1={L - 6} y1={cy + 12} x2={L + 6} y2={cy + 12} stroke={STROKE} strokeWidth={2.4} />);
  if (p.emf) {
    els.push(
      <SvgText key="emf" x={L - 16} y={cy + 4} fontSize={12} fill={STROKE} textAnchor="end">
        {String(p.emf)}
      </SvgText>,
    );
  }
  // a component box drawn centred at (x,y) on a horizontal wire
  const box = (x: number, y: number, c: any, key: string) => {
    const bw = 42;
    const bh = 20;
    const kind = String(c.type || 'resistor');
    const out: React.ReactNode[] = [];
    if (kind === 'ammeter' || kind === 'voltmeter') {
      out.push(<Circle key={`${key}c`} cx={x} cy={y} r={13} fill={colors.surface} stroke={STROKE} strokeWidth={1.8} />);
      out.push(
        <SvgText key={`${key}m`} x={x} y={y + 5} fontSize={13} fontWeight="700" fill={STROKE} textAnchor="middle">
          {kind === 'ammeter' ? 'A' : 'V'}
        </SvgText>,
      );
    } else if (kind === 'lamp') {
      out.push(<Circle key={`${key}c`} cx={x} cy={y} r={13} fill={colors.surface} stroke={STROKE} strokeWidth={1.8} />);
      out.push(<Line key={`${key}x1`} x1={x - 9} y1={y - 9} x2={x + 9} y2={y + 9} stroke={STROKE} strokeWidth={1.5} />);
      out.push(<Line key={`${key}x2`} x1={x - 9} y1={y + 9} x2={x + 9} y2={y - 9} stroke={STROKE} strokeWidth={1.5} />);
    } else {
      out.push(<Rect key={`${key}r`} x={x - bw / 2} y={y - bh / 2} width={bw} height={bh} fill={colors.surface} stroke={STROKE} strokeWidth={1.8} />);
    }
    if (c.label) {
      out.push(
        <SvgText key={`${key}l`} x={x} y={y - 18} fontSize={11.5} fill={STROKE} textAnchor="middle">
          {String(c.label)}
        </SvgText>,
      );
    }
    return out;
  };
  if (!parallel) {
    els.push(wire(L, T, R, T, 'top'));
    els.push(wire(R, T, R, B, 'right'));
    els.push(wire(L, B, R, B, 'bottom'));
    const n = Math.max(comps.length, 1);
    comps.forEach((c, i) => {
      const x = L + ((R - L) * (i + 1)) / (n + 1);
      els.push(<Rect key={`mask${i}`} x={x - 22} y={T - 2} width={44} height={4} fill={colors.surface} />);
      box(x, T, c, `s${i}`).forEach((e) => els.push(e));
    });
  } else {
    const midT = T + 34;
    const midB = B - 34;
    const xl = L + 74;
    const xr = R - 44;
    els.push(wire(L, T, xl, T, 'ta'));
    els.push(wire(xl, T, R, T, 'tb'));
    els.push(wire(R, T, R, B, 'right'));
    els.push(wire(L, B, R, B, 'bottom'));
    // two branches between xl and xr
    els.push(wire(xl, T, xl, midB, 'vl'));
    els.push(wire(xr, T, xr, midB, 'vr'));
    els.push(wire(xl, midT, xr, midT, 'br1'));
    els.push(wire(xl, midB, xr, midB, 'br2'));
    const bx = (xl + xr) / 2;
    [midT, midB].forEach((by, i) => {
      const c = comps[i] || { type: 'resistor' };
      els.push(<Rect key={`pmask${i}`} x={bx - 22} y={by - 2} width={44} height={4} fill={colors.surface} />);
      box(bx, by, c, `p${i}`).forEach((e) => els.push(e));
    });
    if (comps[2]) {
      els.push(<Rect key="pmask2" x={(L + xl) / 2 - 22} y={T - 2} width={44} height={4} fill={colors.surface} />);
      box((L + xl) / 2, T, comps[2], 'p2').forEach((e) => els.push(e));
    }
  }
  return { w: W + 6, h: H, el: <>{els}</> };
}

const BUILDERS: Record<string, (p: Record<string, any>) => Drawing> = {
  rectangle,
  right_triangle: rightTriangle,
  triangle,
  circle,
  coordinate_grid: coordinateGrid,
  angle,
  cuboid,
  sector,
  polygon,
  punnett,
  reaction_profile: reactionProfile,
  line_graph: lineGraph,
  circuit,
  maxwell_boltzmann: maxwellBoltzmann,
  // statistics and probability
  bar_chart: barChart,
  histogram,
  scatter: scatterPlot,
  cumulative_frequency: cumulativeFrequency,
  box_plot: boxPlot,
  pie_chart: pieChart,
  tree_diagram: treeDiagram,
  // a frequency tree is the same shape carrying counts rather than probabilities
  frequency_tree: (p) => treeDiagram({ ...p, counts: true }),
  venn,
  stem_leaf: stemLeaf,
  two_way_table: twoWayTable,
};

// Widest a figure may render before it is scaled down. A question card on a small
// phone leaves roughly this much room, and a figure that overflows is unusable.
const MAX_FIGURE_W = 300;

export function DiagramSvg({ spec }: { spec: DiagramSpec }) {
  const build = BUILDERS[spec?.type];
  if (!build) return null;
  const d = build(spec.params || {});
  // Scale uniformly to fit rather than overflowing; the viewBox keeps it crisp.
  const scale = d.w > MAX_FIGURE_W ? MAX_FIGURE_W / d.w : 1;
  return (
    <View style={{ alignItems: 'center', marginVertical: 12 }}>
      <Svg width={d.w * scale} height={d.h * scale} viewBox={`0 0 ${d.w} ${d.h}`}>
        {d.el}
      </Svg>
    </View>
  );
}
