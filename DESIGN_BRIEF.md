# Research Atlas Editorial Design Brief

Faculty, prospective PhD advisors, and collaborators should understand Hammad Ahmed’s affiliation, research agenda, publications, and strongest verifiable evidence within 30–60 seconds.

## Composition

The portfolio uses an art-directed editorial publication layout inspired by clean academic broadsheets and the Nine Winged visual language:

1. **Hero**: A split composition pairing Hammad Ahmed’s identity, USM affiliation, concise research statement, Fall 2027 PhD context, and immediate CV/Email/GitHub actions on the left with an original cobalt contour 2D Canvas composition on the right (with static SVG/HTML fallback when JavaScript is disabled, `prefers-reduced-motion` support, and automatic pausing when scrolled out of the viewport or when the tab is hidden).
2. **Publications**: Immediately follows the hero with clean bibliographic entries, complete author order, Hammad’s authorship visually distinguished, venue/year, status, verified DOI/paper links, contribution summaries, and relevant research figures.
3. **Research Pillars**: Three restrained editorial columns—Embodied AI & 3D Perception, Intelligent Mobility, and Trusted Systems—each linked directly to published or verifiable project evidence.
4. **Selected Work**: Varied editorial compositions featuring real screenshots, publisher figures, and original conceptual SVG diagrams (RoadWatch, DyGRAV, PreySense, EV Authentication Survey, DWC-FastAuth, LegalBhai).
5. **Experience, Recognition & Contact**: Compact editorial lists leading into a dark, distinctive contact footer with Email, GitHub, ORCID, and CV links.

## Design system

Light mode (default) uses warm paper (`#f5f3ed`), deep ink (`#23252b`), cobalt (`#2457e7`), muted text (`#686960`), hairline dividers (`#d9d8cf`), and soft blue surfaces (`#e9ecf5`). Dark mode uses graphite surfaces (`#16171b` background, `#1d1f24` raised surface), readable muted text (`#a0a3ad`), crisp light ink (`#eceae4`), hairline borders (`#2d3038`), and matching cobalt accents (`#5b84f5`).

Typography pairs large editorial serif display headings (Palatino / Georgia / local serif) with selective italic `<em>` emphasis, clean system sans-serif body text, and monospaced uppercase labels for section numbers, dates, and technical metadata. No external font CDNs are required.

## Architecture and evidence

- Static Astro + TypeScript pages at the configured base, `/cv/`, and `/projects/[id]/`.
- Build-time CV rendering from `CV.tex` via the restricted TeX renderer.
- PhotoSwipe image explorer for project figures and screenshots.
- Single coherent CSS token system in `src/styles/global.css`.
- No Blender, Three.js, WebGL, 3D modeling, GLB scenes, or generated AI artwork.
- FuseScreen (CVPR 2027 submission under review) remains omitted under the publication disclosure gate.
- Validate at 375px, 768px, 1280px, and 1600px, including keyboard navigation, reduced motion, no-JS, print, and non-root base-path builds.
