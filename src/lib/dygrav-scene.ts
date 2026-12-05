import { camera as lens, objects, rooms, viewpoints, walls } from './dygrav/environment.ts';

type Point = { x: number; y: number; z: number };
type Camera = Pick<(typeof viewpoints)[keyof typeof viewpoints], 'x' | 'z' | 'heading'>;
type Object3D = (typeof objects)[number];
type Face = { vertices: Point[]; fill: string; stroke?: string; opacity?: number; frontOnly?: boolean };
type ScreenPoint = { x: number; y: number; depth: number };
type Box = { left: number; top: number; right: number; bottom: number };

const height = 540;
const width = height * lens.aspect;
const near = .08;
const focal = height / (2 * Math.tan(lens.verticalFov / 2));
const ink = '#162b36';
const accent = '#2679af';
const axes = ['#b85732', '#136f61', '#4c6599', '#7c534f'];
const svgText = (text: string) => String(text).replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[ch]!);
const coordinate = (value: number) => value.toFixed(1);
const point = (x: number, y: number, z: number): Point => ({ x, y, z });
const screenString = ({ x, y }: { x: number; y: number }) => coordinate(x) + ',' + coordinate(y);

function cameraSpace(camera: Camera, world: Point): Point {
  const dx = world.x - camera.x;
  const dz = world.z - camera.z;
  const cosine = Math.cos(camera.heading);
  const sine = Math.sin(camera.heading);
  return point(cosine * dx - sine * dz, world.y - lens.eyeY, sine * dx + cosine * dz);
}

function project({ x, y, z }: Point): ScreenPoint {
  return { x: width / 2 + focal * x / z, y: height / 2 - focal * y / z, depth: z };
}

function clipNear(polygon: Point[]): Point[] {
  const output: Point[] = [];
  let previous = polygon[polygon.length - 1];
  for (const current of polygon) {
    if ((current.z >= near) !== (previous.z >= near)) {
      const t = (near - previous.z) / (current.z - previous.z);
      output.push(point(previous.x + t * (current.x - previous.x), previous.y + t * (current.y - previous.y), near));
    }
    if (current.z >= near) output.push(current);
    previous = current;
  }
  return output;
}

function tone(hex: string, scale: number) {
  return '#' + [1, 3, 5].map((n) => Math.min(255, Math.round(parseInt(hex.slice(n, n + 2), 16) * scale)).toString(16).padStart(2, '0')).join('');
}

