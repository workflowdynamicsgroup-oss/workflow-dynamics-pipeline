// Mirrors the props written by props/build_props.py, plus the optional fields
// the composition needs (narrationSrc, avatarBlocks, compare rows).
import {ChartProps} from './Charts';

export type ShotKind = 'chart' | 'wan' | 'still' | 'broll' | 'stat' | 'screen' | 'clip' | 'picture' | 'plain';

export type CompareRow = {label: string; a: string; b: string};

export type Compare = {
  kind: string;
  a: string;
  b: string;
  rows: CompareRow[];
};

export type BarItem = {label: string; value: number; display: string; win: boolean};

export type StatProps = {
  value: string;
  label: string;
  source: string;
  compare?: Compare;
  bg?: string; // public path of a still shown dimmed behind the chart (set from the script's Backdrop line)
  drop?: number; // moves a 9:16 stat card down this many px, clear of a two-line caption
  bars?: BarItem[]; // head-to-head bars for a Short (VersusCard)
};

export type ShotProps = {
  id: string;
  startSec: number;
  endSec: number;
  kind: ShotKind;
  src: string;
  stat?: StatProps;
  chart?: ChartProps; // long-form chart that moves with the voice (Charts.tsx)
  headline?: boolean; // hook: overlay lines drawn large
  overlay?: string[]; // on-screen text lines for this shot (Shorts)
  overlayTop?: number; // 16:9 only: overlay top in px, when the default 120 covers text on screen
  tag?: string; // small label such as "2022 layout" on an older product screen
  focus?: {x: number; y: number; w: number; hold?: boolean}; // 16:9 clips: ease in to this crop (1920x1080 px of the clip); hold = start there
  panel?: {x: number; y: number; w: number; h: number; srcW: number; width?: number; top?: number; bg?: string; ring?: {x: number; y: number; w: number; h: number; atSec: number}}; // 9:16 clip: a close-up of a real recording on a dimmed picture, with an optional gold ring (all in source px)
  hook?: {top: string; big: string}; // 9:16 opening headline: one white line and one large gold line above the captions
  rate?: number; // playback rate for a clip slightly shorter than its window (0.85 to 1)
};

export type CaptionWord = {word: string; startMs: number; endMs: number};

export type AvatarBlock = {src: string; startSec: number; endSec: number; offsetSec?: number; mode?: 'full' | 'fullRight' | 'corner'}; // mode is 16:9 only, default corner

export type VideoProps = {
  format: '16x9' | '9x16';
  fps: number;
  durationSec: number;
  shots: ShotProps[];
  captions: CaptionWord[];
  disclosure: string;
  disclosureWindowsSec: [number, number][];
  cornerTag: string;
  grade?: boolean; // light blue grade over video clips (Shorts)
  narrationSrc?: string;
  avatarBlocks?: AvatarBlock[];
  screenText?: {text: string; startSec: number; endSec: number; top?: number}[]; // timed on-screen words, separate from the shot cuts
  ctaButtons?: {text: string; startSec: number; endSec: number}[]; // call-to-action button windows
};
