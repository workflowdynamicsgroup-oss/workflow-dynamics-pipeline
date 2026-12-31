import React from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile} from 'remotion';
import {AvatarBlock} from './types';

// Ditto avatar, shown only inside the scripted avatar blocks.
// 16:9 corner (default): 384x288, flush bottom, 40 px from the left.
// 16:9 full (mode 'full'): 1440x1080, centered. Only for a window with no headline, disclosure or button on screen.
// 16:9 fullRight: the same size moved right, so the headline, disclosure and button sit in the left column, clear of the face.
// 9:16 corner (default): 216x162, 40 px from the left, top edge at 380 px.
// 9:16 full: 1440x1080, centered, top edge at 240 px, over the shot picture dimmed. The chest fades out above the app
// buttons, and the captions move below the chin (Captions.tsx). No headline or on-screen words in that window.
// The src is the VP9 alpha webm made by scripts/make_avatar_alpha.sh (matte merged into the Ditto video).
export const Avatar: React.FC<{src: string; vertical: boolean; offsetFrames?: number; mode?: AvatarBlock['mode']}> = ({src, vertical, offsetFrames, mode}) => {
  if (vertical && mode === 'full') {
    const fade = 'linear-gradient(180deg, #000 78%, transparent 100%)';
    return (
      <AbsoluteFill style={{overflow: 'hidden'}}>
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(8,22,48,0.45) 0%, rgba(8,22,48,0.55) 50%, rgba(8,22,48,0.9) 72%, rgba(8,22,48,0.95) 100%)'}} />
        <div style={{position: 'absolute', left: -180, top: 240, width: 1440, height: 1080, WebkitMaskImage: fade, maskImage: fade}}>
          <OffthreadVideo src={staticFile(src)} transparent muted startFrom={offsetFrames ?? 0} style={{width: '100%', height: '100%'}} />
        </div>
      </AbsoluteFill>
    );
  }
  const box: React.CSSProperties = vertical
    ? {position: 'absolute', left: 40, top: 380, width: 216, height: 162}
    : mode === 'full' || mode === 'fullRight'
      ? {position: 'absolute', left: mode === 'fullRight' ? 640 : 240, bottom: 0, width: 1440, height: 1080}
      : {position: 'absolute', left: 40, bottom: 0, width: 384, height: 288};
  return (
    <AbsoluteFill>
      <div style={box}>
        <OffthreadVideo src={staticFile(src)} transparent muted startFrom={offsetFrames ?? 0} style={{width: '100%', height: '100%'}} />
      </div>
    </AbsoluteFill>
  );
};
