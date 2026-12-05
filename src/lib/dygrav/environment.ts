export interface Room {
  id: string;
  label: string;
  x: number;
  z: number;
  width: number;
  depth: number;
}

export interface Wall {
  x1: number;
  z1: number;
  x2: number;
  z2: number;
  height: number;
}

export interface Viewpoint {
  id: string;
  label: string;
  x: number;
  z: number;
  heading: number;
  neighbors: string[];
}

export type Category = 'couch' | 'chair' | 'table' | 'window' | 'counter' | 'bowl' | 'plant' | 'rug' | 'lamp' | 'sideboard';
export interface SceneObject {
  id: string;
  label: string;
  category: Category;
  attribute?: string;
  x: number;
  y: number;
  z: number;
  width: number;
  height: number;
  depth: number;
  orientation?: number;
  style?: string;
  coarse: number;
  waypoint: string;
}

export const camera = { eyeY: 1.55, verticalFov: 55 * Math.PI / 180, aspect: 16 / 9 };
const tanHalfVertical = Math.tan(camera.verticalFov / 2);
const tanHalfHorizontal = tanHalfVertical * camera.aspect;
export const rooms: Room[] = [
  { id: 'living', label: 'Living Room', x: -2, z: 0, width: 6, depth: 5 },
  { id: 'hall', label: 'Hallway', x: -2, z: 4, width: 6, depth: 3 },
  { id: 'kitchen', label: 'Kitchen', x: -3, z: 8, width: 6, depth: 5 },
  { id: 'dining', label: 'Dining Room', x: 3, z: 8, width: 6, depth: 5 },
];
const wall = (x1: number, z1: number, x2: number, z2: number): Wall => ({ x1, z1, x2, z2, height: 2.7 });
export const walls = [
  wall(-5,-2.5,1,-2.5), wall(-5,-2.5,-5,5.5), wall(1,-2.5,1,5.5),
  wall(-5,2.5,-3.1,2.5), wall(-.65,2.5,1,2.5),
  wall(-6,5.5,-1.4,5.5), wall(.95,5.5,6,5.5),
  wall(-6,5.5,-6,10.5), wall(6,5.5,6,10.5),
  wall(-6,10.5,6,10.5), wall(0,9.2,0,10.5),
];
const view = (id: string, label: string, x: number, z: number, heading: number, neighbors: string[]): Viewpoint =>
  ({ id, label, x, z, heading, neighbors });
export const viewpoints: Record<string, Viewpoint> = {
  living: view('living', 'Living Room', -2.05, -1.6, 0, ['hall']),
  hall: view('hall', 'Hallway', -1.8, 3.45, .63, ['living','junction']),
  junction: view('junction', 'Room Junction', 0, 5.18, 0, ['hall','kitchen','dining']),
  kitchen: view('kitchen', 'Counter Approach', -1.38, 6.85, -.22, ['junction']),
  dining: view('dining', 'Dining Approach', 1.38, 6.85, .22, ['junction']),
};
const object = (
  id: string, label: string, category: Category,
  position: [number, number, number], size: [number, number, number], waypoint: string,
  coarse = 0, attribute?: string, style?: string, orientation?: number,
): SceneObject => ({
  id, label, category, x: position[0], y: position[1], z: position[2],
  width: size[0], height: size[1], depth: size[2], waypoint, coarse, attribute, style, orientation,
});
export const objects: SceneObject[] = [
  object('couch', 'Couch', 'couch', [-3.18,.47,.67], [2.1,.94,.79], 'living', 1.5, undefined, 'sage'),
  object('living-rug', 'Living Room Rug', 'rug', [-2,.02,.05], [2.65,.04,1.9], 'living', 0, undefined, 'ochre'),
  object('floor-lamp', 'Floor Lamp', 'lamp', [-4.45,.77,.95], [.37,1.54,.36], 'living'),
  object('hall-plant', 'Hall Plant', 'plant', [-.78,.53,4.72], [.44,1.06,.44], 'hall'),
  object('counter', 'Kitchen Counter', 'counter', [-1.94,.47,8.25], [1.75,.94,.72], 'kitchen'),
  object('plastic-bowl', 'Bowl on Counter', 'bowl', [-1.65,1.055,8.2], [.4,.23,.36], 'kitchen', .31, 'plastic', 'terracotta'),
  object('table', 'Dining Table', 'table', [1.85,.42,8.6], [1.65,.84,1.2], 'dining'),
  object('ceramic-bowl', 'Bowl on Table', 'bowl', [1.33,.955,8.37], [.4,.23,.36], 'dining', 0, 'ceramic', 'ivory'),
  object('counter-chair', 'Kitchen Chair', 'chair', [-.55,.46,8.5], [.54,.92,.52], 'kitchen', .36, 'wood', 'oak'),
  object('window-chair', 'Window Chair', 'chair', [2.77,.46,8.33], [.55,.92,.53], 'dining', 0, 'wood', 'oak'),
  object('window', 'Dining Window', 'window', [2.75,1.61,10.45], [1.75,1.27,.08], 'dining'),
  object('kitchen-sideboard', 'Kitchen Sideboard', 'sideboard', [-4.18,.47,9.63], [2.12,.94,.53], 'kitchen'),
  object('dining-plant', 'Dining Plant', 'plant', [4.35,.67,9.33], [.6,1.34,.55], 'dining'),
];

