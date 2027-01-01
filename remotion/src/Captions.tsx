import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {CaptionWord} from './types';

// Word-timed captions: 7 words per group in 16:9, 4 in 9:16.
// The word being spoken is highlighted in electric blue.
export const Captions: React.FC<{words: CaptionWord[]; vertical: boolean; centerWhen?: number[][]}> = ({words, vertical, centerWhen}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = (frame / fps) * 1000;
  let current = -1;
  for (let i = 0; i < words.length; i++) {
    if (words[i].startMs <= t) current = i;
    else break;
  }
  if (current < 0) return null;
  const perGroup = vertical ? 4 : 7;
  // a group never runs across the end of a sentence
  const groups: number[][] = [];
  words.forEach((w, i) => {
    const g = groups[groups.length - 1];
    if (!g || g.length >= perGroup || /[.?!]$/.test(words[i - 1].word)) groups.push([i]);
    else g.push(i);
  });
  const g = groups.find((x) => x.includes(current))!;
  const groupStart = g[0];
  const group = words.slice(groupStart, groupStart + g.length);

  // A dark plate sits behind the words so they stay readable on white cards and screenshots.
  const base: React.CSSProperties = {
    position: 'absolute',
    fontFamily: 'Arial Black, Arial, sans-serif',
    fontWeight: 900,
    color: '#fff',
    textTransform: 'uppercase',
    lineHeight: 1.45,
  };
  const plate: React.CSSProperties = {
    background: 'rgba(11,31,58,0.82)',
    padding: vertical ? '6px 18px' : '4px 18px',
    borderRadius: 12,
    boxDecorationBreak: 'clone',
    WebkitBoxDecorationBreak: 'clone',
  };
  const style: React.CSSProperties = vertical
    ? {...base, left: 65, right: 65, top: (centerWhen ?? []).some(([a, b]) => frame >= a && frame < b) ? 965 : 640, fontSize: 66, textAlign: 'center'}
    : (centerWhen ?? []).some(([a, b]) => frame >= a && frame < b)
      ? {...base, left: 160, right: 160, bottom: 70, fontSize: 54, textAlign: 'center'}
      : {...base, left: 464, right: 80, bottom: 70, fontSize: 54};

  return (
    <div style={style}>
      <span style={plate}>
        {group.map((w, i) => (
          <React.Fragment key={`${groupStart + i}`}>
            <span style={{color: groupStart + i === current ? '#4DA3FF' : '#fff'}}>{w.word}</span>{' '}
          </React.Fragment>
        ))}
      </span>
    </div>
  );
};
