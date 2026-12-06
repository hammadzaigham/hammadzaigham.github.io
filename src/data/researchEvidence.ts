export interface ResearchImage {
  dark?: Omit<ResearchImage, 'dark'>;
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
export const appImages: ResearchImage[] = [
  ['dashboard', 500, 602, 'Dashboard', 'PreySense Graphite dashboard showing system telemetry and power profiles.'],
  ['fans', 560, 880, 'Software Fan Curves', 'PreySense fan interface showing a configurable software fan curve.'],
  ['games', 920, 932, 'Game Launcher', 'PreySense game library showing a grid of cover art, search, sorting, and import controls.'],
  ['overlay', 520, 492, 'Performance Overlay', 'PreySense overlay showing performance and hardware telemetry.'],
  ['tuning', 500, 594, 'Game Tuning', 'PreySense game tuning controls for application-specific power and performance settings.'],
].map(([file, width, height, title, alt]) => ({
  file: 'preysense-' + file + '.webp', width: Number(width), height: Number(height),
  title: String(title), alt: String(alt), source: prey, credit: 'PreySense contributors · MIT',
}));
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

export const blenderScenes: Record<'embodied' | 'mobility' | 'trusted', ResearchImage> = {
  embodied: {
    file: 'scene-embodied-ai.webp', width: 1280, height: 800,
    title: 'Embodied AI · Compositional Navigation Environment',
    alt: '3D indoor living and dining room with a sage couch, navigation path curving toward an oak dining table with a ceramic bowl next to a sunlit window, and a second bowl on the counter.',
    source: dygrav, credit: 'Original 3D scene · Blender 5.3 Cycles',
  },
  mobility: {
    file: 'scene-intelligent-mobility.webp', width: 1280, height: 800,
    title: 'Intelligent Mobility · Roadway Hazard Localization',
    alt: '3D roadway environment showing an approaching inspection vehicle, a localized pothole defect in the lane, lane markings, and a roadside camera mast.',
    source: roadwatchDemo, credit: 'Original 3D scene · Blender 5.3 Cycles',
  },
  trusted: {
    file: 'scene-trusted-systems.webp', width: 1280, height: 800,
    title: 'Trusted Systems · Dynamic Wireless EV Charging',
    alt: '3D EV charging lane with an electric vehicle approaching an embedded wireless charging pad, a roadside unit mast, backend cabinet, and pre-authorization signal arcs.',
    source: 'https://hammadzaigham.github.io/research/#pub-ev-auth-2026', credit: 'Original 3D scene · Blender 5.3 Cycles',
  },
};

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
  legalbhai: {
    title: 'Full-Stack Case Workflow',
    caption: 'Verified software engineering scope for the LegalBhai client platform.',
    stages: [
      { name: 'Authentication & Roles', description: 'Session and role-based access control separating client and practitioner workflows.' },
      { name: 'Case & Document API', description: 'Relational database schemas, migrations, backend REST endpoints, and structured document uploads.' },
      { name: 'Notifications & Integrations', description: 'Third-party service integrations paired with automated SMS and email status notifications.' },
      { name: 'Testing & Deployment', description: 'Automated test coverage and production HTTPS deployment.' },
    ],
  },
};