function geometry(object: Object3D): Face[] {
  const result: Face[] = [];
  const angle = object.orientation ?? 0;
  const cos = Math.cos(angle);
  const sin = Math.sin(angle);
  const toWorld = (x: number, y: number, z: number): Point => point(
    object.x + x * object.width * cos + z * object.depth * sin,
    object.y + y * object.height,
    object.z - x * object.width * sin + z * object.depth * cos,
  );
  const face = (vertices: [number, number, number][], fill: string, edged = true) => {
    result.push({ vertices: vertices.map(([x, y, z]) => toWorld(x, y, z)), fill,
      stroke: edged ? tone(fill, .86) : undefined, frontOnly: true });
  };
  const block = (x: number, y: number, z: number, w: number, h: number, d: number, fill: string) => {
    const l = x - w / 2, r = x + w / 2, b = y - h / 2, t = y + h / 2, n = z - d / 2, f = z + d / 2;
    face([[l,t,n],[r,t,n],[r,b,n],[l,b,n]], tone(fill,.88));
    face([[l,b,f],[r,b,f],[r,t,f],[l,t,f]], fill);
    face([[l,b,n],[l,b,f],[l,t,f],[l,t,n]], tone(fill,.84));
    face([[r,t,n],[r,t,f],[r,b,f],[r,b,n]], tone(fill,.92));
    face([[l,t,f],[r,t,f],[r,t,n],[l,t,n]], tone(fill,1.12));
  };
  const rim = (radiusX: number, level: number, radiusZ: number): [number, number, number][] => Array.from({ length: 16 }, (_, i) => {
    const a = i * Math.PI / 8;
    return [radiusX * Math.cos(a), level, radiusZ * Math.sin(a)];
  });
  const ring = (lower: ReturnType<typeof rim>, upper: ReturnType<typeof rim>, fill: string, inward = false) => {
    for (let i = 0; i < lower.length; i++) {
      const next = (i + 1) % lower.length;
      const side = [upper[i], upper[next], lower[next], lower[i]];
      face(inward ? side.reverse() : side, tone(fill, .84 + .18 * (1 + Math.sin(i * Math.PI / 8)) / 2), false);
    }
  };
  const tableLegs = (color: string, y: number, h: number, inset = .35) => {
    for (const x of [-inset, inset]) {
      for (const z of [-inset, inset]) block(x, y, z, .08, h, .08, color);
    }
  };

  switch (object.category) {
    case 'couch': {
      const cloth = '#526b68';
      tableLegs('#59483a', -.43, .13);
      block(0, -.27, 0, .98, .25, .98, cloth);
      block(0, .12, .38, .97, .73, .23, cloth);
      for (const x of [-.41, .41]) block(x, -.01, -.08, .17, .37, .83, cloth);
      for (const x of [-.21, .21]) {
        block(x, -.08, -.06, .38, .13, .65, '#788e83');
        block(x, .19, .24, .36, .45, .16, '#758a80');
      }
      block(-.28, .2, .1, .18, .23, .12, '#bfb490');
      block(.28, .16, .08, .15, .19, .12, '#a68262');
      break;
    }
    case 'table': {
      const wood = '#8b684b';
      tableLegs('#614b3b', -.09, .76);
      const top = rim(.5, .49, .5);
      ring(rim(.5, .39, .5), top, wood);
      for (let i = 0; i < top.length; i++) {
        face([[0,.491,0], top[(i + 1) % top.length], top[i]], '#b98c62', false);
      }
      break;
    }
    case 'chair': {
      const wood = '#89674e';
      tableLegs('#654c3b', -.29, .4);
      block(0, -.06, 0, .96, .085, .95, wood);
      block(0, .01, -.025, .85, .07, .84, '#c1a080');
      for (const x of [-.38, .38]) block(x, .23, .39, .12, .51, .12, wood);
      block(0, .39, .39, .9, .17, .17, wood);
      block(0, .2, .39, .75, .07, .11, wood);
      break;
    }
    case 'counter': {
      const outer = '#87796c';
      block(0, -.04, 0, .95, .9, .94, outer);
      block(0, .47, 0, 1, .078, 1, '#c6b698');
      for (const x of [-.31, 0, .31]) {
        block(x, -.09, -.481, .277, .6, .024, '#9f917e');
        block(x, .046, -.5, .1, .035, .033, '#5e5b54');
      }
      break;
    }
    case 'bowl': {
      const body = object.attribute === 'ceramic' ? '#eee5cc' : '#b7a998';
      const top = rim(.5, .46, .5);
      const inner = rim(.42, .41, .42);
      const basin = rim(.2, -.24, .2);
      ring(rim(.26, -.45, .26), rim(.36, -.16, .36), body);
      ring(rim(.36, -.16, .36), top, body);
      ring(inner, top, tone(body, 1.04), true);
      ring(basin, inner, tone(body, .89), true);
      face(basin.reverse(), tone(body, .77), false);
      break;
    }
    case 'window': {
      block(0, 0, -.1, 1, 1, .27, '#ece5d2');
      block(0, 0, -.26, .86, .86, .03, '#8eb6c5');
      block(0, -.37, -.3, .86, .13, .03, '#6c9a8a');
      block(0, 0, -.34, .036, .89, .035, '#e8e3d3');
      block(0, -.07, -.34, .89, .038, .035, '#e8e3d3');
      block(0, -.45, -.37, 1.06, .067, .19, '#e8e3d3');
      break;
    }
    case 'plant': {
      const top = rim(.28, -.12, .28);
      ring(rim(.22, -.48, .22), top, '#aa6f55');
      face(top.reverse(), '#655444');
      for (let i = 0; i < 7; i++) {
        const a = i * 2.4;
        const x = Math.cos(a), z = Math.sin(a);
        face([[0,-.16,0],[x*.28,.16,z*.28],[x*.46,.27+(i%3)*.1,z*.42],[x*.31,.22,z*.3]], i % 2 ? '#567964' : '#718e68');
        face([[0,-.16,0],[x*.29,.12,z*.29],[x*.46,.27+(i%3)*.1,z*.42],[x*.22,.15,z*.31]], '#426858');
      }
      break;
    }
    case 'rug':
      face([[-.5,0,.5],[.5,0,.5],[.5,0,-.5],[-.5,0,-.5]], '#a58c71');
      face([[-.465,.001,.46],[.465,.001,.46],[.465,.001,-.46],[-.465,.001,-.46]], '#b7a389');
      break;
    case 'lamp':
      block(0, -.1, 0, .065, .72, .065, '#675844');
      ring(rim(.45, .21, .45), rim(.29, .46, .29), '#dbbf86');
      face(rim(.29, .46, .29).reverse(), '#ebce94');
      break;
    default:
      block(0, 0, 0, .98, .98, .98, '#947c63');
  }
  return result;
}

