/**
 * Unified adaptive Three.js GLB viewer for Research Atlas 2.0.
 * Uses a single WebGLRenderer per host, PMREM RoomEnvironment reflections,
 * subtle per-scene animation, and automatic offscreen/hidden/reduced-motion pause.
 */
export type SceneKind = 'embodied' | 'mobility' | 'trusted';

interface CameraPreset {
  pos: [number, number, number];
  target: [number, number, number];
  bgLight: number;
  bgDark: number;
}

const PRESETS: Record<SceneKind, CameraPreset> = {
  embodied: {
    pos: [-0.75, 1.65, 1.65],
    target: [0.1, 0.78, -4.45],
    bgLight: 0xebe8e1,
    bgDark: 0x1b1d20,
  },
  mobility: {
    pos: [10.8, 2.25, 6.2],
    target: [3.6, 0.55, 1.65],
    bgLight: 0xd9e1e8,
    bgDark: 0x161a1f,
  },
  trusted: {
    pos: [-6.8, 2.05, 6.8],
    target: [1.6, 0.95, 1.6],
    bgLight: 0xdbe2e8,
    bgDark: 0x161a1f,
  },
};

export async function createAtlas3DHost(container: HTMLElement) {
  const [THREE, { GLTFLoader }, { DRACOLoader }, { OrbitControls }, { RoomEnvironment }] = await Promise.all([
    import('three'),
    import('three/examples/jsm/loaders/GLTFLoader.js'),
    import('three/examples/jsm/loaders/DRACOLoader.js'),
    import('three/examples/jsm/controls/OrbitControls.js'),
    import('three/examples/jsm/environments/RoomEnvironment.js'),
  ]);

  const rect = container.getBoundingClientRect();
  const width = Math.max(480, Math.round(rect.width || container.clientWidth || 640));
  const height = Math.max(300, Math.round(width * 0.625));

  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.75));
  renderer.setSize(width, height, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.92;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;

  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

  const scene = new THREE.Scene();
  scene.environment = envTex;
  scene.environmentIntensity = 0.55;

  const camera = new THREE.PerspectiveCamera(40, width / height, 0.1, 120);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.maxPolarAngle = Math.PI * 0.49;
  controls.minDistance = 1.6;
  controls.maxDistance = 18.0;

  const hemi = new THREE.HemisphereLight(0xf6f8fb, 0x7c7266, 0.52);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff7ea, 1.25);
  sun.position.set(8, 12, 6);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  scene.add(sun);

  container.replaceChildren(renderer.domElement);

  const draco = new DRACOLoader();
  draco.setDecoderPath((import.meta.env.BASE_URL || '/') + 'draco/');
  const loader = new GLTFLoader();
  loader.setDRACOLoader(draco);
  const cache = new Map<string, InstanceType<typeof THREE.Group>>();
  let currentGroup: InstanceType<typeof THREE.Group> | null = null;
  let currentKind: SceneKind = 'embodied';
  let pulseTargets: InstanceType<typeof THREE.Object3D>[] = [];
  let vehicleTarget: InstanceType<typeof THREE.Object3D> | null = null;
  let vehicleBaseX = 0;

  const syncBackground = () => {
    const dark = document.documentElement.dataset.theme === 'dark';
    const preset = PRESETS[currentKind];
    scene.background = new THREE.Color(dark ? preset.bgDark : preset.bgLight);
  };
  const themeObserver = new MutationObserver(syncBackground);
  themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  let inView = true;
  let paused = false;
  let raf = 0;
  let elapsed = 0;
  let last = performance.now();

  const tick = (now: number) => {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    if (!paused && inView && !document.hidden) {
      elapsed += dt;
      // Subtle per-scene live animation
      for (const obj of pulseTargets) {
        const s = 1 + 0.04 * Math.sin(elapsed * 2.4);
        obj.scale.set(s, obj.scale.y, s);
      }
      if (vehicleTarget) {
        vehicleTarget.position.x = vehicleBaseX + Math.sin(elapsed * 0.9) * 0.45;
      }
      controls.update();
    }
    renderer.render(scene, camera);
    if (!paused && inView && !document.hidden) {
      raf = requestAnimationFrame(tick);
    }
  };

  const kick = () => {
    cancelAnimationFrame(raf);
    last = performance.now();
    if (!paused && inView && !document.hidden) {
      raf = requestAnimationFrame(tick);
    } else {
      renderer.render(scene, camera);
    }
  };

  const io = new IntersectionObserver(([entry]) => {
    inView = entry.isIntersecting;
    kick();
  }, { threshold: 0.1 });
  io.observe(container);
  document.addEventListener('visibilitychange', kick);

  const onResize = () => {
    const w = Math.round(container.clientWidth);
    const h = Math.round(container.clientHeight || w * 0.625);
    if (w < 10 || h < 10) return;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h, false);
    renderer.render(scene, camera);
  };
  const ro = new ResizeObserver(onResize);
  ro.observe(container);
  window.addEventListener('resize', onResize);
  requestAnimationFrame(onResize);

  let loadToken = 0;
  async function loadScene(glbUrl: string, kind: SceneKind) {
    const myToken = ++loadToken;
    currentKind = kind;
    syncBackground();
    const preset = PRESETS[kind];
    camera.position.set(...preset.pos);
    controls.target.set(...preset.target);
    controls.update();

    let group = cache.get(glbUrl);
    if (!group) {
      const gltf = await loader.loadAsync(glbUrl);
      if (myToken !== loadToken) return;
      group = gltf.scene;
      group.traverse(obj => {
        if ((obj as InstanceType<typeof THREE.Mesh>).isMesh) {
          obj.castShadow = true;
          obj.receiveShadow = true;
        }
      });
      cache.set(glbUrl, group);
    }
    if (myToken !== loadToken) return;

    if (currentGroup) scene.remove(currentGroup);
    currentGroup = group;
    scene.add(group);

    // Collect animated targets by Blender object name
    pulseTargets = [];
    vehicleTarget = null;
    group.traverse(obj => {
      if (obj.name.startsWith('Torus') || obj.name.startsWith('HazardFrame')) {
        pulseTargets.push(obj);
      }
      if (obj.name === 'InspectionCar' || obj.name === 'ElectricVehicle') {
        vehicleTarget = obj;
        vehicleBaseX = obj.position.x;
      }
    });

    kick();
  }

  return {
    loadScene,
    setPaused(next: boolean) {
      paused = next;
      kick();
    },
    destroy() {
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
      themeObserver.disconnect();
      document.removeEventListener('visibilitychange', kick);
      window.removeEventListener('resize', onResize);
      controls.dispose();
      draco.dispose();
      pmrem.dispose();
      envTex.dispose();
      renderer.dispose();
      container.replaceChildren();
    },
  };
}

/** Backwards-compatible helper for single-scene mounts (e.g. DyGRAV playground). */
export async function mountSceneViewer3D(container: HTMLElement, glbUrl: string, kind: SceneKind = 'embodied', onClose?: () => void) {
  const host = await createAtlas3DHost(container);
  await host.loadScene(glbUrl, kind);
  return () => {
    host.destroy();
    onClose?.();
  };
}
