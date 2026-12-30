import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// Long-form charts that move with the voice. Every time in the props is seconds from the start of the shot,
// so one chart can stay up across several spoken lines and react to each one.
export type ChartProps = {
  type: 'request' | 'checklist' | 'credits' | 'race' | 'prices' | 'reviews' | 'tally' | 'note' | 'big';
  bg: string; // public path of the picture behind the chart
  title?: string;
  titleAt?: number;
  source?: string;
  // request
  words?: {t: string; at: number; tag?: string}[]; // pieces of the request, typed in at the given second
  lit?: {tag: string; from: number; to: number}[]; // which pieces glow, and when
  badge?: {text: string; from: number; to: number}[];
  // checklist / note
  items?: {t: string; at: number; done?: number}[];
  // bars
  bars?: {label: string; value: number; display: string; color: string; at: number}[];
  marks?: {i: number[]; from: number; to: number}[];
  groups?: {label: string; n: number; color: string; at: number}[];
  value?: string;
  label?: string;
  size?: number; // text size in px, for a long request or many bars
  srcLeft?: number; // left edge of the source line, to clear the avatar
  max?: number; // bar scale top, for example 5 for a rating out of 5
};

const FONT = 'Inter, Arial, sans-serif';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = {...clamp, easing: Easing.out(Easing.cubic)};

const useT = () => useCurrentFrame() / useVideoConfig().fps;
const usePop = (at: number) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: frame - Math.round(at * fps), fps, config: {damping: 14, stiffness: 130, mass: 0.7}});
};
const Pop: React.FC<{at: number; from?: 'up' | 'left' | 'scale'; style?: React.CSSProperties; children: React.ReactNode}> = ({at, from = 'up', style, children}) => {
  const p = usePop(at);
  const t = useT();
  const tr = from === 'up' ? `translateY(${(1 - p) * 46}px)` : from === 'left' ? `translateX(${(1 - p) * -90}px)` : `scale(${0.6 + 0.4 * p})`;
  return <div style={{...style, opacity: t < at ? 0 : Math.min(1, p * 1.4), transform: tr}}>{children}</div>;
};

const Backdrop: React.FC<{bg: string}> = ({bg}) => {
  const {durationInFrames} = useVideoConfig();
  const frame = useCurrentFrame();
  const s = 1.04 + 0.12 * (frame / Math.max(1, durationInFrames));
  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: '#0A1430'}}>
      <Img src={staticFile(bg)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${s})`}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(8,16,44,0.06), rgba(8,16,44,0.26))'}} />
    </AbsoluteFill>
  );
};

const Panel: React.FC<{style?: React.CSSProperties; children: React.ReactNode}> = ({style, children}) => (
  <div style={{position: 'absolute', left: 130, right: 130, top: 90, height: 760, borderRadius: 36, background: 'rgba(9,17,44,0.90)', border: '2px solid rgba(255,255,255,0.16)', boxShadow: '0 30px 90px rgba(0,0,0,0.45)', padding: '52px 70px', color: '#fff', fontFamily: FONT, boxSizing: 'border-box', overflow: 'hidden', ...style}}>{children}</div>
);
const Title: React.FC<{c: ChartProps}> = ({c}) => (c.title ? <Pop at={c.titleAt ?? 0.1} style={{fontSize: 58, fontWeight: 900, letterSpacing: -1.5, lineHeight: 1.1}}>{c.title}</Pop> : null);
const Source: React.FC<{c: ChartProps}> = ({c}) => (c.source ? <div style={{position: 'absolute', left: c.srcLeft ?? 70, right: 70, bottom: 26, fontSize: 25, opacity: 0.7}}>{c.source}</div> : null);

const Request: React.FC<{c: ChartProps}> = ({c}) => {
  const t = useT();
  const lit = (c.lit ?? []).find((l) => t >= l.from && t < l.to);
  const words = c.words ?? [];
  return (
    <Panel>
      <div style={{display: 'flex', alignItems: 'center', gap: 18, marginBottom: c.size ? 22 : 34}}>
        <div style={{width: 22, height: 22, borderRadius: 11, background: '#FF7A59'}} />
        <div style={{fontSize: 34, fontWeight: 700, opacity: 0.8}}>{c.title}</div>
      </div>
      <div style={{fontSize: c.size ?? 66, fontWeight: 800, lineHeight: 1.36, letterSpacing: -1.2}}>
        {words.map((w, i) => {
          if (t < w.at) return null;
          const on = lit && w.tag && lit.tag.split(',').includes(w.tag);
          const dim = lit && !on;
          const typed = Math.ceil(interpolate(t, [w.at, w.at + Math.max(0.12, w.t.length * 0.028)], [0, w.t.length], clamp));
          return (
            <span key={i} style={{opacity: dim ? 0.32 : 1, color: on ? '#0A1430' : '#fff', background: on ? '#FFC23D' : 'transparent', borderRadius: 14, padding: on ? '2px 12px' : '2px 0', boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'}}>
              {w.t.slice(0, typed)}
            </span>
          );
        })}
        {t < (words[words.length - 1]?.at ?? 0) + 1.5 && Math.floor(t * 2.4) % 2 === 0 ? <span style={{color: '#FF7A59'}}>|</span> : null}
      </div>
      {(c.badge ?? []).map((b, i) =>
        t >= b.from && t < b.to ? (
          <Pop key={i} at={b.from} from="scale" style={{position: 'absolute', right: 60, bottom: 48, background: '#FF7A59', color: '#0A1430', fontSize: 46, fontWeight: 900, padding: '16px 36px', borderRadius: 20}}>{b.text}</Pop>
        ) : null
      )}
    </Panel>
  );
};

const Checklist: React.FC<{c: ChartProps}> = ({c}) => {
  const t = useT();
  const n = (c.items ?? []).length;
  return (
    <Panel>
      <Title c={c} />
      <div style={{display: 'flex', flexDirection: 'column', gap: n > 4 ? 20 : 34, marginTop: n > 4 ? 32 : 48}}>
        {(c.items ?? []).map((it, i) => {
          const done = it.done !== undefined && t >= it.done;
          return (
            <Pop key={i} at={it.at} from="left" style={{display: 'flex', alignItems: 'center', gap: 34}}>
              <div style={{width: 76, height: 76, flexShrink: 0, borderRadius: 20, background: done ? '#1FC8B4' : 'rgba(255,255,255,0.10)', border: `4px solid ${done ? '#1FC8B4' : 'rgba(255,255,255,0.45)'}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                <svg width="46" height="46" viewBox="0 0 24 24"><path d="M4 13l5 5L20 6" fill="none" stroke="#0A1430" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="26" strokeDashoffset={done ? interpolate(t, [it.done!, it.done! + 0.3], [26, 0], clamp) : 26} /></svg>
              </div>
              <div style={{fontSize: n > 4 ? 54 : 62, fontWeight: 800, letterSpacing: -1}}>{it.t}</div>
            </Pop>
          );
        })}
      </div>
      <Source c={c} />
    </Panel>
  );
};

