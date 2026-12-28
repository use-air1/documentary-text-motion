# Documentary Text Motion 1.1.0 — QA report

**74 executable presets:** 48 original IDs retained, 26 new practical types. Exact input archive SHA-256 b6535e340174cc4811099a82961056f0b3ee9716cb47ea856082958a21afd0d2.

## Tested results
- All 74 effects rendered at 640 × 360, 24 fps, 67 frames per clip; 4,958 encoded preview frames. Each clip probed; concatenated reel decodes and separate gallery opens locally.
- 148 complete 24fps frame-sequence tests: all 74 in 16:9 (640 × 360) and 9:16 (360 × 640), 67 frames each, total 9,916 transparent-content frame inspections. Every frame checks canvas bounds and font glyph bounds; per-frame nonblank hold, settled endpoint hashes (except intentional closing fade), and motion discontinuity thresholds on continuous entrances. First/middle/last bounding boxes and sequence outcomes recorded in bundled JSON.
- 46 additional custom text sequence checks using both aspect ratios: long text, multiline wrapping, punctuation including accented letters, short names, custom colors/fonts/anchors, exact user-supplied data and source fields. Cumulative/stagger final extents and ink area compared with complete-line reference. All 46 passed.
- Seven separately encoded 360×640 alpha MOV samples, 36 frames each, decoded byte-for-byte equal to expected RGBA frames (252 total). Tested lossless alpha, safe positions, exact user wording and no audio.
- Six invalid-input tests (out-of-safe placement, unsupported token script, multiline on single-line mode, malformed roll, out-of-range percentage, missing glyph) rejected without leaving partial exports. 59 total custom checks.
- Full 1080×1920 lower-third alpha MOV and 1920×1080 multiline MP4, 24fps and 48 frames each, rendered/probed/decoded successfully.
- Reviewed all 74 midpoint thumbnails and selected first/mid/last images. Initial inherited overprinting during type and number swaps was corrected to clean single-phrase fade-through; shared-prefix match and true masked vertical slide corrected, and scoreboard/citation spacing refined; all affected presets re-rendered. Regression proves all 201 optical swap frames contain only one phrase.
- Frame test source and raw results bundled. Production assets remain editable through original parameter JSON plus renderer code.

## Limits
These are deterministic local rendering tests, not a universal claim that every arbitrary combination of long text, font, placement, language, editor or source shot is legible. Geometry failures reject rather than silently truncate. All preview wording, identities, amounts, map coordinates and dates are illustrative examples, not historical or statistical facts. Author supplies verified text/data/coordinates. Token effects support Latin text and common punctuation; Unicode combining marks grouped, missing glyphs rejected. Complex-script shaping, RTL, emoji and editor font substitutions need explicit review. Caption visual techniques are not ASR. Always inspect motion over the actual source footage, real safe zones, subtitles, face framing and contrast. Native NLE text import, Windows signed-in desktop/normal ChatGPT activation are not verified in this environment.