const roomColor = ['#b6a287', '#b0a598', '#b9a690', '#bea487'];
function tileFaces(): Face[] {
  const output: Face[] = [];
  rooms.forEach((room, index) => {
    const span = Math.ceil(room.width / .7), bands = Math.ceil(room.depth / 1.1);
    for (let column = 0; column < span; column++) {
      for (let row = 0; row < bands; row++) {
        const x = room.x - room.width / 2 + column * room.width / span;
        const z = room.z - room.depth / 2 + row * room.depth / bands;
        const r = x + room.width / span;
        const f = z + room.depth / bands;
        output.push({ vertices: [point(x,0,z),point(r,0,z),point(r,0,f),point(x,0,f)], fill: tone(roomColor[index % roomColor.length], 1 + ((row * 13 + column * 3) % 7 - 3) * .014), stroke: '#9b8a74' });
      }
    }
  });
  return output;
}

function wallFaces(): Face[] {
  const output: Face[] = [];
  const panel = (ax: number, az: number, bx: number, bz: number, base: number, top: number, fill: string) =>
    output.push({ vertices: [point(ax,base,az),point(bx,base,bz),point(bx,top,bz),point(ax,top,az)], fill });
  const window = objects.find(object => object.category === 'window');
  for (const { x1, z1, x2, z2, height: top } of walls) {
    const fill = Math.abs(x1 - x2) > Math.abs(z1 - z2) ? '#d8d4c8' : '#c2c7bd';
    const pane = window && z1 === z2 && Math.abs(window.z - z1) < .12 && window.x > x1 && window.x < x2 ? window : undefined;
    const left = pane ? pane.x - pane.width / 2 + .04 : x2;
    const right = pane ? pane.x + pane.width / 2 - .04 : x2;
    const ranges = pane ? [[x1,left],[right,x2]] : [[x1,x2]];
    for (const [start,end] of ranges) {
      const split = Math.max(1, Math.ceil(Math.hypot(end - start, z2 - z1) / 1.2));
      for (let i = 0; i < split; i++) {
        const a = i / split, b = (i + 1) / split;
        const ax = start + (end - start) * a, az = z1 + (z2 - z1) * a;
        const bx = start + (end - start) * b, bz = z1 + (z2 - z1) * b;
        panel(ax, az, bx, bz, 0, top, fill);
        panel(ax, az, bx, bz, 0, .095, '#a39b8b');
      }
    }
    if (pane) {
      panel(left, z1, right, z2, 0, pane.y - pane.height / 2 + .04, fill);
      panel(left, z1, right, z2, pane.y + pane.height / 2 - .04, top, fill);
      panel(left, z1, right, z2, 0, .095, '#a39b8b');
    }
  }
  // Lintels above the two traversable thresholds are outside the observation sight lines.
  panel(-3.1, 2.5, -.65, 2.5, 2.21, 2.7, '#d8d4c8');
  panel(-1.4, 5.5, .95, 5.5, 2.21, 2.7, '#d8d4c8');
  return output;
}

function floorLight(observation: readonly Object3D[]): Face[] {
  const result: Face[] = [];
  for (const object of observation) {
    if (object.category === 'window') {
      result.push({
        vertices: [point(object.x - .6, 0, object.z - .18), point(object.x + .68, 0, object.z - .18),
          point(object.x + .18, 0, object.z - 3.4), point(object.x - 1.72, 0, object.z - 3.4)],
        fill: '#fff0c4', opacity: .26,
      });
    } else if (object.y - object.height / 2 <= .03 && object.category !== 'rug') {
      const footprint = (expansion: number, opacity: number): Face => ({
        vertices: Array.from({ length: 14 }, (_, index) => {
          const angle = index * Math.PI / 7;
          return point(object.x + Math.cos(angle) * object.width * expansion, 0,
            object.z + Math.sin(angle) * object.depth * expansion);
        }),
        fill: '#473c33', opacity,
      });
      result.push(footprint(.67, .075), footprint(.56, .13));
    }
  }
  return result;
}

let floor: Face[] | undefined;
let architecture: Face[] | undefined;
const cachedGeometry = new WeakMap<Object3D, Face[]>();
function objectGeometry(object: Object3D) {
  const built = cachedGeometry.get(object) ?? geometry(object);
  cachedGeometry.set(object, built);
  return built;
}