const Note: React.FC<{c: ChartProps}> = ({c}) => (
  <Panel>
    <Title c={{...c, title: undefined}} />
    <Pop at={0.1} from="scale" style={{fontSize: 112, fontWeight: 900, color: '#FFC23D', letterSpacing: -4, lineHeight: 1.05, marginTop: 50, transformOrigin: 'left'}}>{c.title}</Pop>
    <div style={{height: 10, width: 220, background: '#FF7A59', borderRadius: 5, margin: '34px 0 40px'}} />
    {(c.items ?? []).map((it, i) => (
      <Pop key={i} at={it.at} from="left" style={{fontSize: 68, fontWeight: 700, lineHeight: 1.25, marginBottom: 34}}>{it.t}</Pop>
    ))}
    <Source c={c} />
  </Panel>
);

const Big: React.FC<{c: ChartProps}> = ({c}) => (
  <Panel style={{display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center'}}>
    <Pop at={c.titleAt ?? 0.3} from="scale" style={{fontSize: 230, fontWeight: 900, color: '#FFC23D', letterSpacing: -9, lineHeight: 1}}>{c.value}</Pop>
    <Pop at={(c.titleAt ?? 0.3) + 0.35} style={{fontSize: 58, fontWeight: 700, marginTop: 34}}>{c.label}</Pop>
    <Source c={c} />
  </Panel>
);

const num = (display: string, p: number) => {
  const m = display.match(/^(\D*)([\d,]+)(.*)$/);
  if (!m || p >= 1) return display;
  return m[1] + Math.round(parseInt(m[2].replace(/,/g, ''), 10) * p).toLocaleString('en-US') + m[3];
};

// horizontal bars: free credits used, two runs side by side
const HBars: React.FC<{c: ChartProps; max?: number}> = ({c, max}) => {
  const t = useT();
  const bars = c.bars ?? [];
  const m = max ?? c.max ?? Math.max(...bars.map((b) => b.value));
  const few = bars.length < 3; // four bars need shorter rows to stay inside the panel
  return (
    <Panel>
      <Title c={c} />
      <div style={{display: 'flex', flexDirection: 'column', gap: few ? 46 : 24, marginTop: few ? 56 : 30}}>
        {bars.map((b, i) => {
          const p = interpolate(t, [b.at, b.at + 1.1], [0, 1], ease);
          return (
            <Pop key={i} at={b.at - 0.15}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: few ? 14 : 6}}>
                <span style={{fontSize: few ? 50 : 42, fontWeight: 700}}>{b.label}</span>
                <span style={{fontSize: few ? 84 : 58, fontWeight: 900, color: b.color, letterSpacing: few ? -3 : -1}}>{num(b.display, p)}</span>
              </div>
              <div style={{height: few ? 54 : 34, borderRadius: 27, background: 'rgba(255,255,255,0.12)', overflow: 'hidden'}}>
                <div style={{height: '100%', width: `${Math.max(1.4, (b.value / m) * 100) * p}%`, borderRadius: 27, background: b.color, boxShadow: `0 0 34px ${b.color}`}} />
              </div>
            </Pop>
          );
        })}
      </div>
      <Source c={c} />
    </Panel>
  );
};

