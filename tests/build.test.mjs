import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import test from 'node:test';

const root = process.env.TEST_DIST_DIR ?? fileURLToPath(new URL('../dist/', import.meta.url));
const projects = ['roadwatch', 'dygrav', 'preysense', 'dwc-fastauth', 'legalbhai'];
const pages = ['index.html', 'cv/index.html', ...projects.map(id => 'projects/' + id + '/index.html')];
const htmlByPage = new Map(pages.map(page => [page, readFileSync(path.join(root, page), 'utf8')]));
const homepage = htmlByPage.get('index.html');
const constellationSource = readFileSync(fileURLToPath(new URL('../src/components/ResearchConstellation.astro', import.meta.url)), 'utf8');
const taxonomySource = readFileSync(fileURLToPath(new URL('../src/components/AuthenticationTaxonomy.astro', import.meta.url)), 'utf8');
const canonical = new URL(homepage.match(/rel="canonical" href="([^"]+)"/)[1]);
const base = canonical.pathname;

for (const [page, html] of htmlByPage) {
  test(page + ': one main heading, unique IDs, and no source-download links', () => {
    assert.equal((html.match(/<h1\b/g) ?? []).length, 1);
    const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(match => match[1]);
    assert.equal(new Set(ids).size, ids.length);
    assert.match(html, /id="main-content"/);
    assert.doesNotMatch(html, /href="[^"]*\.tex(?:"|\?)/);
    assert.doesNotMatch(html, /Verified Architecture|Peer-Reviewed Journal/);
  });
  test(page + ': internal links, anchors, scripts, and styles resolve at the configured base', () => {
    const url = new URL(page === 'index.html' ? base : base + page.replace(/index\.html$/, ''), canonical.origin);
    for (const match of html.matchAll(/\b(?:href|src)="([^"]+)"/g)) {
      const href = match[1];
      assert.notEqual(href, '#', 'Empty anchor');
      const target = new URL(href.replaceAll('&amp;', '&'), url);
      if (target.origin !== canonical.origin || !['http:', 'https:'].includes(target.protocol)) continue;
      assert.ok(target.pathname.startsWith(base), href + ' leaves base ' + base);
      const relative = decodeURIComponent(target.pathname.slice(base.length));
      const file = relative.endsWith('/') || !relative ? relative + 'index.html' : relative;
      assert.ok(existsSync(path.join(root, file)), page + ': missing ' + href);
      if (target.hash && file.endsWith('.html')) {
        const targetHTML = readFileSync(path.join(root, file), 'utf8');
        assert.ok(targetHTML.includes('id="' + decodeURIComponent(target.hash.slice(1)) + '"'), 'Missing anchor ' + href);
      }
    }
  });
}
test('the rendered CV includes content and no publicly served TeX copy', () => {
  assert.match(htmlByPage.get('cv/index.html'), /proceedings forthcoming/);
  assert.doesNotMatch(htmlByPage.get('cv/index.html'), /Print \/ Save PDF|window\.print/);
  assert.equal(existsSync(path.join(root, 'cv.tex')), false);
});

test('the static output excludes review-only manuscripts and private CV artifacts', () => {
  const files = readdirSync(root, { recursive: true });
  for (const file of files) {
    if (file === 'hammad-ahmed-cv.pdf') {
      assert.equal(readFileSync(path.join(root, file)).subarray(0, 5).toString(), '%PDF-');
      continue;
    }
    assert.doesNotMatch(file, /\.(?:tex|pdf|zip|map)$/i);
    if (!/\.(?:html|js|json|svg)$/i.test(file)) continue;
    const content = readFileSync(path.join(root, file), 'utf8');
    assert.doesNotMatch(content, /CVPR\s*2027|pre-fusion screening|malicious collaborators|80\+ experiments/i, file);
  }
  assert.equal((homepage.match(/class="pub-item-card"/g) ?? []).length, 2);
  for (const value of ['80.28%', '76.41%', '97.33%', '19,784', '162', '18', 'LegalBhai']) {
    assert.ok(homepage.includes(value), value);
    assert.ok(htmlByPage.get('cv/index.html').includes(value), value);
  }
});

