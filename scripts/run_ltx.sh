#!/usr/bin/env bash
# Pod wrapper: LTX-2.5 distilled test clips on ONE GPU pod (48 GB card or larger). Same shape as the retired Wan batch wrapper (removed 2026-12-01; see git history).
# Order: self-delete check, gated-repo preflight, setup, weights (HF or volume) to local disk, one clip per TSV row (each verified with ffprobe),
# summary with seconds and peak VRAM per clip, R2 upload, hold, self-delete. A verified clip is skipped on resume; a failed clip is retried once.
# TSV columns: id<TAB>shot<TAB>mode(i2v|t2v)<TAB>image R2 key or -<TAB>width<TAB>height<TAB>frames<TAB>prompt
# Env: RUN_NAME (required), LTX_COMMIT (pinned LTX-2 commit, required on a pod), PROMPTS (default ltx/prompts_test.tsv), WATCHDOG (default 3000 s),
#      PER_CLIP_MAX (default 1200 s), HOLD (default 120 s), PRICE_PER_HR (for the cost line), WEIGHTS_FROM (hf = download from Hugging Face, default; volume = copy from MODEL_SRC),
#      QUANT (default fp8-cast), OFFLOAD (default cpu), SEED (default 42), DRY_RUN=1 (local test: stub generator, no setup, no download, no pod calls),
#      pod secrets RUN_POD_API_KEY, HF_TOKEN, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_ENDPOINT.
# Rules from the model page: frames % 8 == 1; width and height divisible by 32 (the two-stage upscale wants 64: all sizes here are).
set -uo pipefail
cd "$(dirname "$0")/.."
: "${RUN_NAME:?set RUN_NAME}"
DRY_RUN="${DRY_RUN:-0}"
PROMPTS="${PROMPTS:-ltx/prompts_test.tsv}"; PER_CLIP_MAX="${PER_CLIP_MAX:-1200}"; SEED="${SEED:-42}"
QUANT="${QUANT:-fp8-cast}"; OFFLOAD="${OFFLOAD:-cpu}"; WEIGHTS_FROM="${WEIGHTS_FROM:-hf}"
LOG_DIR="${LOG_DIR:-/workspace-global/logs/$RUN_NAME}"; mkdir -p "$LOG_DIR" 2>/dev/null || { LOG_DIR="/tmp/logs/$RUN_NAME"; mkdir -p "$LOG_DIR"; }; export LOG_DIR
LOG="$LOG_DIR/run.log"
OUT="${OUT:-/root/ltx_out}"; mkdir -p "$OUT"; IMG="${IMG:-/root/ltx_in}"; mkdir -p "$IMG"
LTX_DIR="${LTX_DIR:-/root/LTX-2}"; MODEL_DST="${MODEL_DST:-/root/models/ltx-2.5}"; MODEL_SRC="${MODEL_SRC:-/workspace-global/models/ltx-2.5}"
HF_REPO="Lightricks/LTX-2.5"
FILES="diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors vae/ltx-2.5-video-vae-bf16.safetensors vae/ltx-2.5-audio-vae-bf16.safetensors model_patches/ltx-2.5-duration-head-bf16.safetensors latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"
log() { echo "$(date -u +%T) $*" | tee -a "$LOG"; }
terminate() { if [ "$DRY_RUN" = 1 ]; then echo "DRY_RUN: would terminate pod"; else bash scripts/self_delete.sh terminate; fi; }
SMI_PID=""
if [ "$DRY_RUN" != 1 ]; then
  ( sleep "${WATCHDOG:-3000}"; echo "WATCHDOG_FIRED: terminating pod"; bash scripts/self_delete.sh terminate ) &
  bash scripts/self_delete.sh check || { echo "SELF_CHECK_FAIL: aborting before any spend"; exit 1; }
  git config --global --add safe.directory "*" 2>/dev/null || true
