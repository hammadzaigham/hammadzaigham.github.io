import assert from 'node:assert/strict';
import test from 'node:test';
import { columns, findRoute, goal, scenarios, start } from '../src/lib/navigation-sandbox.ts';

test('navigation routes take the shortest open passage and detour around a new wall', () => {
  const corridor = findRoute(new Set(scenarios.corridor));
  const walls = new Set<number>(scenarios.detour);
  const detour = findRoute(walls);
  assert.equal(corridor.length - 1, 7);
  assert.equal(detour.length - 1, 9);
  assert.equal(detour[0], start);
  assert.equal(detour.at(-1), goal);
  for (const [index, cell] of detour.entries()) {
    assert.ok(!walls.has(cell));
    if (!index) continue;
    const previous = detour[index - 1];
    const dx = Math.abs(cell % columns - previous % columns);
    const dy = Math.abs(Math.floor(cell / columns) - Math.floor(previous / columns));
    assert.equal(dx + dy, 1);
  }
});

test('navigation reports an unreachable goal when the wall crosses every row', () => {
  assert.deepEqual(findRoute(new Set(scenarios.blocked)), []);
});
