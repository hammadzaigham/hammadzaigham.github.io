import { emptyGraph, observe, project, scenarios, viewpoints } from './environment.ts';
import type { Clause, GraphEdge, GraphNode, GraphState, Relation, Scenario, ScenarioId, SceneObject, Viewpoint } from './environment.ts';

export type Mode = 'fast' | 'vlm' | 'graph' | 'full';
export type Expert = 'vlm' | 'graph';
export interface EpisodeConfig {
  mode: Mode;
  budget: number;
  seed?: number;
}
export const costs = { backbone: 4, vlm: 12, graph: 8 };
export const settings = { threshold: .63, hysteresis: .06, emaRetention: .22, cooldown: 2, perStep: 22, remainingShare: .65, graphCapacity: 12, ttl: 5, maxSteps: 8 };

export interface Uncertainty {
  entropy: number;
  margin: number;
  raw: number;
  ema: number;
  threshold: number;
  active: boolean;
  belowCount: number;
  cooldown: number;
}
export interface GateDecision {
  experts: Expert[];
  reason: string;
  estimated: number;
  allowance: number;
  hardBlock: boolean;
}
export interface Candidate {
  object: SceneObject;
  initial: number;
  contextual: number | null;
  relational: number | null;
  refined: number;
  evidence: string[];
}
export interface Action {
  id: string;
  label: string;
  initial: number;
  refined: number;
}
export interface DecisionStep {
  index: number;
  viewpoint: Viewpoint;
  observation: SceneObject[];
  candidates: Candidate[];
  uncertainty: Uncertainty;
  gate: GateDecision;
  graph: GraphState;
  actions: Action[];
  selected: Action;
  spent: number;
  remaining: number;
  path: string[];
  clause: string;
  groundedId: string | null;
}
export interface Episode {
  scenario: Scenario;
  config: EpisodeConfig;
  steps: DecisionStep[];
  outcome: { success: boolean; steps: number; distance: number; expertCalls: number; spent: number; triggerRate: number; groundedId: string | null };
}

export function softmax(logits: number[]): number[] {
  if (!logits.length) return [];
  const max = Math.max(...logits);
  const weights = logits.map(logit => Math.exp(logit - max));
  const total = weights.reduce((sum, weight) => sum + weight, 0);
  return weights.map(weight => weight / total);
}

export function uncertaintyFor(probabilities: number[], previous?: Uncertainty, cooldown = 0): Uncertainty {
  const ranked = [...probabilities].sort((a, b) => b - a);
  const entropy = -probabilities.reduce((sum, p) => sum + (p > 0 ? p * Math.log(p) : 0), 0);
  // The paper's margin is signed: runner-up minus the best probability.
  const margin = ranked.length > 1 ? ranked[1] - ranked[0] : -1;
  const raw = ranked.length > 1 ? .62 * entropy / Math.log(ranked.length) + .38 * (1 + margin) : 0;
  const ema = previous ? settings.emaRetention * previous.ema + (1 - settings.emaRetention) * raw : raw;
  const threshold = settings.threshold;
  const belowCount = ema < threshold - settings.hysteresis ? (previous?.belowCount ?? 0) + 1 : 0;
  const active = ema > threshold + settings.hysteresis || Boolean(previous?.active && belowCount < 2);
  return { entropy, margin, raw, ema, threshold, active, belowCount, cooldown };
}

