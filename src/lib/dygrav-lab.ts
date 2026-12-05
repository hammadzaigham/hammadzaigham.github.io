import { runEpisode } from './dygrav/episode';
import { scenarios, viewpoints } from './dygrav/environment';
import { agentScene, candidateCrop, floorMap } from './dygrav-scene';

type Episode = ReturnType<typeof runEpisode>;
type Step = Episode['steps'][number];
type Mode = Parameters<typeof runEpisode>[1]['mode'];
type Scenario = Parameters<typeof runEpisode>[0];
type Stage = 'Observe' | 'Backbone' | 'Uncertainty' | 'Gate' | 'Experts' | 'Fusion' | 'Action';

const modes: Record<Mode, string> = {
  fast: 'Fast Path Only',
  vlm: 'Contextual Expert',
  graph: 'Relational Expert',
  full: 'Full Simulation',
};
const expertLabels = { vlm: 'Contextual VLM', graph: 'Relational Scene Graph' };
const stages: Stage[] = ['Observe', 'Backbone', 'Uncertainty', 'Gate', 'Experts', 'Fusion', 'Action'];

const percent = (value: number) => Math.round(value * 100) + '%';
const escape = (value: string) => value.replace(/[&<>"']/g, char => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
}[char]!));
const score = (label: string, value: number) =>
  `<div class="score-row"><span>${escape(label)}</span><strong>${percent(value)}</strong><meter min="0" max="1" value="${value}" aria-label="${escape(label)}"></meter></div>`;

