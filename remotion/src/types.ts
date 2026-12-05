// Mirrors the props written by props/build_props.py, plus the optional fields
// the composition needs (narrationSrc, avatarBlocks, compare rows).
export type ShotKind = 'wan' | 'still' | 'broll' | 'stat' | 'screen' | 'clip' | 'picture';

export type CompareRow = {label: string; a: string; b: string};

export type Compare = {
  kind: string;
  a: string;
  b: string;
  rows: CompareRow[];
};

export type StatProps = {
  value: string;
  label: string;
  source: string;
  compare?: Compare;
};

export type ShotProps = {
  id: string;
  startSec: number;
  endSec: number;
  kind: ShotKind;
  src: string;
  stat?: StatProps;
  overlay?: string[]; // on-screen text lines for this shot (Shorts)
  tag?: string; // small label such as "2022 layout" on an older product screen
  rate?: number; // playback rate for a clip slightly shorter than its window (0.85 to 1)
};

export type CaptionWord = {word: string; startMs: number; endMs: number};

export type AvatarBlock = {src: string; startSec: number; endSec: number; offsetSec?: number};

export type VideoProps = {
  format: '16x9' | '9x16';
  fps: number;
  durationSec: number;
  shots: ShotProps[];
  captions: CaptionWord[];
  disclosure: string;
  disclosureWindowsSec: [number, number][];
  cornerTag: string;
  cornerTagOpacity?: number; // from config disclosure.corner_tag_opacity
  ctaButtons?: {startSec: number; endSec: number; text: string}[]; // call-to-action buttons from the source file
  noticeText?: string; // synthetic-voice notice, on screen only
  noticeWindowsSec?: [number, number][];
  grade?: boolean; // light blue grade over video clips (Shorts)
  narrationSrc?: string;
  avatarBlocks?: AvatarBlock[];
};
