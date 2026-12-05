---
name: "longform-vs-video-script"
description: "Writes a Product A vs Product B affiliate comparison video package with fixed disclosure rules and per-video limits on generated pictures and clips."
---

# Long-Form VS Video Script

Writes one comparison video as a source file, then builds the exports from it. Each product can suit a different viewer. Name an overall winner only when the viewer's situation makes one clear.

## Setup

Clone the pipeline repo to /tmp/wdp (public, no token). If it already exists, pull instead. Use /tmp/wdp/skills/longform-vs-video-script/ for the config, reference and script files. Note the commit in the final message. If the clone fails, say so and stop.

## Fixed rules (every video, no override)

1. **On-screen disclosure.** The word "Sponsored" appears in the first few seconds. It appears again at each call-to-action button for as long as that button is on screen. A low-opacity corner tag runs for the whole video.
2. **Description.** The first line is the full site sentence: "Paid links: the companies on this page pay us a commission for sign-ups through our links, at no extra cost to you." Follow it with a link to https://workflowdynamicsllc.com/affiliate-disclosure/.
3. **No spoken disclosure.** The disclosure never appears in the narration, the narration file or the captions.
4. **Honest claims.** Every price, feature and limit has a source and a date. Every con is real. Do not invent claims or imply a feature that does not exist. Mark anything unverified [VERIFY AT PUBLISH].
5. **No copied vendor material.** No vendor UI, logo or pricing-page layout appears in any shot. Product screens are real captures from accounts Brody can use.
6. **Synthetic voice notice.** The video says the narration is a cloned voice. Use the exact wording in the repo config.

## Overridable defaults (per video)

Brody can change any of these for a single video. Record the override in the source file.

- **Generated pictures:** up to 10 per video. Each one illustrates a spoken line. It carries no fact, price or number.
- **Generated video clips:** up to 5 per video.
- **Generated visuals:** no product screen, price or pricing page is drawn or generated.
- Screenshots and real captures are not counted in either limit.

## Footage

- **GoHighLevel:** use the older footage bundle, in short pieces only and within its usage terms. Never as a full video.
- **Systeme.io:** use current captures from the R2 package folder.

## Workflow

1. **Intake.** Confirm Product A, Product B, the target viewer, the target length and any per-video overrides. Ask only for what is missing.
2. **Research.** Pull current pricing, features, limits and reviews from official pages and dated sources. Record each fact with its source and date. Apify research is optional, and its spend stays under the cap in the repo config.
3. **Hooks.** Write two hook candidates. Brody picks one, or the run uses candidate A when it is unattended, and the summary says so.
4. **Script.** Write one source file in the format given in the repo reference. Each scene has its spoken line, its visual and its source.
5. **Checks.** Confirm each fixed rule, each generated-visual count, that every fact has a source and date, that no vendor material appears and that the disclosure runs in the right places.
6. **Gate.** Show Brody the summary and wait for approval. Unattended runs continue after the checks.
7. **Exports.** Build the script, narration file, captions, description (with the disclosure line first) and packaging notes. Save them to R2 under inputs/[slug]/. If a package already exists with that name, ask before overwriting it.

## Output

Return the source file, the exports, and a short list of the generated pictures and clips used against their limits. Say whether the footage choices were applied and which lines still need verifying.

## Rules checked by lint

Every source file is checked by `scripts/lint.py` before the gate, and every export again after it is built. The full rule list, with what each rule checks, is in `references/script-rules.md`. Limits and wording come from `config.json`. A failed critical rule stops the run.
