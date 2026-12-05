/**
 * Lazy-loaded Three.js GLB viewer for the Blender Embodied AI environment.
 * Imported dynamically only when a visitor requests interactive 3D inspection.
 */
export async function mountSceneViewer3D(container: HTMLElement, glbUrl: string, onClose?: () => void) {
  const [THREE, { GLTFLoader }, { OrbitControls }] = await Promise.all([
    import('three'),
    import('three/examples/jsm/loaders/GLTFLoader.js'),
    import('three/examples/jsm/controls/OrbitControls.js'),
  ]);

  const width = Math.max(300, container.clientWidth);
  const height = Math.max(220, Math.round(width * 0.625));

  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(width, height);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xedf0f2);

  const camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 60);
  camera.position.set(-0.85, 1.85, 2.2);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.target.set(0.1, 0.85, -4.2);
  controls.maxPolarAngle = Math.PI * 0.49;
  controls.minDistance = 1.5;
  controls.maxDistance = 11.0;

  const hemi = new THREE.HemisphereLight(0xf6f8fb, 0x9b8e7e, 1.35);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xfff8ed, 1.8);
  sun.position.set(4.5, 5.0, -7.5);
  scene.add(sun);

  const fill = new THREE.DirectionalLight(0xdce8f7, 0.7);
  fill.position.set(-3.5, 3.0, 2.5);
  scene.add(fill);

  container.replaceChildren(renderer.domElement);

  const loader = new GLTFLoader();
  try {
    const gltf = await loader.loadAsync(glbUrl);
    scene.add(gltf.scene);
    // Align camera to Blender exported camera if present, or use comfortable room overview
    if (gltf.cameras.length > 0) {
      const cam = gltf.cameras[0];
      camera.position.copy(cam.position);
      controls.target.set(0.1, 0.75, -4.2);
      controls.update();
    }
  } catch {
    container.textContent = 'Interactive 3D scene could not be loaded.';
    renderer.dispose();
    return () => {};
  }

  let raf = 0;
  let active = true;
  const render = () => {
    if (!active) return;
    controls.update();
    renderer.render(scene, camera);
    raf = requestAnimationFrame(render);
  };
  render();

  const onResize = () => {
    if (!active) return;
    const w = Math.max(300, container.clientWidth);
    const h = Math.max(220, Math.round(w * 0.625));
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  };
  window.addEventListener('resize', onResize);

  return () => {
    active = false;
    cancelAnimationFrame(raf);
    window.removeEventListener('resize', onResize);
    controls.dispose();
    renderer.dispose();
    onClose?.();
  };
}
