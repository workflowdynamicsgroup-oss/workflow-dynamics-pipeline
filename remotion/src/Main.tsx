import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {ShotProps, VideoProps} from './types';
import {Captions} from './Captions';
import {CompareCard, StatCard, VersusCard} from './Compare';
import {Chart} from './Charts';
import {Avatar} from './Avatar';

const toFrame = (sec: number, fps: number) => Math.round(sec * fps);

// Slow push (Ken Burns) on stills, charts and real picture captures. The direction alternates by shot id so
// neighbours do not move the same way: zoom in or zoom out, with a small drift left or right. Wrapped content
// is never cropped by the zoom because the wrapper scales the whole shot from its centre.
const hashId = (id: string) => Array.from(id).reduce((a, c) => a + c.charCodeAt(0), 0);
const Push: React.FC<{id: string; amount?: number; children: React.ReactNode}> = ({id, amount = 0.1, children}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const h = hashId(id);
  const zoomIn = h % 2 === 0;
  const drift = (h % 3 === 0 ? -1 : h % 3 === 1 ? 1 : 0) * 1.5;
  const t = interpolate(frame, [0, durationInFrames], [0, 1], {extrapolateRight: 'clamp'});
  // The extra 1.6% keeps the sideways drift (0.75% at most) from showing past the edge of the picture.
  const scale = (zoomIn ? 1 + amount * t : 1 + amount * (1 - t)) + 0.016;
  const tx = drift * (t - 0.5);
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `translateX(${tx}%) scale(${scale})`}}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

const Still: React.FC<{src: string; id: string}> = ({src, id}) => (
  <Push id={id} amount={0.12}>
    <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
  </Push>
);

// Light blue grade over generated and stock clips so a mixed set reads as one look: a hue tint plus a navy lift
// that turns pure black into deep blue. Real product captures are never graded.
const Grade: React.FC = () => (
  <>
    <AbsoluteFill style={{backgroundColor: '#1E6BFF', mixBlendMode: 'color', opacity: 0.32}} />
    <AbsoluteFill style={{backgroundColor: '#0B2A5C', mixBlendMode: 'screen', opacity: 0.4}} />
  </>
);

// Ease from the whole recording to one part of it, so small product text can be read on a phone.
const Focus: React.FC<{focus?: ShotProps['focus']; children: React.ReactNode}> = ({focus, children}) => {
  const frame = useCurrentFrame();
  if (!focus) return <AbsoluteFill>{children}</AbsoluteFill>;
  const t = focus.hold ? 1 : interpolate(frame, [12, 34], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const w = 1920 + (focus.w - 1920) * t;
  const s = 1920 / w;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transformOrigin: '0 0', transform: `translate(${-focus.x * t * s}px, ${-focus.y * t * s}px) scale(${s})`}}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