export function mountDygravLab(root: HTMLElement) {
  const get = <T extends HTMLElement = HTMLElement>(name: string) => root.querySelector<T>('[data-' + name + ']')!;
  const scenarioInput = get<HTMLSelectElement>('scenario');
  const modeInput = get<HTMLSelectElement>('mode');
  const budgetInput = get<HTMLInputElement>('budget');
  const speed = get<HTMLSelectElement>('speed');
  const detailed = get<HTMLInputElement>('detail');
  const play = get<HTMLButtonElement>('play');
  const prev = get<HTMLButtonElement>('prev');
  const next = get<HTMLButtonElement>('next');
  const agent = get('agent-scene');
  const map = get('floor-map');
  const comparison = get('comparison');
  const inspector = root.querySelector('.lab-inspector')!;
  const panels = [...root.querySelectorAll<HTMLButtonElement>('[data-panel]')];
  const panes = [...root.querySelectorAll<HTMLElement>('[data-pane]')];
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  let episode: Episode;
  let index = 0;
  let stageIndex = 0;
  let playing = false;
  let inView = true;
  let timer: number | undefined;
  let panel = 'grounding';
  let selectedNode = '';
  let previousView = '';
  let sceneKey = '';
  let mapKey = '';
  let comparisonKey = '';
  let graphSlots = new Map<string, number>();

  for (const [id, scenario] of Object.entries(scenarios)) {
    scenarioInput.add(new Option(scenario.title, id));
  }
  scenarioInput.value = 'compound';
  const config = () => ({ mode: modeInput.value as Mode, budget: Number(budgetInput.value) });
  const current = () => episode.steps[index];
  const currentStages = () => detailed.checked
    ? stages.filter(stage => stage !== 'Experts' || current().gate.experts.length)
    : ['Action' as const];
  const finished = () => index === episode.steps.length - 1 && stageIndex === currentStages().length - 1;

  function showPlayback() {
    get('play-text').textContent = playing ? 'Pause' : finished() ? 'Replay' : 'Play';
    get('play-start').hidden = playing;
    get('play-pause').hidden = !playing;
  }

  function stopTimer() {
    window.clearTimeout(timer);
    timer = undefined;
  }

  function schedule() {
    stopTimer();
    if (!playing || !inView || document.hidden) return;
    timer = window.setTimeout(() => {
      if (advance(1)) render();
      if (finished()) {
        playing = false;
        showPlayback();
      } else {
        schedule();
      }
    }, Number(speed.value) * (detailed.checked ? .65 : 1));
  }

  function stop() {
    playing = false;
    stopTimer();
    showPlayback();
  }

  function advance(direction: 1 | -1) {
    const nextStage = stageIndex + direction;
    if (nextStage >= 0 && nextStage < currentStages().length) stageIndex = nextStage;
    else if (episode.steps[index + direction]) {
      index += direction;
      stageIndex = direction === 1 ? 0 : currentStages().length - 1;
      selectedNode = '';
    } else return false;
    return true;
  }

  function renderGrounding(step: Step, stage: Stage) {
    const showExperts = ['Experts', 'Fusion', 'Action'].includes(stage);
    const showRefinement = ['Fusion', 'Action'].includes(stage);
    if (stage === 'Observe') return '<p>Candidate alignments appear when the backbone evaluates the observation.</p>';
    if (!step.candidates.length) return '<p>No matching region in the current view. The agent considers neighboring viewpoints.</p>';
    return step.candidates.map((candidate, candidateIndex) => {
      const label = 'Candidate ' + String.fromCharCode(65 + candidateIndex) + ' · ' + candidate.object.label;
      return `<section><h3>${escape(label)}</h3>${score('Backbone Alignment', candidate.initial)}
        ${showExperts && candidate.contextual !== null ? score('Simulated Contextual Evidence', candidate.contextual) : ''}
        ${showExperts && candidate.relational !== null ? score('Relational Evidence', candidate.relational) : ''}
        ${showRefinement ? score('Refined Alignment', candidate.refined) : ''}
        ${showExperts && candidate.evidence.length ? '<p>' + escape(candidate.evidence.join(' · ')) + '</p>' : ''}</section>`;
    }).join('') + (showExperts && step.gate.experts.includes('vlm')
      ? `<h3>Observed Candidate Crops</h3><div class="crop-grid">${step.candidates.map(candidate =>
        `<figure>${candidateCrop(step.viewpoint, step.observation, candidate.object.id)}<figcaption>${escape(candidate.object.attribute ?? candidate.object.label)}</figcaption></figure>`,
      ).join('')}</div>` : '');
  }

  function renderGraph(step: Step) {
    const { nodes, edges, changes } = step.graph;
    if (!nodes.length) return '<p>No relational memory for this decision. Choose a relational reasoning mode and advance until the graph expert is invoked.</p>';
    const location = (id: string) => {
      const slot = graphSlots.get(id) ?? 0;
      return [29 + slot % 6 * 55, 26 + Math.floor(slot / 6) * 52];
    };
    const yMax = 40 + Math.max(...nodes.map(node => location(node.id)[1]));
    const edgeSvg = edges.map(edge => {
      const [x1, y1] = location(edge.from);
      const [x2, y2] = location(edge.to);
      const active = [edge.from, edge.to].includes(selectedNode);
      return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${active ? 'var(--blue)' : 'var(--rule)'}"/>`;
    }).join('');
    const nodeSvg = nodes.map(node => {
      const [x, y] = location(node.id);
      return `<circle cx="${x}" cy="${y}" r="13" fill="var(--surface)" stroke="var(--blue)"/><text x="${x}" y="${y + 4}" fill="var(--ink)" text-anchor="middle" font-size="11">${(graphSlots.get(node.id) ?? 0) + 1}</text>`;
    }).join('');
    const selected = nodes.find(node => node.id === selectedNode);
    const byId = (id: string) => nodes.find(node => node.id === id)?.object.label ?? id;
    const matches = selected ? edges.filter(edge => [edge.from, edge.to].includes(selected.id)) : [];
    return `<svg class="graph-svg" viewBox="0 0 335 ${yMax}" aria-hidden="true">${edgeSvg}${nodeSvg}</svg>
      <div aria-label="Observed Objects">${nodes.map(node => `<button class="graph-node" type="button" data-node="${escape(node.id)}" aria-pressed="${node.id === selectedNode}">${(graphSlots.get(node.id) ?? 0) + 1} ${escape(node.object.label)}</button>`).join('')}</div>
      ${selected ? `<p><strong>${escape(selected.object.label)}</strong> · confidence ${percent(selected.confidence)} · observed ${selected.age} step(s) ago</p>
      <ul>${matches.map(edge => `<li>${escape(byId(edge.from))} ${edge.relation.replaceAll('_', ' ')} ${escape(byId(edge.to))} · ${percent(edge.confidence)}</li>`).join('')}</ul>` : '<p>Select a node to inspect its stored evidence and relations.</p>'}
      <p>Inserted ${changes.inserted.length} · Updated ${changes.updated.length} · Evicted ${changes.evicted.length} · Pruned ${changes.pruned.length}</p>`;
  }

  function renderBudget(step: Step, stage: Stage) {
    const uncertainty = step.uncertainty;
    const history = episode.steps.slice(0, index + 1);
    const points = history.map((entry, i) => `${10 + i * 300 / Math.max(1, episode.steps.length - 1)},${70 - entry.uncertainty.ema * 60}`).join(' ');
    const threshold = 70 - uncertainty.threshold * 60;
    const gated = ['Gate', 'Experts', 'Fusion', 'Action'].includes(stage);
    return `<h3>Grounding Uncertainty</h3>
      ${score('Smoothed Uncertainty', uncertainty.ema)}
      ${score('Trigger Threshold', uncertainty.threshold)}
      <svg class="graph-svg" viewBox="0 0 320 80" role="img" aria-label="Uncertainty history and threshold">
        <path d="M10 ${threshold}H310" stroke="var(--muted)" stroke-dasharray="4 4"/>
        <polyline points="${points}" fill="none" stroke="var(--blue)" stroke-width="2"/>
      </svg>
      <p>Entropy ${uncertainty.entropy.toFixed(2)} nats · Signed top-two margin ${uncertainty.margin.toFixed(2)} · Fused score ${uncertainty.raw.toFixed(2)}</p>
      <h3>Compute Ledger</h3><p>${step.remaining} of ${episode.config.budget} units remaining · ${step.spent} units spent.</p>
      <p>The backbone spends 4 units per decision and continues after the expert quota closes.</p>
      <p>Cooldown ${uncertainty.cooldown} step(s) · ${uncertainty.active ? 'Uncertainty latch active' : 'Uncertainty latch inactive'}.</p>
      ${gated ? `<p>${escape(step.gate.reason)} Expert cost ${step.gate.estimated} of ${step.gate.allowance.toFixed(1)} allowed units.</p>${step.gate.hardBlock ? '<p><strong>Expert calls hard-blocked.</strong> The backbone continues.</p>' : ''}` : ''}`;
  }

  function renderTrace(step: Step, stage: Stage) {
    return `<h3>Action Distribution</h3>${step.actions.map(action => `<section><h3>${escape(action.label)}</h3>${score('Initial', action.initial)}${['Fusion', 'Action'].includes(stage) ? score('Refined', action.refined) : ''}</section>`).join('')}
      <h3>Decision History</h3><ol>${episode.steps.slice(0, index + 1).map((entry, i) =>
        `<li><button type="button" class="trace-button" data-jump="${i}">${escape(entry.viewpoint.label)}${i < index || stage === 'Action' ? ' → ' + escape(entry.selected.label) : ''}</button></li>`,
      ).join('')}</ol>`;
  }

  function renderPanel(step: Step, stage: Stage) {
    const active = panes.find(pane => pane.dataset.pane === panel)!;
    const focused = document.activeElement instanceof HTMLButtonElement && active.contains(document.activeElement) ? document.activeElement.dataset : null;
    active.innerHTML = panel === 'graph' ? (['Experts', 'Fusion', 'Action'].includes(stage) ? renderGraph(step) : '<p>Relational memory is shown after expert evaluation.</p>')
      : panel === 'budget' ? renderBudget(step, stage)
      : panel === 'trace' ? renderTrace(step, stage)
      : renderGrounding(step, stage);
    if (focused?.node) [...active.querySelectorAll<HTMLButtonElement>('[data-node]')].find(button => button.dataset.node === focused.node)?.focus({ preventScroll: true });
    if (focused?.jump) [...active.querySelectorAll<HTMLButtonElement>('[data-jump]')].find(button => button.dataset.jump === focused.jump)?.focus({ preventScroll: true });
  }

  function renderComparison() {
    const settings = config();
    const key = scenarioInput.value + ':' + settings.budget;
    if (comparisonKey === key) return;
    comparisonKey = key;
    comparison.innerHTML = `<div class="comparison-grid">${Object.entries(modes).map(([mode, label]) => {
      const result = runEpisode(scenarioInput.value as Scenario, { ...settings, mode: mode as Mode }).outcome;
      return `<div class="comparison-item"><h3>${label}</h3><p><strong>${result.success ? 'Target Reached' : 'Target Missed'}</strong></p><p>${result.steps} decisions · ${result.distance.toFixed(1)} m</p><p>${result.expertCalls} expert calls · ${percent(result.triggerRate)} triggers</p><p>${result.spent} units used</p></div>`;
    }).join('')}</div>`;
  }

  function render() {
    const step = current();
    const stage = currentStages()[stageIndex];
    const atEnd = finished();
    const candidates = stage === 'Observe' ? [] : step.candidates.map(candidate => candidate.object.id);
    const picked = selectedNode || (stage === 'Action' ? step.groundedId ?? undefined : undefined);
    get('viewpoint').textContent = step.viewpoint.label;
    get('clause').textContent = step.clause;
    get('step').textContent = `${index + 1} / ${episode.steps.length}`;
    get('stage').textContent = stage;
    get('pathway').innerHTML = stages.map(name => `<li${name === stage ? ' aria-current="step"' : ''}>${name}</li>`).join('');
    const messages: Record<Stage, string> = {
      Observe: 'The agent observes the current camera view.',
      Backbone: 'The surrogate aligns the active phrase to candidate regions and scores available actions.',
      Uncertainty: 'Entropy and candidate separation determine whether grounding is ambiguous.',
      Gate: step.gate.reason,
      Experts: step.gate.experts.map(expert => expertLabels[expert]).join(' and ') + ' evaluated observed evidence.',
      Fusion: 'The policy updates candidate alignments and action probabilities.',
      Action: atEnd ? `${step.selected.label}. ${episode.outcome.success ? 'Target reached.' : 'Target missed.'} ${episode.outcome.spent} units used.`
        : [step.gate.experts.length ? step.gate.experts.map(expert => expertLabels[expert]).join(' + ') + '.' : step.gate.reason, 'Action: ' + step.selected.label + '.'].join(' '),
    };
    get('status').textContent = messages[stage];
    const nextMapKey = [index, ...candidates].join(':');
    const nextSceneKey = [nextMapKey, picked].join(':');
    if (nextSceneKey !== sceneKey) {
      agent.innerHTML = agentScene(step.viewpoint, step.observation, candidates, picked);
      if (previousView && previousView !== step.viewpoint.id && !motion.matches) {
        agent.firstElementChild?.animate([{ opacity: .65 }, { opacity: 1 }], { duration: 230, easing: 'ease-out' });
      }
      previousView = step.viewpoint.id;
      sceneKey = nextSceneKey;
    }
    if (nextMapKey !== mapKey) {
      map.innerHTML = floorMap(viewpoints[step.viewpoint.id], step.path, candidates);
      mapKey = nextMapKey;
    }
    renderPanel(step, stage);
    prev.disabled = index === 0 && stageIndex === 0;
    next.disabled = atEnd;
    showPlayback();
  }

  function reset() {
    playing = false;
    stopTimer();
    episode = runEpisode(scenarioInput.value as Scenario, config());
    graphSlots = new Map();
    for (const step of episode.steps) {
      for (const node of step.graph.nodes) if (!graphSlots.has(node.id)) graphSlots.set(node.id, graphSlots.size);
    }
    index = 0;
    stageIndex = 0;
    selectedNode = '';
    previousView = '';
    sceneKey = '';
    mapKey = '';
    get('budget-value').textContent = budgetInput.value + ' units';
    get('instruction').textContent = episode.scenario.instruction;
    renderComparison();
    render();
  }

  // Resets and playback operate on immutable snapshots rather than mutating the policy.
  play.addEventListener('click', () => {
    if (playing) stop();
    else {
      if (finished()) reset();
      playing = true;
      showPlayback();
      schedule();
    }
  });
  for (const [button, direction] of [[prev, -1], [next, 1]] as const) button.addEventListener('click', () => {
    stop();
    if (advance(direction)) render();
  });
  get('reset').addEventListener('click', reset);
  scenarioInput.addEventListener('change', reset);
  modeInput.addEventListener('change', reset);
  budgetInput.addEventListener('input', reset);
  speed.addEventListener('change', schedule);
  detailed.addEventListener('change', () => {
    stop();
    stageIndex = 0;
    render();
  });
  for (const tab of panels) tab.addEventListener('click', () => {
    panel = tab.dataset.panel!;
    for (const button of panels) button.setAttribute('aria-pressed', String(button === tab));
    for (const pane of panes) pane.hidden = pane.dataset.pane !== panel;
    renderPanel(current(), currentStages()[stageIndex]);
  });
  inspector.addEventListener('click', event => {
    const button = (event.target as Element).closest<HTMLButtonElement>('button');
    if (button?.dataset.node) {
      selectedNode = button.dataset.node;
      render();
    } else if (button?.dataset.jump !== undefined) {
      stop();
      index = Number(button.dataset.jump);
      stageIndex = currentStages().length - 1;
      selectedNode = '';
      render();
    }
  });
  const observer = new IntersectionObserver(([entry]) => {
    inView = entry.isIntersecting;
    schedule();
  });
  observer.observe(root.querySelector('.lab-grid')!);
  document.addEventListener('visibilitychange', schedule);
  window.addEventListener('pagehide', stopTimer);
  window.addEventListener('pageshow', schedule);
  reset();
  get('lab-fallback').hidden = true;
  get('lab-content').hidden = false;
}
