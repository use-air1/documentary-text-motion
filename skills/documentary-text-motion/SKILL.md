---
name: documentary-text-motion
description: Select and render restrained documentary titles, masked reveals, smooth text animation, editorial emphasis, lower thirds, dates, count-up, source credits, evidence annotations, timeline anchors, data comparison and structured titles using a local deterministic 74-effect library. Use when asked for documentary typography and transparent text motion overlays. Not a general visual-effects or footage-generation tool.
---
# Documentary Text Motion

Use the fewest typographic movements that clarify narration or evidence. A hard cut to quiet held text is often better than unnecessary animation.

1. Read engine/CATALOG.md and engine/EDITORIAL.md. Determine purpose: orient, identify, explain verified data, quote, emphasize, transition or credit. Pick only an effect whose use matches the scene.
2. Copy complete engine folder to a writable local project. See engine/SETUP.md. The Python renderer works on existing projects without replacing a production plugin.
3. Render a brief test with actual verified wording and palette. Commands: python render.py list; python render.py info baseline-mask; python render.py render baseline-mask --output title.mp4 --params '{"text":"The turning point","duration":3.5,"in_time":0.7,"font":"serif","size":52}'.
4. For overlays over real footage, add --alpha and use a MOV output. Keep audio and footage intact on independent tracks. Retain JSON parameters alongside clip for repeatability.
5. Check rendered text at phone size, first/middle/last frames, and ordinary playback. Keep text away from faces, scores, real credits and subtitles; choose contrast and safe margins. Never use demo names/dates/values as evidence. For exact narration cues, time clip in/out against actual VO.
6. Keep entrance 0.5–0.9s and stable readable hold by default. No glow, bounce, generic pop or repetitive movement. Use same restrained palette and typography for coherent section, not every animation in sequence.

Use info to inspect preset defaults and editable parameters. Native output is frame-based; parameter file/source is editable handoff. Caption examples are visual techniques, not ASR/transcription or word-alignment. Number transitions need verified values. Character/token effects accept Latin text and common punctuation, preserving combining marks, and reject unsupported scripts. Whole-line effects use available font shaping; custom fonts must have glyph coverage. Never substitute guessed data, labels, rankings, or map coordinates. Refer to SETUP.md for explicit data fields and limits; preserve exact text in editable JSON.