export type Relation = 'left_of' | 'right_of' | 'above' | 'below' | 'near' | 'next_to' | 'in';
export interface Clause {
  phrase: string;
  category: Category;
  detail?: string;
  relation?: { type: Relation; anchor: Category; via?: Category };
}

export type ScenarioId = 'clear' | 'attribute' | 'relational' | 'compound';
export interface Scenario {
  id: ScenarioId;
  title: string;
  label: string;
  instruction: string;
  start: string;
  clauses: Clause[];
  target: string;
}

export const scenarios: Record<ScenarioId, Scenario> = {
  clear: {
    id: 'clear', title: 'Clear Grounding', label: 'Distinctive Landmark',
    instruction: 'Stop by the couch in the living room.', start: 'living',
    clauses: [{ phrase: 'the couch in the living room', category: 'couch' }],
    target: 'couch',
  },
  attribute: {
    id: 'attribute', title: 'Attribute Ambiguity', label: 'Ceramic or Plastic?',
    instruction: 'Enter the open dining area and stop near the ceramic bowl.', start: 'junction',
    clauses: [{ phrase: 'the ceramic bowl', category: 'bowl', detail: 'ceramic' }],
    target: 'ceramic-bowl',
  },
  relational: {
    id: 'relational', title: 'Relational Ambiguity', label: 'Which Chair?',
    instruction: 'Stop near the chair next to the window.', start: 'junction',
    clauses: [{ phrase: 'the chair next to the window', category: 'chair', relation: { type: 'next_to', anchor: 'window' } }],
    target: 'window-chair',
  },
  compound: {
    id: 'compound', title: 'Compositional Ambiguity', label: 'A Bowl by the Window',
    instruction: 'Walk past the couch and stop near the ceramic bowl on the dining table next to the window.', start: 'living',
    clauses: [
      { phrase: 'walk past the couch', category: 'couch' },
      { phrase: 'the ceramic bowl on the dining table next to the window', category: 'bowl', detail: 'ceramic', relation: { type: 'next_to', anchor: 'window', via: 'table' } },
    ],
    target: 'ceramic-bowl',
  },
};

export interface Box {
  left: number;
  top: number;
  right: number;
  bottom: number;
}