function objectBox(camera: Camera, object: Object3D): Box | undefined {
  const points = objectGeometry(object).flatMap(({ vertices }) => clipNear(vertices.map(vertex => cameraSpace(camera, vertex))).map(project));
  if (!points.length) return;
  const left = Math.max(0, Math.min(...points.map(p => p.x)));
  const top = Math.max(0, Math.min(...points.map(p => p.y)));
  const right = Math.min(width, Math.max(...points.map(p => p.x)));
  const bottom = Math.min(height, Math.max(...points.map(p => p.y)));
  if (right - left < 4 || bottom - top < 3) return;
  return { left, top, right, bottom };
}

function drawFace(camera: Camera, { vertices, fill, stroke, opacity, frontOnly }: Face) {
  const cameraVertices = vertices.map(vertex => cameraSpace(camera, vertex));
  if (frontOnly) {
    const [a, b, c] = cameraVertices;
    const u = point(b.x - a.x, b.y - a.y, b.z - a.z), v = point(c.x - a.x, c.y - a.y, c.z - a.z);
    const facing = (u.y * v.z - u.z * v.y) * a.x + (u.z * v.x - u.x * v.z) * a.y + (u.x * v.y - u.y * v.x) * a.z;
    if (facing >= 0) return;
  }
  const projected = clipNear(cameraVertices).map(project);
  if (projected.length < 3 || projected.every(p => p.x < 0) || projected.every(p => p.x > width)
    || projected.every(p => p.y < 0) || projected.every(p => p.y > height)) return;
  const depth = projected.reduce((sum, p) => sum + p.depth, 0) / projected.length;
  return { depth, markup: '<polygon points="' + projected.map(screenString).join(' ') + '" fill="' + fill + '"'
    + (opacity ? ' fill-opacity="' + opacity + '"' : '')
    + (stroke ? ' stroke="' + stroke + '" stroke-width=".7" stroke-linejoin="round"' : '') + '/>' };
}

// Episode snapshots are immutable. Reuse the same projected scene for the viewport and its crops.
const projectedViews = new WeakMap<Camera, WeakMap<readonly Object3D[], string>>();
function sceneContent(camera: Camera, observation: readonly Object3D[]) {
  const cached = projectedViews.get(camera) ?? new WeakMap<readonly Object3D[], string>();
  const markup = cached.get(observation);
  if (markup !== undefined) return markup;
  floor ??= tileFaces();
  architecture ??= wallFaces();
  const foregroundFloor = [...floor, ...floorLight(observation)].map(face => drawFace(camera, face)?.markup ?? '').join('');
  const furniture = observation.flatMap(objectGeometry);
  const faces = [...architecture, ...furniture].flatMap((face) => {
    const projected = drawFace(camera, face);
    return projected ? [projected] : [];
  });
  const scene = foregroundFloor + faces.sort((a,b) => b.depth - a.depth).map(face => face.markup).join('');
  cached.set(observation, scene);
  projectedViews.set(camera, cached);
  return scene;
}

function overlay(box: Box, index: number, selected: boolean) {
  const { left, top, right, bottom } = box;
  const color = selected ? '#136f61' : axes[index % axes.length];
  const label = String.fromCharCode(65 + index);
  const labelX = Math.min(width - 38, left);
  const labelY = Math.max(5, top - 38);
  return '<rect x="' + coordinate(left) + '" y="' + coordinate(top) + '" width="' + coordinate(right-left) + '" height="' + coordinate(bottom-top)
    + '" fill="none" stroke="' + color + '" stroke-width="2.5"' + (selected ? '' : ' stroke-dasharray="6 4"') + '/>'
    + '<rect x="' + coordinate(labelX) + '" y="' + coordinate(labelY) + '" width="36" height="33" fill="' + color + '"/>'
    + '<text x="' + coordinate(labelX + 18) + '" y="' + coordinate(labelY + 25) + '" fill="white" font-family="system-ui,sans-serif" font-size="25" font-weight="650" text-anchor="middle">'
    + label + '</text>';
}

export function agentScene(camera: Camera, observation: readonly Object3D[], candidateIds: readonly string[] = [], selectedId?: string) {
  const overlays = candidateIds.map((id, index) => {
    const object = observation.find(region => region.id === id);
    const box = object && objectBox(camera, object);
    return box ? overlay(box, index, id === selectedId) : '';
  }).join('');
  const observed = observation.map(object => object.label).join(', ');
  return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" role="img" aria-label="Synthetic first-person agent view'
    + (observed ? '. Visible objects: ' + svgText(observed) : '') + '" style="display:block;width:100%;height:auto;background:#d6d9cf;overflow:hidden">'
    + sceneContent(camera, observation) + overlays + '</svg>';
}