// 9:16: a close-up of a real recording, sharp and large, on a dimmed picture.
const Panel: React.FC<{shot: ShotProps}> = ({shot}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const p = shot.panel!;
  const W = p.width ?? 1000;
  const k = W / p.w;
  const pop = interpolate(frame, [0, 7, 12], [0.86, 1.03, 1], {extrapolateRight: 'clamp'});
  const push = interpolate(frame, [0, durationInFrames], [1, 1.05], {extrapolateRight: 'clamp'});
  const r = p.ring;
  const ringT = r ? interpolate(frame, [r.atSec * fps, r.atSec * fps + 8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0;
  return (
    <AbsoluteFill style={{backgroundColor: '#0B1F3A'}}>
      {p.bg ? <Push id={shot.id} amount={0.12}><Img src={staticFile(p.bg)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></Push> : null}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(8,22,48,0.55) 0%, rgba(8,22,48,0.72) 45%, rgba(8,22,48,0.6) 100%)'}} />
      <div style={{position: 'absolute', left: 540 - W / 2, top: p.top ?? 850, width: W, height: p.h * k, overflow: 'hidden', borderRadius: 24, border: '4px solid rgba(255,255,255,0.85)', boxShadow: '0 24px 70px rgba(0,0,0,0.55)', transform: `scale(${pop * push})`, boxSizing: 'content-box', marginLeft: -4}}>
        <OffthreadVideo src={staticFile(shot.src)} muted playbackRate={shot.rate ?? 1} style={{position: 'absolute', left: -p.x * k, top: -p.y * k, width: p.srcW * k, maxWidth: 'none'}} />
        {r ? <div style={{position: 'absolute', left: (r.x - p.x) * k, top: (r.y - p.y) * k, width: r.w * k, height: r.h * k, border: '7px solid #FFD60A', borderRadius: 14, boxShadow: '0 0 26px rgba(255,214,10,0.8)', opacity: ringT, transform: `scale(${1.25 - 0.25 * ringT})`, boxSizing: 'border-box'}} /> : null}
      </div>
    </AbsoluteFill>
  );
};

const Hook: React.FC<{h: {top: string; big: string}}> = ({h}) => {
  const frame = useCurrentFrame();
  const pop = interpolate(frame, [0, 5, 9], [1.18, 0.98, 1], {extrapolateRight: 'clamp'});
  const n = h.top.length;
  return (
    <div style={{position: 'absolute', left: 40, right: 65, top: 384, textAlign: 'center', transform: `scale(${pop})`, fontFamily: 'Arial, sans-serif'}}>
      <div><span style={{display: 'inline-block', fontSize: n > 24 ? 50 : n > 20 ? 58 : 62, fontWeight: 900, color: '#fff', background: 'rgba(11,31,58,0.9)', padding: '2px 22px', borderRadius: 14, whiteSpace: 'nowrap', lineHeight: 1.2}}>{h.top}</span></div>
      <div style={{display: 'inline-block', marginTop: 10, fontSize: h.big.length > 12 ? 92 : 118, fontWeight: 900, color: '#0A1430', background: '#FFD60A', padding: '0 40px', borderRadius: 20, lineHeight: 1.2}}>{h.big}</div>
    </div>
  );
};

const Shot: React.FC<{shot: ShotProps; format: string; grade?: boolean}> = ({shot, format, grade}) => {
  switch (shot.kind) {
    case 'wan':
    case 'broll':
      return (
        <AbsoluteFill>
          <OffthreadVideo src={staticFile(shot.src)} muted playbackRate={shot.rate ?? 1} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          {grade ? <Grade /> : null}
        </AbsoluteFill>
      );
    case 'plain':
      // plain charcoal behind a full-screen avatar
      return <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 40%, #3A4150 0%, #2A2D34 70%)'}} />;
    case 'still':
      return <Still src={shot.src} id={shot.id} />;
    case 'picture':
      return (
        <Push id={shot.id} amount={0.08}>
          <AbsoluteFill style={{backgroundColor: '#F4F7FB', padding: 120}}>
            <Img src={staticFile(shot.src)} style={{width: '100%', height: '100%', objectFit: 'contain'}} />
          </AbsoluteFill>
        </Push>
      );
    case 'screen':
    case 'clip':
      if (shot.panel) return <Panel shot={shot} />;
      if (/\.(png|jpe?g)$/i.test(shot.src)) {
        // a real page capture is a picture: show it whole on a dark backdrop
        return (
          <Push id={shot.id} amount={0.08}>
            <AbsoluteFill style={{backgroundColor: '#0B1F3A'}}>
              <Img src={staticFile(shot.src)} style={{width: '100%', height: '100%', objectFit: 'contain'}} />
            </AbsoluteFill>
          </Push>
        );
      }
      return (
        <Focus focus={format === '16x9' ? shot.focus : undefined}>
          <OffthreadVideo src={staticFile(shot.src)} muted style={{width: '100%', height: '100%', objectFit: 'contain'}} />
        </Focus>
      );
    case 'chart':
      return shot.chart ? <Chart c={shot.chart} /> : null;
    case 'stat':
      if (shot.stat?.bars && format === '9x16') {
        return <Push id={shot.id} amount={0.06}><VersusCard stat={shot.stat} /></Push>;
      }
      if (shot.stat?.compare) {
        return <Push id={shot.id} amount={0.06}><CompareCard stat={shot.stat} vertical={format === '9x16'} /></Push>;
      }
      return shot.stat ? <Push id={shot.id} amount={0.06}><StatCard stat={shot.stat} /></Push> : null;
    default:
      return null;
  }
};

export const Main: React.FC<VideoProps> = (p) => {
  const {fps} = useVideoConfig();
  const vertical = p.format === '9x16';
  // while the avatar fills the frame the corner is empty, so captions are centered
  const fullFrames = (p.avatarBlocks ?? []).filter((b) => b.mode === 'full' || b.mode === 'fullRight').map((b) => [toFrame(b.startSec, fps), toFrame(b.endSec, fps)]);
  const rightFrames = (p.avatarBlocks ?? []).filter((b) => b.mode === 'fullRight').map((b) => [toFrame(b.startSec, fps), toFrame(b.endSec, fps)]);
  const inRight = (sec: number) => !vertical && rightFrames.some(([a, b]) => toFrame(sec, fps) >= a && toFrame(sec, fps) < b);
  const disclosureFrames = p.disclosureWindowsSec.map(([a, b]) => [toFrame(a, fps), toFrame(b, fps)]);
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {p.narrationSrc ? <Audio src={staticFile(p.narrationSrc)} /> : null}

      {p.shots.map((s) => {
        const from = toFrame(s.startSec, fps);
        const to = toFrame(s.endSec, fps);
        return (
          <Sequence key={s.id} from={from} durationInFrames={Math.max(1, to - from)}>
            <Shot shot={s} format={p.format} grade={p.grade} />
            <ShotText shot={s} vertical={vertical} leftColumn={inRight(s.startSec)} />
            {s.hook ? <Hook h={s.hook} /> : null}
          </Sequence>
        );
      })}

      {(p.screenText ?? []).map((x, i) => {
        const from = toFrame(x.startSec, fps);
        const to = toFrame(x.endSec, fps);
        return (
          <Sequence key={`text-${i}`} from={from} durationInFrames={Math.max(1, to - from)}>
            <ShotText shot={{id: `t${i}`, startSec: 0, endSec: 0, kind: 'still', src: '', overlay: [x.text], overlayTop: x.top}} vertical={vertical} />
          </Sequence>
        );
      })}

      {(p.avatarBlocks ?? []).map((b, i) => {
        const from = toFrame(b.startSec, fps);
        const to = toFrame(b.endSec, fps);
        return (
          <Sequence key={`avatar-${i}`} from={from} durationInFrames={Math.max(1, to - from)}>
            <Avatar src={b.src} vertical={vertical} offsetFrames={toFrame(b.offsetSec ?? 0, fps)} mode={b.mode} />
          </Sequence>
        );
      })}

      <Captions words={p.captions} vertical={vertical} centerWhen={fullFrames} />

      {(p.ctaButtons ?? []).map((b, i) => {
        const from = toFrame(b.startSec, fps);
        const to = toFrame(b.endSec, fps);
        return (
          <Sequence key={`cta-${i}`} from={from} durationInFrames={Math.max(1, to - from)}>
            <CtaButton text={b.text} vertical={vertical} leftColumn={inRight(b.startSec)} />
          </Sequence>
        );
      })}

      <DisclosureLayer
        text={p.disclosure}
        windows={disclosureFrames}
        vertical={vertical}
        leftWhen={rightFrames}
      />

      <CornerTag text={p.cornerTag} vertical={vertical} hideWhen={disclosureFrames} />
    </AbsoluteFill>
  );
};

// Per-shot on-screen text and the older-layout tag. The 9:16 position sits in the clear band
// (y 900 to 1250), below the avatar corner and the caption band, inside the 65 px side margins.
const ShotText: React.FC<{shot: ShotProps; vertical: boolean; leftColumn?: boolean}> = ({shot, vertical, leftColumn}) => {
  const frame = useCurrentFrame();
  const pop = interpolate(frame, [0, 6], [0.8, 1], {extrapolateRight: 'clamp'});
  const lines = shot.overlay ?? [];
  if (!lines.length && !shot.tag) return null;
  return (
    <>
      {lines.length > 0 ? (
        <div
          style={{
            position: 'absolute',
            left: vertical ? 65 : 120,
            right: vertical ? 130 : leftColumn ? 1010 : 120,
            ...(leftColumn ? {left: 70} : {}),
            top: shot.overlayTop ?? (vertical ? 930 : leftColumn ? 180 : 120),
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: 12,
            transform: `scale(${pop})`,
            fontFamily: 'Arial, sans-serif',
            fontWeight: 800,
            textAlign: 'center',
          }}
        >
          {lines.map((l, i) => (
            <span
              key={i}
              style={{
                color: '#fff',
                background: shot.headline ? '#FFC23D' : 'rgba(11,31,58,0.9)',
                ...(shot.headline ? {color: '#0A1430', fontFamily: 'Inter, Arial, sans-serif', fontWeight: 900, letterSpacing: -4} : {}),
                padding: shot.headline ? '10px 44px' : '8px 22px',
                borderRadius: shot.headline ? 24 : 10,
                fontSize: shot.headline ? (leftColumn ? 100 : l.length > 24 ? 106 : 118) : vertical ? 54 : 56,
                lineHeight: 1.15,
              }}
            >
              {l}
            </span>
          ))}
        </div>
      ) : null}
      {shot.tag ? (
        <div
          style={{
            position: 'absolute',
            left: vertical ? 65 : 40,
            top: vertical ? 1180 : 40,
            color: '#fff',
            background: 'rgba(11,31,58,0.85)',
            padding: '4px 14px',
            borderRadius: 6,
            fontFamily: 'Arial, sans-serif',
            fontSize: vertical ? 28 : 24,
          }}
        >
          {shot.tag}
        </div>
      ) : null}
    </>
  );
};

// Corner tag: sits inside the 65 px right margin on a Short and gives way to the disclosure line while that shows.
const CornerTag: React.FC<{text: string; vertical: boolean; hideWhen: number[][]}> = ({text, vertical, hideWhen}) => {
  const frame = useCurrentFrame();
  if (hideWhen.some(([a, b]) => frame >= a && frame < b)) return null;
  return (
    <div
      style={{
        position: 'absolute',
        right: vertical ? 90 : 30,
        top: vertical ? 1180 : 30,
        opacity: 0.55,
        color: '#fff',
        background: 'rgba(11,31,58,0.7)',
        padding: '4px 12px',
        borderRadius: 6,
        fontFamily: 'Arial, sans-serif',
        fontSize: vertical ? 26 : 20,
      }}
    >
      {text}
    </div>
  );
};

// On-screen disclosure only (R-DISC): never in the narration or captions.
const DisclosureLayer: React.FC<{text: string; windows: number[][]; vertical: boolean; leftWhen?: number[][]}> = ({
  text,
  windows,
  vertical,
  leftWhen,
}) => {
  const frame = useCurrentFrame();
  const visible = windows.some(([a, b]) => frame >= a && frame < b);
  if (!visible || !text) return null;
  // beside a full-screen avatar on the right, the line wraps in the left column so it never covers the face
  const left = !vertical && (leftWhen ?? []).some(([a, b]) => frame >= a && frame < b);
  return (
    <div
      style={{
        position: 'absolute',
        left: vertical ? 65 : left ? 70 : 0,
        right: vertical ? 65 : left ? 1010 : 0,
        bottom: vertical ? 700 : left ? 260 : 290,
        lineHeight: left ? 1.7 : undefined,
        textAlign: 'center',
        color: '#fff',
        fontFamily: 'Arial, sans-serif',
        fontSize: vertical ? 28 : 48,
        fontWeight: vertical ? 400 : 700,
      }}
    >
      <span style={{background: vertical ? 'rgba(11,31,58,0.75)' : 'rgba(11,31,58,0.95)', padding: vertical ? '6px 20px' : '12px 32px', borderRadius: 8, textShadow: 'none', ...(left ? {boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'} as React.CSSProperties : {})}}>{text}</span>
    </div>
  );
};

// Call-to-action button: a large gold button, centered above the disclosure line and the caption band.
const CtaButton: React.FC<{text: string; vertical: boolean; leftColumn?: boolean}> = ({text, vertical, leftColumn}) => {
  const frame = useCurrentFrame();
  const pop = interpolate(frame, [0, 10], [0.85, 1], {extrapolateRight: 'clamp'});
  const fade = interpolate(frame, [0, 10], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <div
      style={{
        position: 'absolute',
        left: leftColumn ? 70 : 0,
        right: leftColumn ? 1010 : 0,
        top: vertical ? 1000 : 400,
        display: 'flex',
        justifyContent: 'center',
        opacity: fade,
        transform: `scale(${pop})`,
      }}
    >
      <span
        style={{
          background: '#F5B800',
          color: '#0B1F3A',
          fontFamily: 'Arial, sans-serif',
          fontWeight: 800,
          fontSize: vertical ? 64 : leftColumn ? 58 : 76,
          padding: vertical ? '22px 54px' : leftColumn ? '24px 48px' : '26px 78px',
          whiteSpace: 'nowrap',
          borderRadius: 22,
          boxShadow: '0 10px 40px rgba(0,0,0,0.45), 0 0 50px rgba(245,184,0,0.45)',
        }}
      >
        {text}
      </span>
    </div>
  );
};
