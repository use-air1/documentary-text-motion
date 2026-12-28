# Editorial standard (research-informed, not copied templates)

Motion should reveal information, not perform for its own sake. These techniques are original implementations of general typography properties; no third-party preset code or footage used.

- Adobe official text animator documentation explains range selectors and separately controllable opacity, position, scale and tracking. Our unit-based masks, controlled stagger and tracking settle apply these properties: https://helpx.adobe.com/uk/after-effects/desktop/animating-text/text-animation/animating-text.html
- Adobe official examples demonstrate per-character and per-word transforms and opacity: https://helpx.adobe.com/uk/after-effects/desktop/animating-text/text-animation-examples/examples-resources-text-animation.html
- Adobe explains ease-in/ease-out and speed curves: https://helpx.adobe.com/after-effects/desktop/animate-in-after-effects/speed-between-keyframes/speed.html . Implementation samples deterministic cubic smoothstep or cubic easing at each frame, not wall-clock animation.
- Premiere title-safe overlays reinforce avoiding edges and cropping: https://helpx.adobe.com/premiere/desktop/get-started/source-and-program-monitor-adjustments/set-overlay-settings.html ; https://helpx.adobe.com/au/premiere/desktop/get-started/source-and-program-monitor-adjustments/view-safe-zones-in-the-monitors.html . Start with 10% inset and verify actual platform crop and footage.
- W3C WCAG contrast guidance (web accessibility, conservative design reference, not a video compliance claim): https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum . Aim at least 4.5:1 ordinary text; check actual background. Use plate where needed.
- Adobe variable font axes: https://helpx.adobe.com/after-effects/desktop/variable-font-axes/work-with-variable-font-axes/working-with-variable-font-axes.html . This kit's weight emphasis crossfades regular/bold, NOT true axis interpolation.

## Choosing movement
- Orient date/location: tracking-close, date-place, fade-in. Avoid kinetic words competing with archival footage.
- Identify speaker: lower-third, lower-third-clean, source-credit. Avoid bouncing IDs.
- Direct attention: keyword-color, underline-draw, marker-reveal. Avoid highlighting everything.
- Documented sequence: chapter-kicker, line-mask, type-match. Avoid effects on each cut.
- Verified change: number-crossfade, number-roll, count-up. Avoid invented intermediate data/false precision.
- Quote: quote-reveal, quote-line. Avoid fabricated citations.
- Caption: caption-line, caption-focus. Avoid aggressive pops/unverified alignment.

For each clip choose one motion idea. Use stable 2+ second holds for short titles, longer for dense text; follow actual narration. Use a contrast scrim over real footage as needed. For credits follow original source/rights conditions. Match text should share meaningful word/position/aligned phrase without implying causal relation. No demo content factual. Use cuts or static titles for ordinary sections.
