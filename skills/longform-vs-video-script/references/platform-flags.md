# Platform flags: AI content and paid promotion

Platform wording and policy change. Every item here carries `[VERIFY AT PUBLISH]` until checked against the current YouTube help pages on the day of upload. Do not state a setting name as confirmed unless it was just checked.

## Flags (set once, by code, in the manifest)

| Flag | True when | Upload checklist action |
|---|---|---|
| synthetic_voice | Always (Chatterbox is a synthetic voice, including the avatar's audio) | Altered or synthetic content disclosure, `[VERIFY AT PUBLISH]` |
| realistic_ai_visuals | Any FLUX still, any LTX clip, any generated backdrop, or a generated avatar | Altered or synthetic content disclosure, `[VERIFY AT PUBLISH]` |
| ai_person_visible | Avatar mode is generated | Altered or synthetic content disclosure for a realistic person; also the AI-generated profile setting, `[VERIFY AT PUBLISH]` |

Flags never appear in narration or on screen. They are platform settings only. The Chatterbox watermark is noted in the checklist.

## Paid promotion

Toggle ON for any video with an affiliate link. The on-screen disclosure does not replace it. `[VERIFY AT PUBLISH]` the current requirement. Record the setting in locked-facts and the upload checklist.

## Other upload items

Title (first line of description is the fixed site disclosure sentence from config.json, with the affiliate disclosure link on the next line), chapters, end-screen placement in the quiet left and right thirds, tags.
