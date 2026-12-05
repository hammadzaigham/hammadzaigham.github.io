import assert from 'node:assert/strict';
import test from 'node:test';
import { observe, viewpoints } from '../src/lib/dygrav/environment.ts';
import { agentScene, candidateCrop, floorMap } from '../src/lib/dygrav-scene.ts';

test('agent overlays and crops require a visible object in the current observation', () => {
  const view = viewpoints.living;
  const observation = observe(view);
  const hiddenCandidate = 'ceramic-bowl';
  assert.equal(candidateCrop(view, observation, hiddenCandidate), '');
  assert.equal(agentScene(view, observation, [hiddenCandidate]), agentScene(view, observation));
  const junction = viewpoints.junction;
  const nextObservation = observe(junction);
  const crop = candidateCrop(junction, nextObservation, hiddenCandidate);
  assert.match(crop, /Synthetic region crop for Bowl on Table/);
  assert.doesNotMatch(crop, /viewBox="0 0 960 540"/);
  assert.notEqual(agentScene(junction, nextObservation, [hiddenCandidate]), agentScene(junction, nextObservation));
});

test('perspective projection stays finite at each viewpoint and keeps the map trail separate', () => {
  for (const viewpoint of Object.values(viewpoints)) {
    const scene = agentScene(viewpoint, observe(viewpoint));
    assert.doesNotMatch(scene, /NaN|Infinity/);
    assert.match(scene, /<polygon[^>]+>/);
  }
  const map = floorMap(viewpoints.hall, ['living', 'hall'], []);
  assert.match(map, /Top-down environmental overview/);
  assert.match(map, /<polyline points="[^"]+ [^"]+"/);
});
