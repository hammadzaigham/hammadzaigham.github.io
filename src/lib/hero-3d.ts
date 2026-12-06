/**
 * Live procedural 3D topographic sculpture for the Research Atlas hero.
 * Dynamically imported on capable desktop viewports with static SVG fallback.
 */
export async function mountHero3D(container: HTMLElement) {
  const THREE = await import('three');

  const rect = container.getBoundingClientRect();
  const width = Math.max(260, Math.round(rect.width || 420));
  const height = Math.max(200, Math.round(width * 0.56));

  let renderer: InstanceType<typeof THREE.WebGLRenderer>;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  } catch {
    return null;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.75));
  renderer.setSize(width, height);
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(34, width / height, 0.1, 40);
  camera.position.set(0, 3.35, 5.25);
  camera.lookAt(0, 0.25, 0);

  const group = new THREE.Group();
  scene.add(group);

  // Sculpted multi-peak topographic terrain representing the 3 connected pillars
  const size = 4.8;
  const segs = 56;
  const geo = new THREE.PlaneGeometry(size, size, segs, segs);
  geo.rotateX(-Math.PI / 2);

  const peaks: [number, number, number, number][] = [
    [0.0, -0.75, 1.05, 0.95],   // Embodied AI
    [-1.05, 0.72, 0.82, 0.85],  // Mobility
    [1.05, 0.72, 0.86, 0.85],   // Trusted Systems
  ];

  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    let y = 0;
    for (const [px, pz, amp, rad] of peaks) {
      const d2 = (x - px) ** 2 + (z - pz) ** 2;
      y += amp * Math.exp(-d2 / (rad * rad));
    }
    y += 0.08 * Math.sin(x * 2.4) * Math.cos(z * 2.4);
    pos.setY(i, y);
  }
  geo.computeVertexNormals();

  const surfaceMat = new THREE.MeshStandardMaterial({
    color: 0x1558a0,
    roughness: 0.52,
    metalness: 0.18,
    flatShading: false,
  });
  const terrain = new THREE.Mesh(geo, surfaceMat);
  group.add(terrain);

  const wireMat = new THREE.MeshBasicMaterial({
    color: 0x8ec0f9,
    wireframe: true,
    transparent: true,
    opacity: 0.28,
  });
  const wire = new THREE.Mesh(geo, wireMat);
  wire.position.y = 0.004;
  group.add(wire);

  // Three pillar nodes + connecting geodesic curves
  const nodeMat = new THREE.MeshStandardMaterial({ color: 0x1558a0, emissive: 0x1558a0, emissiveIntensity: 0.45 });
  const nodePositions = peaks.map(([px, pz, amp]) => new THREE.Vector3(px, amp + 0.14, pz));
  for (const np of nodePositions) {
    const dot = new THREE.Mesh(new THREE.SphereGeometry(0.065, 16, 16), nodeMat);
    dot.position.copy(np);
    group.add(dot);
  }
  const arcMat = new THREE.LineBasicMaterial({ color: 0x1558a0, transparent: true, opacity: 0.75 });
  for (let i = 0; i < nodePositions.length; i++) {
    const a = nodePositions[i];
    const b = nodePositions[(i + 1) % nodePositions.length];
    const mid = a.clone().lerp(b, 0.5).add(new THREE.Vector3(0, 0.35, 0));
    const curve = new THREE.QuadraticBezierCurve3(a, mid, b);
    const lineGeo = new THREE.BufferGeometry().setFromPoints(curve.getPoints(28));
    group.add(new THREE.Line(lineGeo, arcMat));
  }

  const key = new THREE.DirectionalLight(0xffffff, 1.8);
  key.position.set(3.5, 5.5, 4.0);
  scene.add(key);
  const rim = new THREE.DirectionalLight(0x8ec0f9, 0.9);
  rim.position.set(-4.0, 2.5, -3.5);
  scene.add(rim);
  scene.add(new THREE.HemisphereLight(0xf6f8fb, 0x243442, 0.85));

  const syncTheme = () => {
    const dark = document.documentElement.dataset.theme === 'dark';
    surfaceMat.color.setHex(dark ? 0x1f354d : 0xdce6f2);
    wireMat.color.setHex(dark ? 0xa5ccff : 0x1558a0);
    wireMat.opacity = dark ? 0.34 : 0.28;
    nodeMat.color.setHex(dark ? 0xa5ccff : 0x1558a0);
    nodeMat.emissive.setHex(dark ? 0xa5ccff : 0x1558a0);
    arcMat.color.setHex(dark ? 0xa5ccff : 0x1558a0);
  };
  syncTheme();
  const themeObserver = new MutationObserver(syncTheme);
  themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  let paused = false;
  let inView = true;
  let targetRotX = 0;
  let targetRotY = 0;
  let elapsed = 0;
  let lastTime = performance.now();
  let raf = 0;

  const onPointerMove = (e: PointerEvent) => {
    const r = container.getBoundingClientRect();
    const nx = ((e.clientX - r.left) / Math.max(1, r.width)) * 2 - 1;
    const ny = ((e.clientY - r.top) / Math.max(1, r.height)) * 2 - 1;
    targetRotY = nx * 0.22;
    targetRotX = ny * 0.12;
  };
  container.addEventListener('pointermove', onPointerMove, { passive: true });

  const renderFrame = (now: number) => {
    const dt = Math.min(0.05, (now - lastTime) / 1000);
    lastTime = now;
    if (!paused && inView && !document.hidden) {
      elapsed += dt;
      group.rotation.y += ((Math.sin(elapsed * 0.35) * 0.24 + targetRotY) - group.rotation.y) * 0.06;
      group.rotation.x += (targetRotX - group.rotation.x) * 0.06;
    }
    renderer.render(scene, camera);
    if (!paused && inView && !document.hidden) {
      raf = requestAnimationFrame(renderFrame);
    }
  };

  const kick = () => {
    cancelAnimationFrame(raf);
    lastTime = performance.now();
    if (!paused && inView && !document.hidden) {
      raf = requestAnimationFrame(renderFrame);
    } else {
      renderer.render(scene, camera);
    }
  };

  const io = new IntersectionObserver(([entry]) => {
    inView = entry.isIntersecting;
    kick();
  }, { threshold: 0.08 });
  io.observe(container);
  document.addEventListener('visibilitychange', kick);

  const onResize = () => {
    const w = Math.max(260, Math.round(container.clientWidth));
    const h = Math.max(200, Math.round(w * 0.56));
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    renderer.render(scene, camera);
  };
  window.addEventListener('resize', onResize);

  renderer.domElement.className = 'hero-3d-canvas';
  renderer.domElement.setAttribute('aria-hidden', 'true');
  container.prepend(renderer.domElement);
  kick();

  return {
    setPaused(next: boolean) {
      paused = next;
      kick();
    },
    destroy() {
      cancelAnimationFrame(raf);
      io.disconnect();
      themeObserver.disconnect();
      document.removeEventListener('visibilitychange', kick);
      container.removeEventListener('pointermove', onPointerMove);
      window.removeEventListener('resize', onResize);
      geo.dispose();
      surfaceMat.dispose();
      wireMat.dispose();
      nodeMat.dispose();
      arcMat.dispose();
      renderer.dispose();
      renderer.domElement.remove();
    },
  };
}
