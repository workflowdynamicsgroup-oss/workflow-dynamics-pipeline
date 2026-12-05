import React from 'react';
import {
  AbsoluteFill,
  Audio,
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
import {CompareCard, StatCard} from './Compare';
import {Avatar} from './Avatar';

const toFrame = (sec: number, fps: number) => Math.round(sec * fps);

// Slow push-in on stills (the direction is a fixed zoom-in for now).
const Still: React.FC<{src: string}> = ({src}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const scale = interpolate(frame, [0, durationInFrames], [1, 1.08], {
    extrapolateRight: 'clamp',
  });
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Img
        src={staticFile(src)}
        style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${scale})`}}
      />
    </AbsoluteFill>
  );
};

// Light blue grade over generated and stock clips so a mixed set reads as one look: a hue tint plus a navy lift
// that turns pure black into deep blue. Real product captures are never graded.
const Grade: React.FC = () => (
  <>
    <AbsoluteFill style={{backgroundColor: '#1E6BFF', mixBlendMode: 'color', opacity: 0.32}} />
    <AbsoluteFill style={{backgroundColor: '#0B2A5C', mixBlendMode: 'screen', opacity: 0.4}} />
  </>
);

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
    case 'still':
      return <Still src={shot.src} />;
    case 'picture':
      return (
        <AbsoluteFill style={{backgroundColor: '#F4F7FB', padding: 120}}>
          <Img src={staticFile(shot.src)} style={{width: '100%', height: '100%', objectFit: 'contain'}} />
        </AbsoluteFill>
      );
    case 'screen':
    case 'clip':
      if (/\.(png|jpe?g)$/i.test(shot.src)) {
        // a real page capture is a picture: show it whole on a dark backdrop
        return (
          <AbsoluteFill style={{backgroundColor: '#0B1F3A'}}>
            <Img src={staticFile(shot.src)} style={{width: '100%', height: '100%', objectFit: 'contain'}} />
          </AbsoluteFill>
        );
      }
      return (
        <AbsoluteFill>
          <OffthreadVideo src={staticFile(shot.src)} muted style={{width: '100%', height: '100%', objectFit: 'contain'}} />
        </AbsoluteFill>
      );
    case 'stat':
      if (shot.stat?.compare) {
        return <CompareCard stat={shot.stat} vertical={format === '9x16'} />;
      }
      return shot.stat ? <StatCard stat={shot.stat} /> : null;
    default:
      return null;
  }
};

export const Main: React.FC<VideoProps> = (p) => {
  const {fps} = useVideoConfig();
  const vertical = p.format === '9x16';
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
            <ShotText shot={s} vertical={vertical} />
          </Sequence>
        );
      })}

      {(p.avatarBlocks ?? []).map((b, i) => {
        const from = toFrame(b.startSec, fps);
        const to = toFrame(b.endSec, fps);
        return (
          <Sequence key={`avatar-${i}`} from={from} durationInFrames={Math.max(1, to - from)}>
            <Avatar src={b.src} vertical={vertical} offsetFrames={toFrame(b.offsetSec ?? 0, fps)} />
          </Sequence>
        );
      })}

      <Captions words={p.captions} vertical={vertical} />

      <DisclosureLayer
        text={p.disclosure}
        windows={disclosureFrames}
        ctaWindows={(p.ctaButtons ?? []).map((b) => [toFrame(b.startSec, fps), toFrame(b.endSec, fps)])}
        vertical={vertical}
      />

      <CtaLayer
        buttons={(p.ctaButtons ?? []).map((b) => ({from: toFrame(b.startSec, fps), to: toFrame(b.endSec, fps), text: b.text}))}
        vertical={vertical}
      />

      <NoticeLayer
        text={p.noticeText ?? ''}
        windows={(p.noticeWindowsSec ?? []).map(([a, b]) => [toFrame(a, fps), toFrame(b, fps)])}
        vertical={vertical}
      />

      <CornerTag text={p.cornerTag} vertical={vertical} hideWhen={disclosureFrames} opacity={p.cornerTagOpacity ?? 0.55} />
    </AbsoluteFill>
  );
};

// Per-shot on-screen text and the older-layout tag. The 9:16 position sits in the clear band
// (y 900 to 1250), below the avatar corner and the caption band, inside the 65 px side margins.
const ShotText: React.FC<{shot: ShotProps; vertical: boolean}> = ({shot, vertical}) => {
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
            right: vertical ? 130 : 120,
            top: vertical ? 930 : 120,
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
                background: 'rgba(11,31,58,0.82)',
                padding: '8px 22px',
                borderRadius: 10,
                fontSize: vertical ? 54 : 56,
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
const CornerTag: React.FC<{text: string; vertical: boolean; hideWhen: number[][]; opacity: number}> = ({text, vertical, hideWhen, opacity}) => {
  const frame = useCurrentFrame();
  if (hideWhen.some(([a, b]) => frame >= a && frame < b)) return null;
  return (
    <div
      style={{
        position: 'absolute',
        right: vertical ? 90 : 30,
        top: vertical ? 1180 : 30,
        opacity,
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

// Call-to-action button: shows for its window, just above the disclosure line, which shows for the same window.
const CtaLayer: React.FC<{buttons: {from: number; to: number; text: string}[]; vertical: boolean}> = ({buttons, vertical}) => {
  const frame = useCurrentFrame();
  const b = buttons.find((x) => frame >= x.from && frame < x.to);
  if (!b) return null;
  const pop = interpolate(frame - b.from, [0, 8], [0.85, 1], {extrapolateRight: 'clamp'});
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        top: vertical ? 120 : 36,
        display: 'flex',
        justifyContent: 'center',
        transform: `scale(${pop})`,
      }}
    >
      <span
        style={{
          background: '#1E6BFF',
          color: '#fff',
          fontFamily: 'Arial, sans-serif',
          fontWeight: 700,
          fontSize: vertical ? 34 : 38,
          padding: '14px 34px',
          borderRadius: 14,
          boxShadow: '0 4px 14px rgba(0,0,0,0.35)',
        }}
      >
        {b.text}
      </span>
    </div>
  );
};

// Synthetic-voice notice: on screen only, just above the disclosure line (R-AIFLAG).
const NoticeLayer: React.FC<{text: string; windows: number[][]; vertical: boolean}> = ({text, windows, vertical}) => {
  const frame = useCurrentFrame();
  const visible = windows.some(([a, b]) => frame >= a && frame < b);
  if (!visible || !text) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: vertical ? 65 : 0,
        right: vertical ? 65 : 0,
        bottom: vertical ? 760 : 350,
        textAlign: 'center',
        color: '#fff',
        fontFamily: 'Arial, sans-serif',
        fontSize: vertical ? 26 : 28,
      }}
    >
      <span style={{background: 'rgba(11,31,58,0.75)', padding: '6px 20px', borderRadius: 8}}>{text}</span>
    </div>
  );
};

// On-screen disclosure only (R-DISC): never in the narration or captions.
const DisclosureLayer: React.FC<{text: string; windows: number[][]; ctaWindows: number[][]; vertical: boolean}> = ({
  text,
  windows,
  ctaWindows,
  vertical,
}) => {
  const frame = useCurrentFrame();
  const visible = windows.some(([a, b]) => frame >= a && frame < b);
  if (!visible || !text) return null;
  const underCta = ctaWindows.some(([a, b]) => frame >= a && frame < b);
  return (
    <div
      style={{
        position: 'absolute',
        left: vertical ? 65 : 0,
        right: vertical ? 65 : 0,
        ...(underCta ? {top: vertical ? 120 + 70 : 36 + 76} : {bottom: vertical ? 700 : 290}),
        textAlign: 'center',
        color: '#fff',
        fontFamily: 'Arial, sans-serif',
        fontSize: vertical ? 28 : 30,
      }}
    >
      <span style={{background: 'rgba(11,31,58,0.75)', padding: '6px 20px', borderRadius: 8, textShadow: 'none'}}>{text}</span>
    </div>
  );
};