test('project pages retain evidence, attribution, and static fallbacks', () => {
  const dygrav = htmlByPage.get('projects/dygrav/index.html');
  assert.match(dygrav, /dygrav-architecture\.webp/);
  assert.match(dygrav, /dygrav-case\.webp/);
  assert.match(dygrav, /CC BY 4\.0/);
  assert.match(dygrav, /R2R → RxR Validation Unseen · Zero-Shot/);
  for (const score of ['77.82%', '80.28%', '97.33%', '67.24%', '61.38%', '97.05%']) assert.ok(dygrav.includes(score));
  const ev = htmlByPage.get('projects/dwc-fastauth/index.html');
  assert.equal((ev.match(/<td>/g) ?? []).length, 16);
  assert.match(ev, /53 studies/);
  const roadwatch = htmlByPage.get('projects/roadwatch/index.html');
  assert.equal((roadwatch.match(/class="figure-link" href="[^"]*roadwatch-/g) ?? []).length, 4);
  assert.match(roadwatch, /data-dark-src="[^"]*roadwatch-dashboard-dark\.webp"/);
  assert.match(roadwatch, /class="system-evidence"[^>]*><img src="[^"]*thumbs\/roadwatch-review/);
  const preysense = htmlByPage.get('projects/preysense/index.html');
  assert.equal((preysense.match(/<img src="[^"]*preysense-/g) ?? []).length, 6);
  assert.match(preysense, /<h1><a class="publication-title-link" href="https:\/\/github\.com\/hammadzaigham\/PreySense">PreySense: Acer Hardware Controls<\/a><\/h1>/);
  assert.doesNotMatch(preysense, /Source on GitHub|PreySense contributors · MIT/);
  // Astro serializes empty attributes as bare attributes; both forms yield an empty dataset value.
  assert.equal((preysense.match(/\bdata-credit(?:="")?(?=\s|>)/g) ?? []).length, 6);
  assert.match(preysense, /PreySense MIT license/);
  const expectedScreenshots = [{"name":"dashboard","w":500,"h":602,"src":"pics/v3.3.4/Dashboard-Graphite.png"},{"name":"fans","w":560,"h":762,"src":"pics/v3.3.4.3/Fans-Software-Custom.png"},{"name":"games","w":920,"h":932,"src":"pics/v3.3.5.1/Games.png"},{"name":"launcher","w":576,"h":622,"src":"pics/v3.3.5.1/Game-Launcher.png"},{"name":"tuning","w":440,"h":787,"src":"pics/v3.3.5.1/Game-Tuning.png"},{"name":"overlay","w":520,"h":492,"src":"pics/Overlay.png"}];
  for (const { name, w, h, src } of expectedScreenshots) {
    const file = 'preysense-' + name + '.png';
    const bytes = readFileSync(path.join(root, 'research', file));
    assert.equal(bytes.subarray(0, 8).toString('hex'), '89504e470d0a1a0a');
    assert.equal(bytes.readUInt32BE(16), w);
    assert.equal(bytes.readUInt32BE(20), h);
    assert.ok(preysense.includes('/research/' + file));
    assert.ok(preysense.includes('/b8b8e6e3cfb202e544d727c5806b622595abc272/' + src));
    assert.ok(preysense.includes('data-thumb="' + base + 'research/' + file + '"'));
  }
});

test('discovery documents and social metadata describe the same public routes', () => {
  const sitemap = readFileSync(path.join(root, 'sitemap.xml'), 'utf8');
  const indexed = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(match => match[1]);
  assert.deepEqual(new Set(indexed), new Set(pages.map(page => new URL(base + page.replace(/index\.html$/, ''), canonical).href)));
  const robots = readFileSync(path.join(root, 'robots.txt'), 'utf8');
  assert.ok(robots.includes('Sitemap: ' + new URL('sitemap.xml', canonical).href));
  assert.ok(existsSync(path.join(root, 'social-preview-capsule-v2.jpg')));
  for (const [page, html] of htmlByPage) {
    assert.ok(html.includes('content="' + new URL('social-preview-capsule-v2.jpg', canonical).href + '"'), page);
    assert.match(html, /name="twitter:card" content="summary_large_image"/);
  }
  assert.match(homepage, /"@type":"ProfilePage"/);
});

