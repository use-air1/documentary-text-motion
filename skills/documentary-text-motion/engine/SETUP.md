# Local setup
1. Install Python 3.10+ and FFmpeg / FFprobe on PATH.
2. Copy engine folder to writable project. Run python -m pip install -r requirements.txt.
3. python render.py list ; python render.py info lower-third.
4. Example: python render.py render baseline-mask --output title.mp4 --params '{"text":"Chapter 01","font":"serif","size":58,"duration":4,"in_time":0.7,"width":1920,"height":1080,"background":"#192b24","accent":"#c6a364"}'
5. Alpha: python render.py render lower-third --alpha --output title.mov --params '{"text":"Speaker name","secondary":"Verified role","duration":4,"width":1920,"height":1080}'. MOV uses lossless PNG RGBA; editor import support varies. FFmpeg compositing: ffmpeg -i footage.mp4 -i title.mov -filter_complex "[0:v][1:v]overlay=0:0:format=auto" -map 0:a? -c:v libx264 -pix_fmt yuv420p output.mp4. Trim/position overlay on timeline; not an asserted native Premiere/Resolve plug-in or editable NLE text layer.
6. Python API: from render import render; render("word-rise","title.mp4",fps=24,text="An unexpected result",duration=4)

Parameters (defaults via info): text, alternate, secondary, width/height, duration, in_time, easing (smooth/out/in-out/linear), intensity (0–2, spatial/blur/spacing emphasis), font (serif/italic/sans/bold or TrueType path), size (relative to 960×540 reference, scaled to fit canvas), color, accent, background, alpha, x/y (normalized position), units, start/end, keyword (zero-based). Some presets use specific layout anchors instead of all knobs. Data roll needs equal-length digit strings in text/alternate; count-up numeric start/end. Silent clips. Set --fps to match timeline. Main text auto-fits; inspect long secondaries/custom positions. Preview gallery: extract and open index.html.

No internet needed once dependencies installed. Samples are original illustrative examples.

## v1.1 practical additions and frame safety

Use `info ID` for exact default fields and samples, and replace all illustrative fields before real production. The 26 new styles use no automated inference, source reconstruction, or data calculation (except rendering the author-supplied numeric percentage).
- `text` is primary text; `secondary` is a verified attribution, chapter index or context; `alternate` is a second independently supplied value/text; `label_before`/`label_after` label paired values or scores.
- `point: [x,y]` is the explicit canvas coordinate for map-location or annotation-leader. Values range 0.05–0.95; verify the mapped point against actual footage. `x`/`y` position the label independently. These are not geographic coordinates.
- `percent` must be 0–100; percentage-bar formats that exact value and draws its proportion. `units` supplies units or range context. Count-up and rolling values are transitional, not verified interim data; use before-after/metric-unit when exact values matter.
- Main text dimensions are now scaled by min(width/960,height/540); this protects vertical-video sizing. Default safe-area layout adapts by shrinking text, and whole-line/multiline styles wrap long words at spaces; single-line styles reject explicit multiline rather than discard text. If text cannot fit safely above the minimum, render fails with a clear error; shorten it or split cards. Custom anchors near edges can be rejected. All actual frames check glyph and graphic alpha bounds within 2.5% canvas, and failure discards partial output. Default layout uses wider margins.
- Custom font paths: `font`, `secondary_font`, `emphasis_font` use a bundled alias (serif/italic/sans/bold) or a TrueType/OpenType path. FontTools checks glyph coverage; unsupported codepoints fail clearly. Token/letter/spacing effects accept Latin plus common punctuation/combining marks. Whole-line script shaping depends on Pillow/font and environment; complex scripts, RTL and emoji are not guaranteed. Validate actual language.
- `keyword` is a zero-based word index; keyword-rule and keyword-block preserve word meaning and position. Character effects group combining marks. Word/character reveals use fixed positions and restore whole-line shaping at settled end. Cumulative word/letter reveals are discrete author-controlled visual reveals, not word-synced ASR or subtitle timing.
- Source credit, captions, lower thirds and some structured cards choose semantic default positions; custom anchors override supported cases. Never assume safe overlay placement relative to faces, captions, real geographic labels or evidence. Review on actual footage.
- `--alpha` outputs MOV with PNG RGBA; output is silent and exact lossless frame alpha. Do not rename MP4 to MOV. NLE-specific support is unverified.
- JSON parameters are editable; original footage/audio stay untouched. This is a local renderer and skill, not a native text layer export or external service.

Example: `python render.py render before-after --output values.mp4 --params '{"text":"30","alternate":"18","label_before":"EARLIER","label_after":"LATER","duration":3}'`
Example: `python render.py render annotation-leader --alpha --output label.mov --params '{"text":"Verified source detail","point":[0.21,0.65],"x":0.57,"y":0.33,"width":1080,"height":1920}'`
Example: `python render.py render percentage-bar --output share.mp4 --params '{"percent":37.5,"secondary":"Verified share of total","duration":3.2}'`
- Compatibility IDs type-crossfade and number-crossfade now use clean optical fade-through, displaying only one phrase/value per frame rather than overprinting glyphs. Type-focus-swap likewise resolves one phrase at a time; type-match holds the common word prefix where present. Type-slide uses a real baseline clipping window. A deliberate reveal may partially mask glyphs only during its entrance/change; full text is held at the settled endpoint.