export function gateFor(mode: Mode, eligible: Expert[], uncertainty: Uncertainty, remaining: number, blocked: boolean): GateDecision {
  const allowance = Math.max(0, Math.min(settings.perStep, settings.remainingShare * remaining));
  const enabled: Expert[] = mode === 'full' ? ['vlm','graph'] : mode === 'fast' ? [] : [mode];
  const result: GateDecision = { experts: [], reason: '', estimated: 0, allowance, hardBlock: false };
  if (!enabled.length) return { ...result, reason: 'Fast Path Only disables expert calls.' };
  if (blocked || remaining < Math.min(...enabled.map(expert => costs[expert]))) {
    return { ...result, reason: 'Hard block: remaining quota cannot fund the least expensive enabled expert. The backbone continues.', hardBlock: true };
  }
  if (!uncertainty.active || uncertainty.ema <= uncertainty.threshold) return { ...result, reason: 'The ambiguity signal does not cross the trigger.' };
  if (uncertainty.cooldown) return { ...result, reason: 'An expert recently ran. The cooldown favors the backbone.' };
  const feasible = eligible.filter(expert => enabled.includes(expert));
  if (!feasible.length) return { ...result, reason: 'No enabled expert matches the observed clause evidence.' };
  // Synthetic expected utility rewards evidence matching the active clause. The paper uses a learned gate.
  const value = { vlm: 1, graph: .76 };
  const ranked = feasible.sort((a, b) => value[b] / costs[b] - value[a] / costs[a]);
  for (const expert of ranked) {
    if (result.estimated + costs[expert] > allowance) continue;
    const expectedBenefit = uncertainty.ema * value[expert];
    if (expectedBenefit / costs[expert] < .04) continue;
    result.experts.push(expert);
    result.estimated += costs[expert];
  }
  return { ...result, reason: result.experts.length
    ? 'Ambiguity and clause evidence justify the selected experts within the remaining allowance.'
    : 'The eligible evidence does not justify an affordable expert call at this step.' };
}
const distance = (a: { x: number; z: number }, b: { x: number; z: number }): number => Math.hypot(a.x - b.x, a.z - b.z);

function relationsBetween(a: GraphNode, b: GraphNode): GraphEdge[] {
  const edges: GraphEdge[] = [];
  const add = (relation: Relation, confidence: number) => edges.push({ from: a.id, to: b.id, relation, confidence });
  const dx = (a.box.left + a.box.right - b.box.left - b.box.right) / 2;
  const dy = (a.box.top + a.box.bottom - b.box.top - b.box.bottom) / 2;
  // Image-plane relations only compare regions measured from the same observation.
  if (a.lastSeen === b.lastSeen) {
    if (Math.abs(dx) > .5 * Math.abs(dy)) add(dx < 0 ? 'left_of' : 'right_of', .75);
    if (Math.abs(dy) > .5 * Math.abs(dx)) add(dy < 0 ? 'above' : 'below', .75);
    if (a.box.left > b.box.left && a.box.top > b.box.top && a.box.right < b.box.right && a.box.bottom < b.box.bottom &&
      distance(a.object, b.object) < Math.max(b.object.width, b.object.depth)) add('in', .8);
  }
  // The synthetic simulator tracks observed RGB-D positions in one coordinate frame.
  const dist = distance(a.object, b.object);
  if (dist < 2.35) add('next_to', 1 - .2 * dist / 2.35);
  if (dist < 3.3) add('near', 1 - .25 * dist / 3.3);
  return edges;
}

export function updateGraph(graph: GraphState, observation: SceneObject[], step: number, viewpoint = viewpoints.junction): GraphState {
  const changes: GraphState['changes'] = { inserted: [], updated: [], evicted: [], pruned: [] };
  const nodes = new Map<string, GraphNode>();
  for (const node of graph.nodes) {
    const age = step - node.lastSeen;
    if (age > settings.ttl) changes.evicted.push(node.id);
    else nodes.set(node.id, { ...node, age });
  }
  for (const object of observation) {
    const box = project(viewpoint, object);
    if (!box) continue;
    (nodes.has(object.id) ? changes.updated : changes.inserted).push(object.id);
    nodes.set(object.id, { id: object.id, object, box, confidence: Math.max(.5, .98 - .03 * distance(viewpoint, object)), lastSeen: step, age: 0 });
  }
  const ordered = [...nodes.values()].sort((a, b) => a.age - b.age || b.confidence - a.confidence || a.id.localeCompare(b.id));
  changes.evicted.push(...ordered.slice(settings.graphCapacity).map(node => node.id));
  const retained = ordered.slice(0, settings.graphCapacity);
  return { nodes: retained, edges: retained.flatMap(a => retained.flatMap(b => a === b ? [] : relationsBetween(a, b))), changes };
}

