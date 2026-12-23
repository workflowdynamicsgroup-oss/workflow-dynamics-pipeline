# still.sh props outprefix frame...
B=$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell | head -1); p=$1; o=$2; shift 2
cd /home/claude/wdp/remotion; cat > /tmp/stills.mjs <<J
import {selectComposition, renderStill, openBrowser} from '@remotion/renderer';
import fs from 'fs';
const props=JSON.parse(fs.readFileSync('$p'));
const browser=await openBrowser('chrome',{browserExecutable:'$B'});
const comp=await selectComposition({serveUrl:'/home/claude/work/bundle',id:'Long16x9',inputProps:props,puppeteerInstance:browser});
for(const f of process.argv.slice(2)){await renderStill({composition:comp,serveUrl:'/home/claude/work/bundle',output:'$o'+String(f).padStart(5,'0')+'.jpg',inputProps:props,frame:+f,imageFormat:'jpeg',jpegQuality:85,scale:0.5,puppeteerInstance:browser});}
await browser.close({silent:true});process.exit(0);
J
cp /tmp/stills.mjs ./stills.tmp.mjs; node stills.tmp.mjs "$@"; rm stills.tmp.mjs