export function candidateCrop(camera: Camera, observation: readonly Object3D[], objectId: string) {
  const object = observation.find(region => region.id === objectId);
  const box = object && objectBox(camera, object);
  if (!box || !object) return '';
  const centerX = (box.left + box.right) / 2, centerY = (box.top + box.bottom) / 2;
  const span = Math.min(540, Math.max(box.right - box.left, box.bottom - box.top, 32) * 1.4);
  const left = Math.min(width - span, Math.max(0, centerX - span / 2));
  const top = Math.min(height - span, Math.max(0, centerY - span / 2));
  const crop = [left, top, span, span].map(coordinate).join(' ');
  return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="' + crop + '" role="img" aria-label="Synthetic region crop for ' + svgText(object.label)
    + '" style="display:block;width:100%;height:auto;overflow:hidden;background:#d6d9cf">' + sceneContent(camera, observation) + '</svg>';
}

export function floorMap(camera: Camera, visitedIds: readonly string[] = [], candidateIds: readonly string[] = []) {
  const mapWidth = 340, mapHeight = 255;
  const minX = Math.min(...rooms.map(room => room.x - room.width / 2));
  const maxX = Math.max(...rooms.map(room => room.x + room.width / 2));
  const minZ = Math.min(...rooms.map(room => room.z - room.depth / 2));
  const maxZ = Math.max(...rooms.map(room => room.z + room.depth / 2));
  const scale = Math.min((mapWidth - 24) / (maxX - minX), (mapHeight - 24) / (maxZ - minZ));
  const mapX = (x: number) => mapWidth / 2 + (x - (maxX + minX) / 2) * scale;
  const mapY = (z: number) => mapHeight / 2 - (z - (maxZ + minZ) / 2) * scale;
  const mapPoint = ({ x,z }: { x: number; z: number }) => screenString({ x: mapX(x), y: mapY(z) });
  const lines = walls.map(({ x1,z1,x2,z2 }) => '<path d="M' + mapPoint({ x:x1,z:z1 }) + 'L' + mapPoint({ x:x2,z:z2 }) + '" stroke="#65746f" stroke-width="1.5"/>').join('');
  const cells = rooms.map((room, index) => '<rect x="' + coordinate(mapX(room.x - room.width / 2)) + '" y="' + coordinate(mapY(room.z + room.depth / 2))
    + '" width="' + coordinate(room.width * scale) + '" height="' + coordinate(room.depth * scale) + '" fill="' + ['#e9e5d7','#dee4da','#e6e0d6','#e8ddca'][index % 4] + '"/>'
    + '<text x="' + coordinate(mapX(room.x - room.width / 2) + 6) + '" y="' + coordinate(mapY(room.z + room.depth / 2) + 15)
    + '" fill="' + ink + '" font-family="system-ui,sans-serif" font-size="10" font-weight="600">' + svgText(room.label) + '</text>').join('');
  const nodes = Object.values(viewpoints).map(viewpoint => '<circle cx="' + coordinate(mapX(viewpoint.x)) + '" cy="' + coordinate(mapY(viewpoint.z))
    + '" r="' + (visitedIds.includes(viewpoint.id) ? '3.5' : '2.4') + '" fill="' + (visitedIds.includes(viewpoint.id) ? accent : '#7d8d86') + '"/>').join('');
  const trail = visitedIds.flatMap(id => {
    const target = viewpoints[id as keyof typeof viewpoints];
    return target ? [mapPoint(target)] : [];
  });
  const candidates = candidateIds.map((id, index) => {
    const object = objects.find(object => object.id === id);
    if (!object) return '';
    return '<circle cx="' + coordinate(mapX(object.x)) + '" cy="' + coordinate(mapY(object.z)) + '" r="7" fill="' + axes[index % axes.length]
      + '"/><text x="' + coordinate(mapX(object.x)) + '" y="' + coordinate(mapY(object.z) + 3) + '" text-anchor="middle" fill="white"'
      + ' font-family="system-ui,sans-serif" font-size="9" font-weight="700">' + String.fromCharCode(65 + index) + '</text>';
  }).join('');
  const direction = camera.heading * 180 / Math.PI;
  return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 255" role="img" aria-label="Top-down environmental overview. Blue arrow shows the agent heading. Blue trail shows visited viewpoints."'
    + ' style="display:block;width:100%;height:auto;background:#f2f1ec">' + cells + lines + nodes
    + '<polyline points="' + trail.join(' ') + '" fill="none" stroke="' + accent + '" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>'
    + candidates + '<path d="M0 -9L6 6L0 3L-6 6Z" fill="' + accent + '" stroke="white" stroke-width="1.2"'
    + ' transform="translate(' + coordinate(mapX(camera.x)) + ' ' + coordinate(mapY(camera.z)) + ') rotate(' + coordinate(direction) + ')"/></svg>';
}
