export interface ResearchImage {
  dark?: Omit<ResearchImage, 'dark'>;
  thumbnail?: string;
  file: string;
  width: number;
  height: number;
  alt: string;
  title: string;
  source: string;
  credit: string;
}

const dygrav = 'https://www.mdpi.com/2078-2489/17/10/1030';
const prey = 'https://github.com/hammadzaigham/PreySense';
export const architecture: ResearchImage = {
  file: 'dygrav-architecture.webp', width: 1536, height: 1024,
  title: 'DyGRAV Architecture · Figure 1',
  alt: 'The navigation backbone supplies context to a budget-aware gate that can invoke visual querying and relational scene memory before action selection.',
  source: dygrav, credit: 'Chaudhary et al. · CC BY 4.0',
};
export const qualitative: ResearchImage = {
  file: 'dygrav-case.webp', width: 1774, height: 781,
  title: 'Resolving a Visual Ambiguity on RxR · Figure 4',
  alt: 'The qualitative example compares attention before and after contextual querying and shows how scene relations support selection of the ceramic bowl.',
  source: dygrav, credit: 'Chaudhary et al. · CC BY 4.0',
};
// Original public screenshots pinned to the source repository revision.
const preyScreenshotRef = 'b8b8e6e3cfb202e544d727c5806b622595abc272';
export const appImages: ResearchImage[] = [
  { file: 'preysense-dashboard.png', thumbnail: 'preysense-dashboard.png', width: 500, height: 602,
    title: "Dashboard", alt: "PreySense Graphite dashboard showing hardware telemetry and power profiles.",
    source: prey + '/blob/' + preyScreenshotRef + '/pics/v3.3.4/Dashboard-Graphite.png', credit: 'PreySense contributors · MIT' },
  { file: 'preysense-fans.png', thumbnail: 'preysense-fans.png', width: 560, height: 762,
    title: "Custom Software Fan Curves", alt: "PreySense custom software fan curve editor.",
    source: prey + '/blob/' + preyScreenshotRef + '/pics/v3.3.4.3/Fans-Software-Custom.png', credit: 'PreySense contributors · MIT' },
  { file: 'preysense-games.png', thumbnail: 'preysense-games.png', width: 920, height: 932,
    title: "Game Library", alt: "PreySense game library showing three rows of game cover art.",
    source: prey + '/blob/' + preyScreenshotRef + '/pics/v3.3.5.1/Games.png', credit: 'PreySense contributors · MIT' },
  { file: 'preysense-launcher.png', thumbnail: 'preysense-launcher.png', width: 576, height: 622,
    title: "Game Launcher", alt: "Compact PreySense game launcher.",
    source: prey + '/blob/' + preyScreenshotRef + '/pics/v3.3.5.1/Game-Launcher.png', credit: 'PreySense contributors · MIT' },
  { file: 'preysense-tuning.png', thumbnail: 'preysense-tuning.png', width: 440, height: 787,
    title: "Game Tuning", alt: "PreySense application-specific game tuning controls.",
    source: prey + '/blob/' + preyScreenshotRef + '/pics/v3.3.5.1/Game-Tuning.png', credit: 'PreySense contributors · MIT' },
  { file: 'preysense-overlay.png', thumbnail: 'preysense-overlay.png', width: 520, height: 492,
    title: "Performance Overlay", alt: "PreySense performance and hardware telemetry overlay.",
    source: prey + '/blob/' + preyScreenshotRef + '/pics/Overlay.png', credit: 'PreySense contributors · MIT' },
];
export const taxonomy = {
  studyCount: 53,
  shortInterfaces: ['EV ↔ Station', 'EV ↔ Backend', 'Station ↔ Backend', 'Roaming'],
  shortFamilies: ['Cert. / Hardware', 'Tokens / Keys', 'Signature', 'Anon. Creds.'],
  interfaces: ['EV ↔ Charging Station', 'EV ↔ Backend', 'Charging Station ↔ Backend', 'Roaming'],
  families: ['Certificate & Hardware Trust', 'Token & Symmetric Key', 'Digital Signatures', 'Anonymous Credentials'],
  notes: [
    'Credentials are anchored in certificates or trusted hardware.',
    'Protocols rely on a token or a shared secret.',
    'A signature establishes possession of a signing key.',
    'A party proves a credential without revealing its full identity.',
  ],
};
export const benchmarks = [
  { title: 'R2R Validation Unseen · Trained', reference: 'Table 2', rows: [
    { metric: 'Success Rate', baseline: 77.82, result: 80.28 },
    { metric: 'SPL', baseline: 68.13, result: 76.41 },
    { metric: 'Episodes within Budget', baseline: 89.24, result: 97.33 },
  ] },
  { title: 'R2R → RxR Validation Unseen · Zero-Shot', reference: 'Table 3', rows: [
    { metric: 'Success Rate', baseline: 57.57, result: 67.24 },
    { metric: 'SPL', baseline: 50.50, result: 61.38 },
    { metric: 'Episodes within Budget', baseline: 92.37, result: 97.05 },
  ] },
];

