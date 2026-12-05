export const columns = 8;
export const rows = 6;
export const start = 25;
export const goal = 30;

export const scenarios = {
  corridor: [4, 12, 20, 28],
  detour: [4, 12, 20, 28, 36],
  blocked: [4, 12, 20, 28, 36, 44],
} as const;

export function findRoute(blocked: ReadonlySet<number>) {
  const frontier = [start];
  const parent = new Map<number, number | null>([[start, null]]);
  for (const cell of frontier) {
    if (cell === goal) {
      const route = [];
      for (let step: number | null = goal; step !== null; step = parent.get(step)!) {
        route.push(step);
      }
      return route.reverse();
    }
    const col = cell % columns;
    const row = Math.floor(cell / columns);
    const neighbors = [
      col < columns - 1 ? cell + 1 : -1,
      row < rows - 1 ? cell + columns : -1,
      col > 0 ? cell - 1 : -1,
      row > 0 ? cell - columns : -1,
    ];
    for (const neighbor of neighbors) {
      if (neighbor < 0 || blocked.has(neighbor) || parent.has(neighbor)) continue;
      parent.set(neighbor, cell);
      frontier.push(neighbor);
    }
  }
  return [];
}

export const routePoints = (route: number[]) =>
  route.map(cell => `${cell % columns + .5},${Math.floor(cell / columns) + .5}`).join(' ');

export const routeSummary = (route: number[]) =>
  route.length ? `${route.length - 1} moves to the goal` : 'No route to the goal';