test('interactive routes preserve native controls and correct figure targets', () => {
  assert.match(homepage, /aria-label="On This Page"/);
  assert.match(homepage, /class="reading-meter"/);
  assert.doesNotMatch(homepage, /reading-percent|data-reading-percent/);
  assert.match(homepage, /Research &amp; Engineering/);
  for (const image of ['preysense-dashboard.png', 'preysense-games.png', 'dygrav-architecture.webp', 'roadwatch-dashboard-light.webp']) {
    assert.ok(homepage.includes('/research/' + image));
  }
  assert.match(homepage, /data-dark-src="[^"]*roadwatch-dashboard-dark\.webp"/);
  assert.equal((homepage.match(/<input[^>]*name="research-pillar"/g) ?? []).length, 3);
  for (const [project, count] of Object.entries({ roadwatch: 5, dygrav: 4, preysense: 3, 'dwc-fastauth': 3 })) {
    const html = htmlByPage.get('projects/' + project + '/index.html');
    assert.match(html, /id="walkthrough"/);
    assert.match(html, /class="system-diagram"/);
    assert.equal((html.match(/aria-controls="system-explanation"/g) ?? []).length, count);
    const fallback = html.match(/<ol class="system-explanations"[^>]*>(.*?)<\/ol>/s);
    assert.ok(fallback);
    assert.equal((fallback[1].match(/<li\b[^>]*>\s*<h3\b[^>]*>/g) ?? []).length, count);
    assert.doesNotMatch(html, /href="#stage-/);
  }
  const dygrav = htmlByPage.get('projects/dygrav/index.html');
  assert.match(dygrav, /name="benchmark" value="trained"/);
  assert.match(dygrav, /name="benchmark" value="transfer"/);
  assert.match(dygrav, /Gain /);
  assert.match(dygrav, /data-thumb="[^"]*\/research\/thumbs\/dygrav-architecture\.webp"/);
  assert.ok(existsSync(path.join(root, 'research/thumbs/dygrav-architecture.webp')));
});

test('all routes provide the same primary navigation and the homepage has the intended portrait-led hero', () => {
  for (const [page, html] of htmlByPage) {
    const navigation = html.match(/<nav aria-label="Main Navigation">([\s\S]*?)<\/nav>/);
    assert.ok(navigation, page);
    for (const id of ['identity', 'publications', 'case-studies', 'experience', 'honors']) {
      assert.ok(navigation[1].includes('#' + id + '"'), page + ': missing navigation to ' + id);
    }
  }
  assert.match(homepage, /class="portrait-block"/);
  assert.doesNotMatch(homepage, /contour-canvas|class="hero-bottom"/);
  for (const page of ['index.html', ...projects.map(id => 'projects/' + id + '/index.html')]) {
    const footerHTML = htmlByPage.get(page);
    assert.match(footerHTML, /class="footer-contact-panel"[\s\S]*?class="footer-bottom atlas-container"[\s\S]*?class="footer-copyright"[\s\S]*?class="footer-links"/);
    const footer = footerHTML.match(/<div class="footer-links">([\s\S]*?)<\/div>/);
    assert.ok(footer, page);
    assert.match(footer[1], /href="mailto:[^"]+"/);
    assert.ok(!footer[1].includes('href="' + base + 'cv/"'));
  }
});

const layoutSource = readFileSync(new URL('../src/layouts/Layout.astro', import.meta.url), 'utf8');
const globalStyles = readFileSync(new URL('../src/styles/global.css', import.meta.url), 'utf8');
const benchmarkSource = readFileSync(new URL('../src/components/Benchmarks.astro', import.meta.url), 'utf8');
const publicationSource = readFileSync(new URL('../src/components/PublicationsList.astro', import.meta.url), 'utf8');


test('every route reveals navigation, content, and footer elements as they enter the viewport', () => {
  assert.ok(layoutSource.includes('header.site-nav .nav-brand'));
  assert.ok(layoutSource.includes('main :is('));
  assert.ok(layoutSource.includes("'.constellation'"));
  assert.ok(layoutSource.includes("element.closest('.constellation')"));
  assert.match(homepage, /class="constellation"/);
  assert.ok(layoutSource.includes('footer :is('));
  assert.ok(layoutSource.includes('element.animate(frames'));
  assert.ok(layoutSource.includes('new IntersectionObserver'));
  assert.ok(layoutSource.includes('entry.intersectionRatio >= threshold'));
  assert.ok(layoutSource.includes('observer?.observe(element)'));
  assert.ok(layoutSource.includes('observer?.unobserve(element)'));
  assert.ok(layoutSource.includes('delay: Math.min(index * 14, 240)'));
  assert.ok(layoutSource.includes("fill: 'backwards'"));
  assert.ok(layoutSource.includes("prefers-reduced-motion: reduce"));
  assert.ok(layoutSource.includes('cancelRelated'));
  assert.ok(layoutSource.includes('label, legend'));
  assert.ok(layoutSource.includes("if (element.matches('span')) return element.childElementCount === 0"));
  assert.ok(layoutSource.includes("!element.parentElement?.closest(mobileBlocks + ', a, button, span')"));
  assert.match(homepage, /<span class="project-period">Aug 2025 – Present<\/span>/);
  assert.ok(layoutSource.includes('isInViewport'));
  assert.ok(!layoutSource.includes('let started = false'));
  assert.ok(!layoutSource.includes('const animatePage ='));
  assert.ok(!layoutSource.includes('delay: Math.min(index * 12, 900)'));
  assert.doesNotMatch(globalStyles, /pageEnter|has-reveal/);
  for (const [page, html] of htmlByPage) {
    assert.match(html, /<body>/, page);
    assert.match(html, /type="module"/, page);
  }
});

test('benchmark bars animate when results enter the viewport and when the visible evaluation changes', () => {
  assert.ok(benchmarkSource.includes('--bar-delay'));
  assert.ok(benchmarkSource.includes('rowIndex * 120'));
  assert.ok(benchmarkSource.includes('benchmark-animate'));
  assert.ok(benchmarkSource.includes('new IntersectionObserver'));
  assert.ok(benchmarkSource.includes('observer.observe(benchmarkGrid)'));
  assert.ok(benchmarkSource.includes('entry.intersectionRatio >= 0.2'));
  assert.ok(benchmarkSource.includes('if (isVisible && needsEntrance) animateSelected()'));
  assert.ok(benchmarkSource.includes('needsEntrance = true'));
  assert.ok(benchmarkSource.includes("prefers-reduced-motion: reduce"));
  assert.ok(!benchmarkSource.includes('requestAnimationFrame(animateSelected)'));
  assert.ok(globalStyles.includes('@keyframes benchmark-fill'));
  assert.ok(globalStyles.includes('transform: scaleX(0)'));
  assert.ok(globalStyles.includes('transform: scaleX(1)'));
  assert.ok(globalStyles.includes('@media (prefers-reduced-motion: no-preference)'));
  assert.ok(layoutSource.includes("element.closest('.benchmark')"));
});

test('EV taxonomy preview highlights random individual points continuously', () => {
  assert.ok(taxonomySource.includes('Math.floor(Math.random() * buttons.length)'));
  assert.ok(taxonomySource.includes('select(buttons[index], false, false)'));
  assert.ok(!taxonomySource.includes('const next = buttons[++index]'));
  assert.ok(taxonomySource.includes('if (preference.matches || !visible || document.hidden || timer !== undefined) return;'));
});

test('research constellation loops continuously and pauses only when not visible', () => {
  assert.ok(constellationSource.includes('stage = (stage + 1) % radios.length'));
  assert.ok(constellationSource.includes('if (preference.matches || !visible || document.hidden || timer !== undefined) return;'));
  assert.ok(!constellationSource.includes('if (stage === radios.length)'));
});

test('SPEN Lab affiliation links to the official lab website', () => {
  assert.match(homepage, /<a\b(?=[^>]*href="https:\/\/spenlab\.com\/")(?=[^>]*rel="noopener noreferrer")[^>]*>SPEN Lab<\/a>/);
});

test('publication titles link directly to the paper and avoid a redundant View Paper action', () => {
  assert.ok(publicationSource.includes('class="publication-title-link"'));
  assert.ok(publicationSource.includes('href={pub.doiUrl ?? base + \'projects/\' + pub.relatedCase!.id + \'/\'}'));
  assert.ok(publicationSource.includes('pub.doiUrl ? \'_blank\' : undefined'));
  assert.ok(!publicationSource.includes('View Paper'));
  assert.ok(publicationSource.includes('Explore Research'));
});

test('research-interest content transitions when a different interest is selected', () => {
  assert.ok(globalStyles.includes('transform: translateY(8px)'));
  assert.ok(globalStyles.includes('transition: opacity 260ms var(--ease), transform 260ms var(--ease)'));
  assert.ok(globalStyles.includes('transition-delay: 0s'));
  assert.ok(globalStyles.includes('.constellation:has(.node-1 :checked) .note-1'));
  assert.ok(globalStyles.includes('.constellation:has(.node-2 :checked) .note-2'));
  assert.ok(globalStyles.includes('.constellation-note { transition: none; transform: none; }'));
  assert.ok(constellationSource.includes('radio.addEventListener(\'change\''));
  assert.ok(constellationSource.includes('updateNotes();'));
});

test('publication backgrounds and dark-theme accents use a restrained neutral palette', () => {
  assert.ok(globalStyles.includes('--wash: #eeece7;'));
  assert.ok(globalStyles.includes('--blue: #315b9b;'));
  assert.ok(globalStyles.includes('--wash: #222429;'));
  assert.ok(globalStyles.includes('--blue: #91a6ce;'));
  for (const oldColor of ['#5b84f5', '#82a3ff', '#1c2233', '#7da0ff', '#a5ccff', '#93b4ff']) {
    assert.ok(!globalStyles.toLowerCase().includes(oldColor), 'Outdated saturated theme color: ' + oldColor);
  }
});

test('interactive previews resume after ten seconds without playback buttons', () => {
  for (const source of [constellationSource, taxonomySource]) {
    assert.ok(source.includes('remaining = 10000'));
    assert.doesNotMatch(source, /Replay Preview|Stop Preview/);
  }
});
