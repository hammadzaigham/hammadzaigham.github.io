import assert from 'node:assert/strict';
import test from 'node:test';
import { runEpisode, uncertaintyFor, gateFor, updateGraph, costs, softmax } from '../src/lib/dygrav/episode.ts';
import { emptyGraph, observe, viewpoints, objects } from '../src/lib/dygrav/environment.ts';

test('seeded replay is deterministic and isolated across modes', () => {
  const settings = { mode: 'full', budget: 70, seed: 22 } as const;
  const first = runEpisode('compound', settings);
  runEpisode('compound', { ...settings, mode: 'fast' });
  assert.deepEqual(runEpisode('compound', settings), first);
});

test('grounding probability, signed gap, and threshold behavior are consistent', () => {
  assert.equal(softmax([1, 1]).reduce((sum, p) => sum + p, 0), 1);
  const tied = uncertaintyFor([.5, .5]);
  const clear = uncertaintyFor([.9, .1]);
  assert.equal(tied.entropy, Math.log(2));
  assert.equal(tied.margin, 0);
  assert.equal(clear.margin, -.8);
  assert.ok(tied.raw > clear.raw);
  assert.equal(tied.active, true);
  assert.equal(clear.active, false);
  const once = uncertaintyFor([1], tied);
  assert.equal(once.active, true);
  assert.equal(uncertaintyFor([1], once).active, false);
});

test('gate enforces cooldown and budget, while backbone can continue after hard-block', () => {
  const uncertainty = uncertaintyFor([.5, .5]);
  assert.equal(gateFor('full', ['vlm', 'graph'], uncertainty, 1, false).hardBlock, true);
  assert.deepEqual(gateFor('full', ['vlm', 'graph'], { ...uncertainty, cooldown: 1 }, 60, false).experts, []);
  const episode = runEpisode('compound', { mode: 'full', budget: 2 });
  assert.ok(episode.steps.some(step => step.gate.hardBlock));
  assert.ok(episode.steps.length > 2);
  assert.ok(episode.outcome.spent > 2);
  assert.equal(episode.outcome.expertCalls, 0);
});

test('relational memory matches observations, caps size, and evicts stale nodes', () => {
  const observations = observe(viewpoints.junction);
  const graph = updateGraph(emptyGraph(), observations, 0);
  assert.ok(graph.nodes.length > 0 && graph.nodes.length <= 12);
  const updated = updateGraph(graph, observations, 1);
  assert.ok(updated.changes.updated.length > 0);
  assert.ok(updated.nodes.every(node => node.lastSeen === 1));
  assert.equal(updateGraph(updated, [], 7).nodes.length, 0);
  const crowded = updateGraph(emptyGraph(), [...observations, ...objects.map((object, i) => ({ ...object, id: 'new-' + i }))], 0);
  assert.equal(crowded.nodes.length, 12);
});

test('observations exclude hidden targets and guide actual actions and fusion', () => {
  const episode = runEpisode('compound', { mode: 'full', budget: 70 });
  const fast = runEpisode('compound', { mode: 'fast', budget: 70 });
  assert.equal(episode.steps[0].observation.some(object => object.id === 'ceramic-bowl'), false);
  assert.deepEqual(episode.steps[0].candidates.map(candidate => candidate.object.id), ['couch']);
  assert.equal(episode.outcome.success, true);
  assert.equal(fast.outcome.success, false);
  const escalation = episode.steps.find(step => step.gate.experts.length === 2);
  assert.ok(escalation);
  assert.ok(escalation.candidates.find(candidate => candidate.object.id === 'ceramic-bowl')!.refined > .5);
  assert.ok(escalation.candidates.every(candidate => escalation.observation.includes(candidate.object)));
  assert.equal(episode.steps[escalation.index + 1].viewpoint.id, escalation.selected.id);
  const accounting = episode.steps.reduce((sum, step) => sum + costs.backbone + step.gate.experts.reduce((total, expert) => total + costs[expert], 0), 0);
  assert.equal(episode.outcome.spent, accounting);
});

test('clear route succeeds without escalation, and relational evidence changes the chair choice', () => {
  const clear = runEpisode('clear', { mode: 'full', budget: 70 });
  assert.equal(clear.outcome.success, true);
  assert.equal(clear.outcome.expertCalls, 0);
  assert.equal(runEpisode('relational', { mode: 'vlm', budget: 70 }).outcome.success, false);
  assert.equal(runEpisode('relational', { mode: 'graph', budget: 70 }).outcome.success, true);
});
