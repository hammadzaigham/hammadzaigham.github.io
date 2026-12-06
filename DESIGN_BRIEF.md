# Research Atlas Editorial Design Brief

Faculty, prospective PhD advisors, and collaborators should understand Hammad Ahmed’s affiliation, research agenda, publications, and strongest verifiable evidence within 30–60 seconds.

## Composition

The portfolio uses an art-directed editorial publication layout inspired by clean academic broadsheets and the Nine Winged visual language:

1. **Hero**: Hammad Ahmed’s name, research role, concise research statement, Fall 2027 PhD context and immediate CV/Email/GitHub actions, paired with his actual portrait in a capsule frame with a 10px outer outline gap. No decorative contour artwork or redundant metadata strip.
2. **Research Interests**: One compact interactive constellation aligned with the portrait through shared grid tracks, linking each of the three research interests to evidence.
3. **Publications**: Immediately follows the introduction on a contrasting cool-neutral surface with clean bibliographic entries, complete author order, status, verified links, contributions and research figures.
4. **Selected Work**: Varied editorial compositions featuring real screenshots, publisher figures, and original conceptual SVG diagrams (RoadWatch, DyGRAV, PreySense, EV Authentication Survey, DWC-FastAuth, LegalBhai).
5. **Experience, Recognition & Contact**: Compact editorial lists leading into a dark, distinctive contact footer with Email, GitHub, ORCID, and CV links.

## Design system

Light mode (default) uses warm paper (`#f5f3ed`), deep ink (`#23252b`), cobalt (`#2457e7`), muted text (`#686960`), hairline dividers (`#d9d8cf`), and soft blue surfaces (`#e9ecf5`). Dark mode uses graphite surfaces (`#16171b` background, `#1d1f24` raised surface), readable muted text (`#a0a3ad`), crisp light ink (`#eceae4`), hairline borders (`#2d3038`), and matching cobalt accents (`#5b84f5`).

Typography pairs large editorial serif display headings (Palatino / Georgia / local serif) with selective italic `<em>` emphasis, clean system sans-serif body text, and monospaced uppercase labels for section numbers, dates, and technical metadata. No external font CDNs are required.

## Architecture and evidence

- Static Astro + TypeScript pages at the configured base, `/cv/`, and `/projects/[id]/`.
- Build-time CV rendering from `CV.tex` via the restricted TeX renderer.
- PhotoSwipe image explorer for project figures and screenshots.
- Shared CSS tokens, consistent header navigation, native anchor offsets based on sticky header height, and accessible entrance animations that respect reduced motion.
- No Blender, Three.js, WebGL, 3D modeling, GLB scenes, or generated AI artwork.
- Review-only submissions and private client materials remain excluded under the publication disclosure gate.
- Validate at 375px, 768px, 1280px, and 1600px, including keyboard navigation, reduced motion, no-JS, print, and non-root base-path builds.