const roadwatchDemo = 'https://3-141-198-95.sslip.io/';
const roadwatchCaptures: ResearchImage[] = [
  { file: 'roadwatch-dashboard-dark.webp', width: 1280, height: 1100, title: 'Hazard Triage Dashboard',
    alt: 'Dark RoadWatch dashboard with filters, detection confidence, severity, and a grid of rejected, verified, and pending items.' },
  { file: 'roadwatch-review.webp', width: 1280, height: 1049, title: 'Inspector Review Workspace',
    alt: 'Hazard review dialog combining a pothole overlay with confidence, repair decisions, notes and location.' },
  { file: 'roadwatch-map-dark.webp', width: 1280, height: 967, title: 'Road Hazard Map',
    alt: 'Dark map showing pending and verified hazards across Mississippi.' },
  { file: 'roadwatch-dashboard-light.webp', width: 1280, height: 1063, title: 'Dashboard in Light Mode',
    alt: 'Light RoadWatch dashboard with road hazard cards and status filtering controls.' },
  { file: 'roadwatch-map-satellite.webp', width: 1280, height: 1000, title: 'Satellite Map',
    alt: 'Satellite view of Mississippi with markers for verified and pending hazards.' },
].map(image => ({ ...image, source: roadwatchDemo, credit: 'RoadWatch · interface capture' }));

export const roadwatchImages: ResearchImage[] = [
  { ...roadwatchCaptures[3], dark: roadwatchCaptures[0] },
  roadwatchCaptures[1],
  roadwatchCaptures[2],
  roadwatchCaptures[4],
];

export const projectSystems = {
  dygrav: {
    title: 'Inside the Architecture',
    caption: 'Conceptual reading guide to the published architecture. The budget-aware gate can bypass the specialist modules.',
    stages: [
      { name: 'Navigation Backbone', description: 'The backbone combines the current view, instruction, and pose to propose the next action.' },
      { name: 'Budget-Aware Gate', description: 'The gate weighs grounding uncertainty and the remaining budget to decide whether to invoke an expert.' },
      { name: 'Expert Modules', description: 'When invoked, contextual querying scores candidate regions and a scene graph tracks instruction-relevant objects and relations.' },
      { name: 'Action Selection', description: 'The policy chooses the next navigation action using the available grounding and relational context.' },
    ],
  },
  roadwatch: {
    title: 'From Detection to Reporting',
    caption: 'Workflow of the roadway inspection prototype.',
    stages: [
      { name: 'Detect Defects', description: 'YOLOv8s proposes pothole and crack detections in dashcam frames.' },
      { name: 'Segment the Roadway', description: 'The quantized SegFormer-B0 model provides the road mask against which detections are assessed.' },
      { name: 'Filter Candidates', description: 'Spatial gating and temporal deduplication suppress off-road detections and repeat reports. The filter can pass a candidate, send it for review, or discard it.' },
      { name: 'Review Uncertain Cases', description: 'The inspector reviews candidate evidence and assigns a decision and severity in the dashboard.' },
      { name: 'Map Reports', description: 'The prototype surfaces GPS-linked hazard records on its map.' },
    ],
  },
  preysense: {
    title: 'From Firmware to Controls',
    caption: 'Architecture overview of the public PreySense application.',
    stages: [
      { name: 'Hardware Interfaces', description: 'ACPI tables expose firmware structures. WMI, embedded-controller and HID interfaces provide platform controls.' },
      { name: 'Control and Telemetry', description: 'C# services apply hardware settings and collect readings through NVAPI and NVML.' },
      { name: 'Application and Profiles', description: 'WPF surfaces cooling, tuning, lighting and per-game settings. The overlay displays telemetry during use.' },
    ],
  },
  'dwc-fastauth': {
    title: 'Roadside-Assisted Charging',
    caption: 'Conceptual design for ongoing research. These stages describe intended behavior.',
    stages: [
      { name: 'Vehicle Approaches', description: 'The roadside unit supports authentication before the vehicle reaches the charging pad.' },
      { name: 'Pre-Authorization', description: 'The proposed design moves authentication ahead of contact to reduce work during the charging window.' },
      { name: 'Charging Pad Session', description: 'A short-lived pad key limits the scope of authorization. The design is being studied for latency and compromised-pad threats.' },
    ],
  },
};