function relationalEvidence(object: SceneObject, constraint: NonNullable<Clause['relation']>, graph: GraphState): number {
  const anchors = new Set(graph.nodes.filter(node => node.object.category === constraint.anchor).map(node => node.id));
  const origins = constraint.via
    ? graph.nodes.filter(node => node.object.category === constraint.via && distance(node.object, object) <= .85)
    : graph.nodes.filter(node => node.id === object.id);
  const scores = origins.flatMap(origin => graph.edges
    .filter(edge => edge.from === origin.id && anchors.has(edge.to) && edge.relation === constraint.type)
    .map(edge => edge.confidence * origin.confidence * (graph.nodes.find(node => node.id === edge.to)?.confidence ?? 0)));
  return Math.max(0, ...scores);
}

function candidatesFor(observation: SceneObject[], clause: Clause, viewpoint: Viewpoint, seed: number, prior: string | null): Candidate[] {
  const matches = observation.filter(object => object.category === clause.category).slice(0, 6);
  // The coarse surrogate never reads the material, relation labels, or evaluation target.
  const logits = matches.map((object, i) => object.coarse - .04 * distance(viewpoint, object) +
    (object.id === prior ? .32 : 0) + Math.sin((seed + 17 * i) * 12.9898) * .025);
  const probabilities = softmax(logits);
  return matches.map((object, i) => ({
    object, initial: probabilities[i], contextual: null, relational: null, refined: probabilities[i], evidence: [],
  }));
}

function refineCandidates(candidates: Candidate[], clause: Clause, expert: GateDecision, graph: GraphState, remaining: number): Candidate[] {
  if (!expert.experts.length || !candidates.length) return candidates;
  const contextual = expert.experts.includes('vlm') && clause.detail
    ? softmax(candidates.map(({ object }) => object.attribute === clause.detail ? .9 / .32 : .08 / .32))
    : undefined;
  const relation = clause.relation;
  const relational = expert.experts.includes('graph') && relation
    ? candidates.map(({ object }) => relationalEvidence(object, relation, graph))
    : undefined;
  const relationalWeights = relational && relational.some(value => value > 0) ? softmax(relational.map(value => value / .22)) : undefined;
  const fusionWeight = .52 + .12 * Math.min(1, remaining / 48);
  const refined = candidates.map((candidate, i) => {
    const terms = [contextual?.[i], relationalWeights?.[i]].filter((value): value is number => value !== undefined);
    const mixture = terms.reduce((sum, value) => sum + value, 0) / Math.max(1, terms.length);
    const evidence: string[] = [];
    if (contextual && clause.detail) {
      const observed = candidate.object.attribute ?? 'unknown';
      evidence.push(observed === clause.detail
        ? `Simulated appearance cue: ${observed} matches the requested attribute.`
        : `Simulated appearance cue: ${observed} does not match ${clause.detail}.`);
    }
    if (relational && relation) {
      const predicate = relation.type.replaceAll('_', ' ');
      evidence.push(relational[i] > 0
        ? `Observed layout supports “${predicate} ${relation.anchor}”.`
        : `No observed edge supports “${predicate} ${relation.anchor}”.`);
    }
    return {
      ...candidate,
      contextual: contextual?.[i] ?? null,
      relational: relational?.[i] ?? null,
      refined: terms.length ? (1 - fusionWeight) * candidate.initial + fusionWeight * mixture : candidate.initial,
      evidence,
    };
  });
  if (relational?.some(value => value > 0)) {
    graph.changes.pruned.push(...refined.filter((candidate, i) => relational[i] === 0 && candidate.refined < .36).map(candidate => candidate.object.id));
  }
  return refined;
}

function actionLogits(viewpoint: Viewpoint, visited: string[], intermediate: boolean, candidates: Candidate[], score: 'initial' | 'refined') {
  const logits = viewpoint.neighbors.map(id => visited.includes(id) ? -1 : .5);
  let stop = -1.1;
  if (intermediate) return [...logits, stop];
  for (const candidate of candidates) {
    const waypoint = candidate.object.waypoint;
    if (waypoint === viewpoint.id) stop += .65 + 3 * candidate[score];
    const localIndex = viewpoint.neighbors.indexOf(waypoint);
    if (localIndex >= 0) logits[localIndex] += 3 * candidate[score];
  }
  return [...logits, stop];
}

