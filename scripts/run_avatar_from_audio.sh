#!/usr/bin/env bash
# Pod wrapper: Ditto avatar clips made from audio files that already exist in R2 (slices of one voice pass),
# so the lips match the narration that plays in the video. No Chatterbox step.
# Per slice: fetch R2 <SLICE_PREFIX>/<name>.wav, render Ditto at AVATAR_SIZE, upload <name>.mp4 to R2 outputs/<run>/.
# Env: RUN_NAME and SLICE_PREFIX (R2 folder of the wavs) and SLICES (space-separated names without .wav) are required;
#      AVATAR_SIZE (default 720x540), PHOTO_SRC (default the volume IMG_3004.png, the same as run_avatar_blocks.sh),
#      DITTO_TIMEOUT (default 900 s per slice), WATCHDOG (default 3000 s), HOLD (default 120 s),
#      secrets RUN_POD_API_KEY, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_ENDPOINT.
# The cutout is a separate run (scripts/run_cutout.sh).
set -uo pipefail
cd "$(dirname "$0")/.."
: "${RUN_NAME:?set RUN_NAME}"; : "${SLICE_PREFIX:?set SLICE_PREFIX}"; : "${SLICES:?set SLICES}"
AVATAR_SIZE="${AVATAR_SIZE:-720x540}"
LOG_DIR="${LOG_DIR:-/workspace-global/logs/$RUN_NAME}"; mkdir -p "$LOG_DIR"; export LOG_DIR
LOG="$LOG_DIR/run.log"
OUT=/root/avatar_out; mkdir -p "$OUT"
log() { echo "$(date -u +%T) $*" | tee -a "$LOG"; }
stage() { local n=$1 t0 rc=0; shift; t0=$(date +%s); "$@" || rc=$?; echo "STAGE $n rc=$rc seconds=$(( $(date +%s) - t0 ))" | tee -a "$LOG"; return $rc; }
( sleep "${WATCHDOG:-3000}"; echo "WATCHDOG_FIRED: terminating pod"; bash scripts/self_delete.sh terminate ) &
bash scripts/self_delete.sh check || { echo "SELF_CHECK_FAIL: aborting before any spend"; exit 1; }
git config --global --add safe.directory "*" 2>/dev/null || true
log "BOOT run=$RUN_NAME pipeline_commit=$(git rev-parse --short HEAD 2>/dev/null || echo no-git) slices=$SLICES prefix=$SLICE_PREFIX size=$AVATAR_SIZE"
for v in R2_ACCESS_KEY_ID R2_SECRET_ACCESS_KEY R2_ENDPOINT; do [ -n "${!v:-}" ] || { log "FAIL secret $v is empty"; exit 1; }; done
python3 -c "import boto3" 2>/dev/null || python3 -m pip install -q --break-system-packages boto3 >/dev/null 2>&1
fetch_slices() {
  python3 - <<PY 2>&1 | tee -a "$LOG"
import boto3, os
s3 = boto3.client("s3", endpoint_url=os.environ["R2_ENDPOINT"], aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"], aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"], region_name="auto")
for n in os.environ["SLICES"].split():
    d = "/root/%s.wav" % n
    s3.download_file("workflowdynamic", os.environ["SLICE_PREFIX"].rstrip("/") + "/" + n + ".wav", d); print("SLICE_OK", n, os.path.getsize(d))
PY
  return "${PIPESTATUS[0]}"
}
prep_photo() {
  local src=${PHOTO_SRC:-/workspace-global/inputs/IMG_3004.png}
  echo "PHOTO_SRC $(ffprobe -v error -show_entries stream=width,height -of csv=s=x:p=0 "$src")"
  local w=${AVATAR_SIZE%x*} h=${AVATAR_SIZE#*x}
  ffmpeg -loglevel error -y -i "$src" -vf "scale=${w}:${h}:force_original_aspect_ratio=increase,crop=${w}:${h}" /root/photo.png || return 1
  echo "PHOTO_USED /root/photo.png $(ffprobe -v error -show_entries stream=width,height -of csv=s=x:p=0 /root/photo.png)"
}
slice() {
  local n=$1
  echo "SLICE_SEC $n $(ffprobe -v error -show_entries format=duration -of csv=p=0 "/root/$n.wav")"
  stage "ditto_$n" env AUDIO="/root/$n.wav" PHOTO=/root/photo.png OUT="$OUT/$n.mp4" bash ditto/run_ditto.sh || return 1
  [ -s "$OUT/$n.mp4" ] && echo "DURATION $OUT/$n.mp4 $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/$n.mp4") s"
}
RC=0
(
  set -e
  stage setup bash scripts/setup_pod.sh
  stage preflight bash preflight/check_imports.sh
  stage fetch fetch_slices
  stage photo prep_photo
  for n in $SLICES; do slice "$n"; done
) || RC=$?
/root/venv_cap/bin/pip install -q boto3 >/dev/null 2>&1 || python3 -m pip install -q --break-system-packages boto3 >/dev/null 2>&1
PY=/root/venv_cap/bin/python; [ -x "$PY" ] || PY=python3
FILES=(); for n in $SLICES; do FILES+=("$OUT/$n.mp4"); done
FIN=$($PY scripts/finish.py "$RUN_NAME" "$RC" "${FILES[@]}" 2>&1); echo "$FIN"
if ! echo "$FIN" | grep -q '^UPLOAD_OK'; then
  mkdir -p "/workspace-global/outputs/$RUN_NAME" && cp "$OUT"/* "/workspace-global/outputs/$RUN_NAME/" 2>/dev/null
  echo "UPLOAD_FALLBACK kept in /workspace-global/outputs/$RUN_NAME"
fi
sleep "${HOLD:-120}"
bash scripts/self_delete.sh terminate
exit "$RC"
