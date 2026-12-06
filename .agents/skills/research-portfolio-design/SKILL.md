---
name: research-portfolio-design
description: Design, implement, and review Hammad Ahmed's research-first academic portfolio for GitHub Pages. Use when creating or changing homepage sections, research and publication listings, project case studies, page layouts, visual tokens, or responsive behavior.
---

# Research Portfolio Design

## Intent
Create an art-directed, publication-quality academic research portfolio for an early-career computer science researcher. Distinctive editorial design should support **verification of contributions**, not compete with it.

## Workflow
1. Inspect existing Astro components, `src/data/researchData.ts`, `src/data/researchEvidence.ts`, `CV.tex`, and `DESIGN_BRIEF.md`.
2. Follow the warm-paper editorial system (`#f5f3ed` paper, `#23252b` ink, `#2457e7` cobalt, `#686960` muted, `#d9d8cf` dividers, `#e9ecf5` soft blue) and matching graphite dark theme defined in `DESIGN_BRIEF.md`.
3. Implement semantic, static-first Astro/TypeScript components with editorial serif display headings, selective italic emphasis, clean sans-serif body, and monospaced uppercase metadata labels.
4. Use legitimate research figures, real application screenshots, and original 2D Canvas or inline SVG diagrams (clearly labeled when conceptual). Never use Blender, Three.js, WebGL, GLB scenes, or generated AI artwork.
5. Verify at 375px, 768px, 1280px, and 1600px via actual browser rendering. Inspect screenshots for overflow, cropping, alignment, theme contrast, and hierarchy, and perform a visual refinement pass.
6. Run `npm run check`, `npm test`, `npm run build`, `npm run test:build`, and non-root `BASE_PATH` build checks.

## Guardrails
- Keep confidential submissions (e.g., FuseScreen CVPR 2027 under review) and private client data (e.g., LegalBhai client records) outside the public repository and static output.
- No fabricated academic statuses, author order, citations, metrics, or awards.
- Distinguish protocol design/targets (e.g., DWC-FastAuth) from measured experimental results.
- Preserve credit for collaborative work and upstream projects.

## Definition of done
A PhD admissions faculty member or collaborator can understand Hammad Ahmed's research agenda, inspect published work, verify concrete contributions, and open the CV in under 60 seconds.