export function runEpisode(id: ScenarioId, config: EpisodeConfig): Episode {
  const scenario = scenarios[id];
  const { start, clauses } = scenario;
  const steps: DecisionStep[] = [];
  let path = [start];
  let graph = emptyGraph();
  let previous: Uncertainty | undefined;
  let lastExpert = -Infinity;
  let spent = 0;
  let distanceMoved = 0;
  let expertCalls = 0;
  let clauseIndex = 0;
  let blocked = false;
  let groundedId: string | null = null;
  for (let index = 0; index < settings.maxSteps; index++) {
    const viewpoint = viewpoints[path.at(-1)!];
    const observation = observe(viewpoint);
    const activeClause = clauses[clauseIndex];
    const intermediate = clauseIndex < clauses.length - 1;
    const candidates = candidatesFor(observation, activeClause, viewpoint, (config.seed ?? 2026) + index, groundedId);
    const uncertainty = uncertaintyFor(candidates.map(candidate => candidate.initial), previous, Math.max(0, settings.cooldown - (index - lastExpert - 1)));
    const relevant = observation.filter(object => [activeClause.category, activeClause.relation?.anchor, activeClause.relation?.via, 'couch'].includes(object.category));
    const freshGraph = updateGraph(graph, relevant, index, viewpoint);
    const eligible: Expert[] = [];
    if (candidates.length > 1 && activeClause.detail) eligible.push('vlm');
    if (candidates.length > 1 && activeClause.relation &&
      freshGraph.nodes.some(node => node.object.category === activeClause.relation?.anchor)) eligible.push('graph');
    spent += costs.backbone;
    const gate = gateFor(config.mode, eligible, uncertainty, config.budget - spent, blocked);
    blocked = gate.hardBlock;
    if (gate.experts.length) lastExpert = index;
    spent += gate.estimated;
    expertCalls += gate.experts.length;
    const refined = refineCandidates(candidates, activeClause, gate, freshGraph, config.budget - spent);
    const initial = softmax(actionLogits(viewpoint, path, intermediate, refined, 'initial'));
    const post = softmax(actionLogits(viewpoint, path, intermediate, refined, 'refined'));
    const actions = [...viewpoint.neighbors, 'stop'].map((id, i) => ({
      id, label: id === 'stop' ? 'Stop' : 'Move to ' + viewpoints[id].label, initial: initial[i], refined: post[i],
    }));
    const selected = actions.reduce((best, action) => best.refined >= action.refined ? best : action);
    const choice = [...refined].sort((a, b) => b.refined - a.refined).find(candidate =>
      candidate.object.waypoint === (selected.id === 'stop' ? viewpoint.id : selected.id));
    if (choice || selected.id === 'stop') groundedId = choice?.object.id ?? null;
    steps.push({
      index, viewpoint, observation, candidates: refined, uncertainty, gate, graph: freshGraph, actions, selected,
      spent, remaining: Math.max(0, config.budget - spent), path, clause: activeClause.phrase, groundedId,
    });
    graph = freshGraph;
    if (selected.id === 'stop') break;
    if (intermediate && candidates.length) {
      clauseIndex++;
      groundedId = null;
      previous = undefined;
    } else previous = uncertainty;
    const next = viewpoints[selected.id];
    distanceMoved += distance(viewpoint, next);
    path = [...path, selected.id];
  }
  const last = steps.at(-1)!;
  return {
    scenario, config, steps,
    outcome: {
      // Ground truth is used only at this evaluation boundary.
      success: last.selected.id === 'stop' && last.groundedId === scenario.target,
      steps: steps.length, distance: distanceMoved, expertCalls, spent, groundedId,
      triggerRate: steps.filter(step => step.gate.experts.length > 0).length / steps.length,
    },
  };
}
