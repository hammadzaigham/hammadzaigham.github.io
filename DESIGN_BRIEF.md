# Research Atlas design brief

Faculty and collaborators should see Hammad Ahmed’s affiliation, research agenda, and strongest evidence in the first minute.

## Composition

The second pass uses a research gallery. A broad portrait and a neutral introduction share the hero, followed by bibliographic entries alongside real figures. The project gallery leads with the RoadWatch dashboard and gives DyGRAV, PreySense, DWC-FastAuth, and LegalBhai dedicated reading pages. Mobile keeps portrait and identity adjacent, then stacks the explanatory text, figures, and project links. The alternative broadsheet layout retained the text-heavy hierarchy of the first pass.

The interactive branch uses a compact SVG research constellation, native section links, and a reading rail when the viewport has enough outer margin. The rail replaces homepage header section links at that breakpoint, and the thin header bar tracks scroll position. Published evidence stays primary; methodology diagrams let readers highlight system components in place alongside a concise explanation. Every stage remains readable without JavaScript. Project media stays at its original proportions, and paired RoadWatch dashboard captures follow the selected site theme. See [interaction references](INTERACTION_REFERENCES.md).

The creative branch keeps publications first and uses three original SVG scenes in the existing research-interest slot. Native radios control the scene and its related project links together. The scene preview reuses the visibility-aware timer and honors reduced motion. The separate DyGRAV Interactive Lab uses a procedural first-person environment and synthetic decision traces to explain the published inference pipeline. It is linked from the project and footer. Conceptual artwork and synthetic examples never serve as experimental evidence.

## Design system

White paper (#fff) with an off-white hero (#f8f7f4), charcoal ink (#24282b), and academic blue (#1558a0). Dark mode uses neutral backgrounds (#141414), section surfaces (#1b1b1b), raised surfaces (#242424), borders (#383838), and text (#eeeeee and #ababab). Pale blue (#a5ccff) identifies links and research accents. The tighter neutral treatment was chosen after comparing browser captures against the prior slate hero. Shared semantic tokens cover navigation, controls, figures, publications, cards, and the CV. Palatino-family display and spacious system sans use local fonts. Keep transitions short, with static equivalents for reduced motion.

## Architecture and evidence

Use static Astro pages at the configured base, /cv/, and /projects/[id]/. Render the public CV at build time with the restricted TeX renderer. Keep complete private CV files and restricted manuscript material outside the repository. Evidence must distinguish publication settings, project screenshots, and conceptual diagrams. See [research asset credits](RESEARCH_ASSETS.md) for figures, sources, and use conditions.

Native links provide image and project access. The figure explorer enhances original image links with a lazy PhotoSwipe gallery. Light mode is the default. The single sun/moon button stores an explicit visitor choice. The production build includes a base-aware sitemap, robots links, and a local share card using the existing portrait. Validate at 375, 390, 768, 1024, 1440, and 1920 px, including keyboard, reduced-motion, no-JavaScript, print, and base-path checks.

See [Astro static paths](https://docs.astro.build/en/reference/routing-reference/#getstaticpaths), [the native dialog](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/dialog), and the [Lucide license](https://lucide.dev/license).