fi
log "BOOT run=$RUN_NAME pipeline_commit=$(git rev-parse --short HEAD 2>/dev/null || echo no-git) wrapper_sha256=$(sha256sum "$0" | cut -c1-16) ltx_commit=${LTX_COMMIT:-none} quant=$QUANT offload=$OFFLOAD weights=$WEIGHTS_FROM"
SUMMARY="$OUT/summary.tsv"; printf 'id\tshot\tmode\tstatus\tgen_s\tvram_peak_mb\tsize\tfps\tframes\n' > "$SUMMARY"
finish() {  # $1 = exit code
  [ -n "$SMI_PID" ] && kill "$SMI_PID" 2>/dev/null
  [ "$DRY_RUN" = 1 ] || python3 -m pip install -q --break-system-packages boto3 >/dev/null 2>&1
  for f in "$OUT"/*.mp4; do [ -s "$f" ] && echo "DURATION $f $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" 2>/dev/null </dev/null) s"; done
  FIN=$(python3 scripts/finish.py "$RUN_NAME" "$1" "$OUT"/*.mp4 "$SUMMARY" 2>&1); echo "$FIN"
  if ! echo "$FIN" | grep -q '^UPLOAD_OK'; then
    mkdir -p "/workspace-global/outputs/$RUN_NAME" 2>/dev/null && cp "$OUT"/*.mp4 "$SUMMARY" "/workspace-global/outputs/$RUN_NAME/" 2>/dev/null
    echo "UPLOAD_FALLBACK clips kept in /workspace-global/outputs/$RUN_NAME"
  fi
  [ "$DRY_RUN" = 1 ] || sleep "${HOLD:-120}"
  terminate; exit "$1"
}
die() { log "FAIL $*"; echo "STAGE ltx rc=1 seconds=0" | tee -a "$LOG"; finish 1; }
[ -s "$PROMPTS" ] || die "prompts file $PROMPTS missing or empty"
n_prompts=$(grep -c . "$PROMPTS"); log "PROMPTS $PROMPTS n=$n_prompts"
# Check every row before any spend: mode, frames % 8 == 1, sizes divisible by 32, image key present for i2v.
while IFS=$'\t' read -r id shot mode key w h fr prompt <&3; do
  [ -z "${id:-}" ] && continue
  case "$mode" in i2v) [ "$key" != "-" ] && [ -n "$key" ] || die "row $id is i2v without an image key";; t2v) ;; *) die "row $id has mode '$mode'";; esac
  [ $(( (fr - 1) % 8 )) -eq 0 ] || die "row $id frames $fr is not 8n+1"
  [ $(( w % 32 )) -eq 0 ] && [ $(( h % 32 )) -eq 0 ] || die "row $id size ${w}x${h} not divisible by 32"
done 3< "$PROMPTS"
if [ "$DRY_RUN" != 1 ]; then
  : "${LTX_COMMIT:?set LTX_COMMIT to the pinned LTX-2 commit}"; : "${HF_TOKEN:?set HF_TOKEN}"
  t0=$(date +%s)
  # Gated repo preflight: 200 or 302 means the license was accepted for this token; 401/403 stops before any download.
  code=$(curl -s -o /dev/null -w '%{http_code}' -I -H "Authorization: Bearer $HF_TOKEN" "https://huggingface.co/$HF_REPO/resolve/main/vae/ltx-2.5-audio-vae-bf16.safetensors")
  log "HF_PREFLIGHT http=$code"; { [ "$code" = 200 ] || [ "$code" = 302 ]; } || die "Hugging Face gated repo returned $code (license not accepted for this token?)"
  log "GPU $(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>&1 | head -1)  RAM_GB=$(free -g | awk '/Mem:/{print $2}')  DISK_FREE_GB=$(df -BG --output=avail /root | tail -1 | tr -dc 0-9)"
  step_rc=0
  ( set -e
    python3 -m pip install -q --break-system-packages uv boto3 "huggingface_hub[cli]"
    rm -rf "$LTX_DIR"; for i in 1 2 3 4; do git clone -q https://github.com/Lightricks/LTX-2.git "$LTX_DIR" && break; sleep 8; done
    git -C "$LTX_DIR" checkout -q "$LTX_COMMIT"; [ "$(git -C "$LTX_DIR" rev-parse HEAD)" = "$LTX_COMMIT" ] || { echo "LTX_COMMIT_MISMATCH"; exit 1; }
    echo "CODE_OK ltx $(git -C "$LTX_DIR" rev-parse --short HEAD)"
    HERE="$PWD"; cd "$LTX_DIR" && python3 -I "$HERE/scripts/strip_natten.py" packages/ltx-core/pyproject.toml && uv sync >/dev/null
    uv run python -c "import torch; assert torch.cuda.is_available(); print('TORCH_OK', torch.__version__, torch.version.cuda)"
    echo SETUP_DONE ) 2>&1 | tee -a "$LOG" | grep -E "CODE_OK|TORCH_OK|SETUP_DONE|FAIL|MISMATCH|Error|error:"; step_rc=${PIPESTATUS[0]}
  echo "STAGE setup rc=$step_rc seconds=$(( $(date +%s) - t0 ))" | tee -a "$LOG"; [ "$step_rc" = 0 ] || die "setup failed"
  # Weights to pod local disk (about 66 GiB): from Hugging Face, or from the volume copy.
  t1=$(date +%s); mkdir -p "$MODEL_DST"
  if [ "$WEIGHTS_FROM" = volume ]; then
    for f in $FILES; do mkdir -p "$MODEL_DST/$(dirname "$f")"; sz=$(stat -c %s "$MODEL_SRC/$f") || die "$f missing on the volume"; bash scripts/chunk_copy.sh "$MODEL_SRC/$f" "$MODEL_DST/$f" "$sz" 16 2>>"$LOG" || die "copy failed for $f"; done
  else
    ( cd "$LTX_DIR" && HF_HUB_ENABLE_HF_TRANSFER=0 hf download "$HF_REPO" $FILES --local-dir "$MODEL_DST" ) 2>&1 | tr '\r' '\n' | { grep -E -i "error|fail|401|403" || true; } | tee -a "$LOG"
  fi
  for f in $FILES; do [ -s "$MODEL_DST/$f" ] || die "weights file missing after fetch: $f"; done
  log "WEIGHTS_DONE bytes=$(du -sb "$MODEL_DST" | cut -f1) seconds=$(( $(date +%s) - t1 ))"; echo "STAGE weights rc=0 seconds=$(( $(date +%s) - t1 ))" | tee -a "$LOG"
  # Input pictures from R2.
  python3 - "$PROMPTS" "$IMG" <<'PY' 2>&1 | tee -a "$LOG" || die "image fetch failed"
import boto3, os, sys
rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1]) if l.strip()]
s3 = boto3.client("s3", endpoint_url=os.environ["R2_ENDPOINT"], aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"], aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"], region_name="auto")
for r in rows:
    if r[2] == "i2v":
        dst = os.path.join(sys.argv[2], r[0] + os.path.splitext(r[3])[1]); s3.download_file("workflowdynamic", r[3], dst); print("IMG_FETCH_OK", r[0], os.path.getsize(dst))
PY
  [ "${PIPESTATUS[0]}" = 0 ] || die "image fetch failed"
  ( while true; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1 >> "$OUT/vram.txt"; sleep 3; done ) & SMI_PID=$!
fi
gen() {  # $1 id, $2 mode, $3 width, $4 height, $5 frames, $6 prompt, $7 output
  if [ "$DRY_RUN" = 1 ]; then ffmpeg -nostdin -v error -y -f lavfi -i "testsrc=size=${3}x${4}:rate=24" -frames:v "$5" -pix_fmt yuv420p "$7"; return; fi
  local img=(); if [ "$2" = i2v ]; then img=(--image "$(ls "$IMG/$1".* | head -1)" 0 1.0); fi
  ( cd "$LTX_DIR" || exit 97
    timeout "$PER_CLIP_MAX" uv run python -u -m ltx_pipelines.distilled \
      --transformer-path "$MODEL_DST/diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors" \
      --text-encoder-path "$MODEL_DST/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors" \
      --video-vae-path "$MODEL_DST/vae/ltx-2.5-video-vae-bf16.safetensors" \
      --audio-vae-path "$MODEL_DST/vae/ltx-2.5-audio-vae-bf16.safetensors" \
      --duration-head-path "$MODEL_DST/model_patches/ltx-2.5-duration-head-bf16.safetensors" \
      --spatial-upsampler-path "$MODEL_DST/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors" \
      --quantization "$QUANT" --offload "$OFFLOAD" \
      --width "$3" --height "$4" --num-frames "$5" --seed "$SEED" "${img[@]}" \
      --prompt "$6" --output-path "$7" </dev/null 2>&1 | tr '\r' '\n' | { grep -v -i "it/s\]\|s/it\]" || true; } >> "$LOG"
    exit "${PIPESTATUS[0]}" )  # the generator's own exit code, not grep's
}
probe() {  # prints "WxH fps frames"; frames counted, never trusted from metadata
  local f=$1 w h r n
  IFS=, read -r w h r n < <(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=width,height,r_frame_rate,nb_read_frames -of csv=p=0 "$f" 2>/dev/null </dev/null)
  echo "${w:-0}x${h:-0} ${r:-0} ${n:-0}"
}
ok=0; bad=0; t2=$(date +%s)
while IFS=$'\t' read -r id shot mode key w h fr prompt <&3; do
  [ -z "${id:-}" ] && continue
  f="$OUT/ltx_${id}_${shot}.mp4"; status=failed; t3=$(date +%s); : > "$OUT/vram.txt" 2>/dev/null
  for attempt in 1 2; do
    rm -f "$f"; log "LTX_START $id $shot $mode ${w}x${h} frames=$fr attempt $attempt"
    if gen "$id" "$mode" "$w" "$h" "$fr" "$prompt" "$f"; then read -r psize pfps pn < <(probe "$f"); [ "$pn" = "$fr" ] && { status=ok; break; }; log "LTX_FRAMES_MISMATCH $id want=$fr got=$pn"; fi
    log "LTX_ATTEMPT_FAIL $id $shot attempt $attempt"
  done
  vram=$(sort -n "$OUT/vram.txt" 2>/dev/null | tail -1); vram="${vram:-0}"
  if [ "$status" = ok ]; then log "LTX_DONE $f size=$psize fps=$pfps frames=$pn gen_s=$(( $(date +%s) - t3 )) vram_peak_mb=$vram"; ok=$((ok+1)); else bad=$((bad+1)); rm -f "$f"; psize=-; pfps=-; pn=-; fi
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$id" "$shot" "$mode" "$status" "$(( $(date +%s) - t3 ))" "$vram" "$psize" "$pfps" "$pn" >> "$SUMMARY"
done 3< "$PROMPTS"
RC=0; [ "$bad" = 0 ] && [ "$ok" = "$n_prompts" ] || { log "FAIL ok=$ok bad=$bad want=$n_prompts"; RC=1; }
echo "STAGE ltx rc=$RC seconds=$(( $(date +%s) - t2 ))" | tee -a "$LOG"; cat "$SUMMARY" | tee -a "$LOG"
[ -n "${PRICE_PER_HR:-}" ] && log "COST_EST generation_only=$(python3 -c "print(round($(( $(date +%s) - t2 ))*$PRICE_PER_HR/3600,3))") usd at $PRICE_PER_HR/hr (the run total is in the pod's real lifetime)"
finish "$RC"