// vertical bars: twelve companies by review count, or three prices
const VBars: React.FC<{c: ChartProps; floor: number}> = ({c, floor}) => {
  const t = useT();
  const frame = useCurrentFrame();
  const bars = c.bars ?? [];
  const max = c.max ?? Math.max(...bars.map((b) => b.value));
  const H = 420;
  const mark = (c.marks ?? []).find((k) => t >= k.from && t < k.to);
  const many = bars.length > 6;
  return (
    <Panel>
      <Title c={c} />
      <div style={{position: 'absolute', left: 70, right: 70, bottom: 78, height: H + 130, display: 'flex', alignItems: 'flex-end', gap: many ? 22 : 90}}>
        {bars.map((b, i) => {
          const p = interpolate(t, [b.at, b.at + 0.8], [0, 1], ease);
          const on = !mark || mark.i.includes(i);
          const pulse = mark && on ? 1 + 0.035 * Math.sin(frame / 4) : 1;
          return (
            <div key={i} style={{flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: t < b.at ? 0 : on ? 1 : 0.25}}>
              <div style={{fontSize: many ? 50 : 84, fontWeight: 900, letterSpacing: -2, color: b.color, marginBottom: 10, transform: `scale(${pulse})`}}>{num(b.display, p)}</div>
              <div style={{width: '100%', height: Math.max(floor, (b.value / max) * H) * p, borderRadius: '14px 14px 4px 4px', background: b.color, boxShadow: on ? `0 0 ${mark ? 46 : 20}px ${b.color}` : undefined}} />
              <div style={{fontSize: many ? 24 : 40, fontWeight: 700, marginTop: 14, height: many ? 32 : 50, whiteSpace: 'nowrap', opacity: 0.9}}>{b.label}</div>
            </div>
          );
        })}
      </div>
      <Source c={c} />
    </Panel>
  );
};

const Tally: React.FC<{c: ChartProps}> = ({c}) => (
  <Panel>
    <Title c={c} />
    <div style={{display: 'flex', gap: 60, marginTop: 50}}>
      {(c.groups ?? []).map((g, i) => (
        <Pop key={i} at={g.at} style={{flex: 1}}>
          <div style={{fontSize: 250, fontWeight: 900, color: g.color, letterSpacing: -10, lineHeight: 1}}>{g.n}</div>
          <div style={{fontSize: 52, fontWeight: 800, margin: '12px 0 28px'}}>{g.label}</div>
          <div style={{display: 'flex', flexWrap: 'wrap', gap: 14}}>
            {Array.from({length: g.n}).map((_, k) => (
              <Pop key={k} at={g.at + 0.25 + k * 0.12} from="scale"><div style={{width: 74, height: 74, borderRadius: 18, background: g.color, boxShadow: `0 0 22px ${g.color}`}} /></Pop>
            ))}
          </div>
        </Pop>
      ))}
    </div>
    <Source c={c} />
  </Panel>
);

export const Chart: React.FC<{c: ChartProps}> = ({c}) => (
  <AbsoluteFill>
    <Backdrop bg={c.bg} />
    {c.type === 'request' ? <Request c={c} />
      : c.type === 'checklist' ? <Checklist c={c} />
      : c.type === 'note' ? <Note c={c} />
      : c.type === 'big' ? <Big c={c} />
      : c.type === 'credits' ? <HBars c={c} max={5000} />
      : c.type === 'race' ? <HBars c={c} />
      : c.type === 'prices' ? <VBars c={c} floor={10} />
      : c.type === 'reviews' ? <VBars c={c} floor={14} />
      : <Tally c={c} />}
  </AbsoluteFill>
);