export function project(viewpoint: Viewpoint, object: SceneObject): Box | undefined {
  const sine = Math.sin(viewpoint.heading);
  const cosine = Math.cos(viewpoint.heading);
  const dx = object.x - viewpoint.x;
  const dz = object.z - viewpoint.z;
  const depth = dx * sine + dz * cosine;
  if (depth <= .15) return;
  const nx = (dx * cosine - dz * sine) / (depth * tanHalfHorizontal);
  const ny = (camera.eyeY - object.y) / (depth * tanHalfVertical);
  const halfW = (object.width * Math.abs(cosine) + object.depth * Math.abs(sine)) / (2 * depth * tanHalfHorizontal);
  const halfH = object.height / (2 * depth * tanHalfVertical);
  return { left: (1 + nx - halfW) / 2, right: (1 + nx + halfW) / 2, top: (1 + ny - halfH) / 2, bottom: (1 + ny + halfH) / 2 };
}

function wallOccludes(viewpoint: Viewpoint, subject: SceneObject, obstacle: Wall): boolean {
  const ax = subject.x - viewpoint.x;
  const az = subject.z - viewpoint.z;
  const bx = obstacle.x2 - obstacle.x1;
  const bz = obstacle.z2 - obstacle.z1;
  const determinant = ax * bz - az * bx;
  if (Math.abs(determinant) < 1e-8) return false;
  const dx = obstacle.x1 - viewpoint.x;
  const dz = obstacle.z1 - viewpoint.z;
  const alongSight = (dx * bz - dz * bx) / determinant;
  const alongWall = (dx * az - dz * ax) / determinant;
  return alongSight > .001 && alongSight < .99 && alongWall >= 0 && alongWall <= 1 &&
    camera.eyeY + alongSight * (subject.y - camera.eyeY) <= obstacle.height;
}

function furnitureOccludes(viewpoint: Viewpoint, subject: SceneObject, obstacle: SceneObject): boolean {
  // Approximate opaque furniture with axis-aligned bounding volumes. The renderer uses its detailed meshes.
  if (subject === obstacle || !['couch', 'counter', 'sideboard'].includes(obstacle.category)) return false;
  const origin = [viewpoint.x, camera.eyeY, viewpoint.z];
  const offset = [subject.x - viewpoint.x, subject.y - camera.eyeY, subject.z - viewpoint.z];
  const center = [obstacle.x, obstacle.y, obstacle.z];
  const half = [obstacle.width / 2, obstacle.height / 2, obstacle.depth / 2];
  let enter = .01;
  let leave = .96;
  for (let axis = 0; axis < 3; axis++) {
    const min = center[axis] - half[axis];
    const max = center[axis] + half[axis];
    if (Math.abs(offset[axis]) < 1e-8) {
      if (origin[axis] < min || origin[axis] > max) return false;
    } else {
      const a = (min - origin[axis]) / offset[axis];
      const b = (max - origin[axis]) / offset[axis];
      enter = Math.max(enter, Math.min(a, b));
      leave = Math.min(leave, Math.max(a, b));
      if (enter > leave) return false;
    }
  }
  return true;
}

export function observe(viewpoint: Viewpoint): SceneObject[] {
  return objects.filter(object => {
    const box = project(viewpoint, object);
    return box && box.left < 1 && box.right > 0 && box.top < 1 && box.bottom > 0 &&
      Math.hypot(object.x - viewpoint.x, object.z - viewpoint.z) < 9 &&
      !walls.some(wall => wallOccludes(viewpoint, object, wall)) &&
      !objects.some(obstacle => furnitureOccludes(viewpoint, object, obstacle));
  });
}

export interface GraphNode {
  id: string;
  object: SceneObject;
  confidence: number;
  box: Box;
  lastSeen: number;
  age: number;
}

export interface GraphEdge {
  from: string;
  to: string;
  relation: Relation;
  confidence: number;
}

export interface GraphState {
  nodes: GraphNode[];
  edges: GraphEdge[];
  changes: { inserted: string[]; updated: string[]; evicted: string[]; pruned: string[] };
}
export const emptyGraph = (): GraphState => ({ nodes: [], edges: [], changes: { inserted: [], updated: [], evicted: [], pruned: [] } });
