import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {BarItem, StatProps} from './types';

const BG = '#F4F7FB';
const INK = '#0B1F3A';
const BLUE = '#1E6BFF';

// Two looks for every chart card. Plain: dark ink on the light card. On a picture (stat.bg set): the still fills the
// frame under a navy dim, text turns white and the accents go brighter so numbers stay readable on any photo.
type Theme = {ink: string; accent: string; win: string; con: string; line: string; track: string; loser: string};
const LIGHT: Theme = {ink: INK, accent: BLUE, win: BLUE, con: '#D6336C', line: '#C9D3E3', track: '#DCE4F0', loser: '#9FB0C8'};
const DARK: Theme = {ink: '#FFFFFF', accent: '#5AA2FF', win: '#FFD60A', con: '#FF6B9A', line: 'rgba(255,255,255,0.28)', track: 'rgba(255,255,255,0.18)', loser: '#8FA3C4'};
const themeOf = (stat: StatProps): Theme => (stat.bg ? DARK : LIGHT);

const FONT = 'Arial, sans-serif';

// Frame: the light card, or the picture backdrop with a navy dim. The content style goes on an inner fill so the
// layout numbers below are the same in both looks.
const Frame: React.FC<{stat: StatProps; style?: React.CSSProperties; children: React.ReactNode}> = ({stat, style, children}) => {
  const t = themeOf(stat);
  return (
    <AbsoluteFill style={{backgroundColor: stat.bg ? '#06102A' : BG, color: t.ink, fontFamily: FONT}}>
      {stat.bg ? (
        <>
          <Img src={staticFile(stat.bg)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(6,16,42,0.80) 0%, rgba(6,16,42,0.90) 100%)'}} />
        </>
      ) : null}
      <AbsoluteFill style={style}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

// Count-up text: "$97" counts 0 to 97 and settles on the exact display string.
const countUp = (display: string, progress: number): string => {
  const m = display.match(/^(\D*)([\d,]+(?:\.\d+)?)(\D*)$/);
  if (!m) return display;
  const target = parseFloat(m[2].replace(/,/g, ''));
  const decimals = m[2].includes('.') ? m[2].split('.')[1].length : 0;
  const shown = progress >= 1 ? target : target * progress;
  const body = decimals ? shown.toFixed(decimals) : Math.round(shown).toString();
  return progress >= 1 ? display : m[1] + (m[2].includes(',') ? Number(body).toLocaleString('en-US') : body) + m[3];
};

export const StatCard: React.FC<{stat: StatProps}> = ({stat}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const t = themeOf(stat);
  const grow = Math.round(fps * 0.9);
  const progress = interpolate(frame, [4, 4 + grow], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const pop = interpolate(frame, [0, 10, 16], [0.9, 1.04, 1], {extrapolateRight: 'clamp'});
  const rise = interpolate(frame, [6, 22], [18, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const fadeIn = interpolate(frame, [6, 22], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Frame stat={stat} style={{justifyContent: 'center', alignItems: 'center', padding: 80, paddingTop: stat.drop ? 80 + 2 * stat.drop : width < 1200 ? 280 : 80, textAlign: 'center'}}>
      <div style={{fontSize: Math.min(stat.value.length > 36 ? 84 : stat.value.length > 24 ? 100 : stat.value.length > 14 ? 124 : 160, width < 1200 ? Math.floor(((stat.value.length > 36 ? 4 : 2) * (width - 160)) / (stat.value.length * 0.78)) : 999), lineHeight: 1.08, maxWidth: 1700, fontWeight: 900, color: stat.bg ? t.win : t.accent, transform: `scale(${pop})`, textShadow: stat.bg ? '0 4px 24px rgba(0,0,0,0.45)' : undefined}}>
        {stat.value.length > 24 ? stat.value : countUp(stat.value, progress)}
      </div>
      <div style={{height: 10, width: `${progress * 360}px`, borderRadius: 5, backgroundColor: t.accent, marginTop: 12}} />
      <div style={{fontSize: 52, marginTop: 28, opacity: fadeIn, transform: `translateY(${rise}px)`}}>{stat.label}</div>
      <div style={{fontSize: 26, marginTop: 40, opacity: 0.75 * fadeIn}}>{stat.source}</div>
    </Frame>
  );
};

// Side-by-side card: product A on the left, B on the right, one row revealed at a time.
// 16:9 uses a three-column grid with a real gap, so the two product columns never touch, and the card keeps
// clear of the caption band at the bottom (the source line is part of the card, not pinned over the rows).
export const CompareCard: React.FC<{stat: StatProps; vertical: boolean}> = ({stat, vertical}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const c = stat.compare!;
  const rows = c.rows;
  const t = themeOf(stat);
  const slide = (i: number) => {
    const start = (i / rows.length) * durationInFrames * 0.6;
    return interpolate(frame, [start, start + 10], [26, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  };
  const fade = (i: number) => {
    const start = (i / rows.length) * durationInFrames * 0.6;
    return interpolate(frame, [start, start + 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  };
  if (!vertical) {
    const pain = c.kind === 'pain_points';
    const cols = pain ? '1.35fr 1fr 1fr' : '0.8fr 1.1fr 1.1fr';
    const val = rows.length >= 4 ? 38 : rows.length === 3 ? 42 : 48;
    const lab = rows.length >= 4 ? 30 : 34;
    const grid: React.CSSProperties = {display: 'grid', gridTemplateColumns: cols, columnGap: 56, alignItems: 'center'};
    const cell: React.CSSProperties = {minWidth: 0, overflowWrap: 'break-word', lineHeight: 1.15};
    return (
      <Frame stat={stat} style={{padding: '60px 100px 250px', justifyContent: 'center'}}>
        <div style={{...grid, fontSize: 52, fontWeight: 900, marginBottom: 22}}>
          <div />
          <div style={{...cell, color: t.accent}}>{c.a}</div>
          <div style={cell}>{c.b}</div>
        </div>
        {rows.map((r, i) => (
          <div key={i} style={{...grid, opacity: fade(i), transform: `translateX(${-slide(i)}px)`, borderBottom: `2px solid ${t.line}`, borderLeft: `6px solid ${t.accent}`, paddingLeft: 18, padding: rows.length >= 4 ? '12px 0 12px 18px' : '18px 0 18px 18px'}}>
            {pain ? (
              <div style={{...cell, fontSize: lab, fontStyle: 'italic', opacity: 0.9}}>{'\u201C' + r.label + '\u201D'}</div>
            ) : c.kind === 'pros_cons' ? (
              <div style={{...cell, fontSize: lab, fontWeight: 900, color: r.label.toLowerCase().startsWith('con') ? t.con : t.accent}}>{r.label}</div>
            ) : (
              <div style={{...cell, fontSize: lab, opacity: 0.8}}>{r.label}</div>
            )}
            <div style={{...cell, fontSize: val, fontWeight: 700, color: t.accent}}>{r.a}</div>
            <div style={{...cell, fontSize: val, fontWeight: 700}}>{r.b}</div>
          </div>
        ))}
        <div style={{marginTop: 24, textAlign: 'center', fontSize: 26, opacity: 0.75}}>{stat.source}</div>
      </Frame>
    );
  }
  const rowStyle = (i: number): React.CSSProperties => ({
    opacity: fade(i), transform: `translateX(${-slide(i)}px)`, display: 'flex', flexDirection: 'column', borderBottom: `2px solid ${t.line}`, borderLeft: `6px solid ${t.accent}`, padding: '18px 0 18px 18px',
  });
  return (
    <Frame stat={stat} style={{padding: 60, justifyContent: 'center'}}>
      <div style={{display: 'flex', flexDirection: 'column', fontSize: 36, fontWeight: 900, marginBottom: 30}}>
        <div style={{flex: 1, color: t.accent}}>{c.a}</div>
        <div style={{flex: 1}}>{c.b}</div>
      </div>
      {rows.map((r, i) => (
        <div key={i} style={rowStyle(i)}>
          {c.kind === 'pain_points' ? (
            <div style={{flex: 1.5, fontSize: 30, fontStyle: 'italic', opacity: 0.9, paddingRight: 24}}>{'\u201C' + r.label + '\u201D'}</div>
          ) : c.kind === 'pros_cons' ? (
            <div style={{flex: 1, fontSize: 30, fontWeight: 900, color: r.label.toLowerCase().startsWith('con') ? t.con : t.accent}}>{r.label}</div>
          ) : (
            <div style={{flex: 1, fontSize: 30, opacity: 0.8}}>{r.label}</div>
          )}
          <div style={{flex: 1, fontSize: 38, fontWeight: 700, color: t.accent}}>{r.a}</div>
          <div style={{flex: 1, fontSize: 38, fontWeight: 700}}>{r.b}</div>
        </div>
      ))}
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 300, textAlign: 'center', fontSize: 24, opacity: 0.7}}>{stat.source}</div>
    </Frame>
  );
};

// Bars (two to five rows, a price ladder or a head-to-head) for a 9:16 Short. Content stays between y=850 and y=1170 and 65 px from both sides,
// which clears the avatar corner (y 380-542), a two-line caption band (top 640) and the disclosure line (about y=1180).
export const VersusCard: React.FC<{stat: StatProps}> = ({stat}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const bars = stat.bars ?? [];
  const max = Math.max(...bars.map((b) => b.value), 1);
  const grow = Math.min(Math.round(fps * 0.9), Math.max(1, Math.floor(durationInFrames * 0.6)));
  const progress = interpolate(frame, [4, 4 + grow], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const popStart = 4 + grow;
  const pop = interpolate(frame, [popStart, popStart + 6, popStart + 12], [1, 1.02, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const n = Math.max(bars.length, 1);
  const compact = n > 2;
  const rowH = compact ? Math.floor(240 / n) : Math.min(104, Math.floor(290 / n));
  const nameSize = compact ? 28 : 32;
  const numSize = compact ? 38 : 44;
  const barH = compact ? 20 : 26;
  const t = themeOf(stat);
  const barColor = (b: BarItem) => (b.win ? t.win : t.loser);
  return (
    <Frame stat={stat}>
      <div style={{position: 'absolute', top: 850, left: 65, right: 65, height: 400}}>
        <div style={{fontSize: compact ? 34 : 40, fontWeight: 800, opacity: 0.85}}>{stat.label}</div>
        <div style={{fontSize: compact ? 22 : 24, opacity: 0.7, marginBottom: compact ? 8 : 14}}>{stat.source}</div>
        {bars.map((b, i) => {
          const widthPct = (b.value / max) * 100 * progress;
          const isWin = b.win && progress >= 1;
          return (
            <div key={i} style={{height: rowH, display: 'flex', flexDirection: 'column', justifyContent: 'center', transform: isWin ? `scale(${pop})` : undefined, transformOrigin: 'left center'}}>
              <div style={{display: 'flex', justifyContent: 'space-between', fontSize: nameSize, fontWeight: 700, marginBottom: compact ? 4 : 8}}>
                <span>{b.label}</span>
                <span style={{fontSize: numSize, fontWeight: 900, color: b.win ? t.win : t.ink}}>{countUp(b.display, progress)}</span>
              </div>
              <div style={{height: barH, borderRadius: barH / 2, backgroundColor: t.track, overflow: 'hidden'}}>
                <div style={{width: `${widthPct}%`, height: '100%', borderRadius: barH / 2, backgroundColor: barColor(b), boxShadow: b.win && progress >= 1 && stat.bg ? '0 0 22px rgba(255,214,10,0.7)' : undefined}} />
              </div>
            </div>
          );
        })}
      </div>
    </Frame>
  );
};
