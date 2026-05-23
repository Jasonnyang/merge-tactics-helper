// =========================================================================
// Merge Tactics Team Finder — client-side logic
// =========================================================================

// --- core search ---------------------------------------------------------

function* combinations(arr, k) {
  const n = arr.length;
  if (k > n || k < 0) return;
  if (k === 0) { yield []; return; }
  const idx = Array.from({ length: k }, (_, i) => i);
  while (true) {
    yield idx.map(i => arr[i]);
    let i = k - 1;
    while (i >= 0 && idx[i] === n - k + i) i--;
    if (i < 0) return;
    idx[i]++;
    for (let j = i + 1; j < k; j++) idx[j] = idx[j - 1] + 1;
  }
}

function countTraits(team) {
  const c = new Map();
  for (const name of team) {
    for (const tr of TROOPS[name]) c.set(tr, (c.get(tr) || 0) + 1);
  }
  return c;
}

function hasExcludedTrait(traits) {
  for (const t of traits) if (EXCLUDED_TRAITS.has(t)) return true;
  return false;
}

function perfectSixTeams({ required = [], excluded = [] } = {}) {
  const req = new Set(required);
  const exclTroops = new Set(excluded);
  const pool = TROOP_NAMES.filter(n => !exclTroops.has(n));
  const out = [];
  for (const team of combinations(pool, 6)) {
    let ok = true;
    for (const r of req) if (!team.includes(r)) { ok = false; break; }
    if (!ok) continue;
    const c = countTraits(team);
    if (c.size !== 6) continue;
    let allTwo = true;
    for (const v of c.values()) if (v !== 2) { allTwo = false; break; }
    if (!allTwo) continue;
    if (hasExcludedTrait(c.keys())) continue;
    out.push({ team, traits: [...c.keys()].sort() });
  }
  return out;
}

function perfectSevenTeams(a, b, { required = [], excluded = [] } = {}) {
  const req = new Set(required);
  const exclTroops = new Set(excluded);
  const pool = TROOP_NAMES.filter(n => !exclTroops.has(n));
  const out = [];
  for (const team of combinations(pool, 6)) {
    let ok = true;
    for (const r of req) if (!team.includes(r)) { ok = false; break; }
    if (!ok) continue;
    const c = countTraits(team);
    c.set(a, (c.get(a) || 0) + 1);
    c.set(b, (c.get(b) || 0) + 1);
    if (c.size !== 7) continue;
    let allTwo = true;
    for (const v of c.values()) if (v !== 2) { allTwo = false; break; }
    if (!allTwo) continue;
    if (hasExcludedTrait(c.keys())) continue;
    out.push({ team, traits: [...c.keys()].sort() });
  }
  return out;
}

function perfectSixCovering(a, b, opts) {
  return perfectSixTeams(opts).filter(t => t.traits.includes(a) && t.traits.includes(b));
}

function existingTroopWithTraits(a, b) {
  const set = new Set([a, b]);
  for (const [name, traits] of Object.entries(TROOPS)) {
    if (traits.length === 2 && traits.every(t => set.has(t))) return name;
  }
  return null;
}

// --- rendering helpers ---------------------------------------------------

const $ = sel => document.querySelector(sel);
const $$ = sel => Array.from(document.querySelectorAll(sel));

function traitBadge(t) {
  const color = TRAIT_COLORS[t] || "#888";
  return `<span class="trait-badge" style="--c:${color}">${t}</span>`;
}

function troopChip(name) {
  const traits = TROOPS[name];
  return `<span class="troop-chip">
    <span class="troop-name">${name}</span>
    <span class="troop-traits">${traits.map(t =>
      `<span class="mini-dot" style="background:${TRAIT_COLORS[t]}" title="${t}"></span>`
    ).join('')}</span>
  </span>`;
}

function groupByTraits(teams) {
  const groups = new Map();
  for (const { team, traits } of teams) {
    const key = traits.join('|');
    if (!groups.has(key)) groups.set(key, { traits, teams: [] });
    groups.get(key).teams.push(team);
  }
  return [...groups.values()].sort((x, y) =>
    x.traits.join().localeCompare(y.traits.join())
  );
}

function renderTeams(teams, container, hiddenPicks = []) {
  const hide = new Set(hiddenPicks);
  if (teams.length === 0) {
    container.innerHTML = `<div class="empty">No teams match these filters.</div>`;
    return;
  }
  const groups = groupByTraits(teams);
  container.innerHTML = `
    <div class="summary">${teams.length} team${teams.length !== 1 ? 's' : ''} across ${groups.length} trait-set${groups.length !== 1 ? 's' : ''}</div>
    ${groups.map(g => `
      <div class="team-group">
        <div class="trait-row">
          ${g.traits.map(traitBadge).join('')}
          ${g.teams.length > 1 ? `<span class="roster-count">${g.teams.length} rosters</span>` : ''}
        </div>
        <div class="rosters">
          ${g.teams.map(team => `
            <div class="roster">
              ${team.filter(n => !hide.has(n)).map(troopChip).join('')}
            </div>
          `).join('')}
        </div>
      </div>
    `).join('')}
  `;
}

// --- picker UI -----------------------------------------------------------
//
// Each picker has a "required" set and an "excluded" set. The picker shows
// every troop as a tri-state card: neutral → required → excluded → neutral.

const pickerState = {
  lookup:  { required: new Set(), excluded: new Set() },
  seventh: { required: new Set(), excluded: new Set() },
};

function buildPicker(rootEl, tabKey, onChange, opts = {}) {
  const { maxRequired = Infinity } = opts;
  const state = pickerState[tabKey];

  rootEl.innerHTML = TROOP_NAMES.map(name => {
    const traits = TROOPS[name];
    const isGoblinTroop = traits.some(t => EXCLUDED_TRAITS.has(t));
    return `
      <button type="button" class="troop-card" data-name="${name}" ${isGoblinTroop ? 'data-locked' : ''}>
        <div class="troop-card-name">${name}</div>
        <div class="troop-card-traits">
          ${traits.map(t => `<span class="trait-badge" style="--c:${TRAIT_COLORS[t]}">${t}</span>`).join('')}
        </div>
      </button>
    `;
  }).join('');

  function refresh() {
    rootEl.querySelectorAll('.troop-card').forEach(card => {
      const name = card.dataset.name;
      card.classList.toggle('is-required', state.required.has(name));
      card.classList.toggle('is-excluded', state.excluded.has(name));
    });
  }

  rootEl.addEventListener('click', (e) => {
    const card = e.target.closest('.troop-card');
    if (!card) return;
    const name = card.dataset.name;
    const isLocked = card.dataset.locked !== undefined;

    if (state.required.has(name)) {
      // required -> excluded
      state.required.delete(name);
      state.excluded.add(name);
    } else if (state.excluded.has(name)) {
      // excluded -> neutral
      state.excluded.delete(name);
    } else {
      // neutral -> required (unless locked, then jump to excluded; or if full, also excluded)
      if (isLocked || state.required.size >= maxRequired) {
        state.excluded.add(name);
      } else {
        state.required.add(name);
      }
    }
    refresh();
    onChange();
  });

  refresh();
}

function clearPicker(tabKey, onChange) {
  pickerState[tabKey].required.clear();
  pickerState[tabKey].excluded.clear();
  // refresh visuals
  document.querySelectorAll(`#${tabKey}-picker .troop-card`).forEach(c => {
    c.classList.remove('is-required', 'is-excluded');
  });
  onChange();
}

// --- tabs ----------------------------------------------------------------

function setupTabs() {
  $$('.tab').forEach(btn => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.tab;
      $$('.tab').forEach(b => b.classList.toggle('active', b === btn));
      $$('.tab-panel').forEach(p => p.classList.toggle('active', p.id === key));
    });
  });
}

// --- LOOKUP tab ----------------------------------------------------------

function setupLookup() {
  const picker = $('#lookup-picker');
  const status = $('#lookup-status');
  const results = $('#lookup-results');

  const update = () => {
    const { required, excluded } = pickerState.lookup;
    const req = [...required];
    const exc = [...excluded];
    status.innerHTML = `
      <span>${req.length === 0 ? 'No troops required' : `Required: ${req.join(', ')}`}</span>
      ${exc.length > 0 ? `<span class="status-excluded">Excluded: ${exc.join(', ')}</span>` : ''}
    `;
    const teams = perfectSixTeams({ required: req, excluded: exc });
    renderTeams(teams, results, req);
  };

  buildPicker(picker, 'lookup', update, { maxRequired: 2 });
  $('#lookup-clear').addEventListener('click', () => clearPicker('lookup', update));
  update();
}

// --- SEVENTH tab ---------------------------------------------------------

function setupSeventh() {
  const picker = $('#seventh-picker');
  const aSel = $('#seventh-a');
  const bSel = $('#seventh-b');
  const status = $('#seventh-status');
  const results = $('#seventh-results');

  // Populate trait dropdowns (exclude Goblin)
  const choices = ALL_TRAITS.filter(t => !EXCLUDED_TRAITS.has(t));
  aSel.innerHTML = choices.map(t => `<option value="${t}">${t}</option>`).join('');
  bSel.innerHTML = choices.map(t => `<option value="${t}">${t}</option>`).join('');
  aSel.value = "Marksman";
  bSel.value = "Superstar";

  const update = () => {
    const a = aSel.value;
    const b = bSel.value;
    const { required, excluded } = pickerState.seventh;
    const req = [...required];
    const exc = [...excluded];

    let statusBits = [`<span class="bonus-troop">7th troop: ${traitBadge(a)} + ${traitBadge(b)}</span>`];
    if (req.length) statusBits.push(`<span>Required: ${req.join(', ')}</span>`);
    if (exc.length) statusBits.push(`<span class="status-excluded">Excluded: ${exc.join(', ')}</span>`);
    status.innerHTML = statusBits.join('');

    if (a === b) {
      results.innerHTML = `<div class="empty">The two traits must be different — a troop has two distinct traits.</div>`;
      return;
    }

    const teams = perfectSevenTeams(a, b, { required: req, excluded: exc });
    if (teams.length > 0) {
      results.innerHTML = `<div class="result-mode">Perfect 7-trait teams</div>`;
      const wrap = document.createElement('div');
      renderTeams(teams, wrap, req);
      results.appendChild(wrap);
      return;
    }

    // No 7-trait teams. Show explanation + fallback.
    const dup = existingTroopWithTraits(a, b);
    const reason = dup
      ? `<strong>${a} + ${b}</strong> matches existing troop <strong>${dup}</strong>. Empirically every such pair has no 7-trait perfect team.`
      : `No 7-cycle in the trait graph connects <strong>${a}</strong> and <strong>${b}</strong> through 5 other distinct traits.`;

    const fallback = perfectSixCovering(a, b, { required: req, excluded: exc });

    if (fallback.length > 0) {
      results.innerHTML = `
        <div class="result-mode warn">No perfect 7-trait team. Showing 6-trait fallback.</div>
        <p class="reason">${reason}</p>
        <p class="fallback-explainer">These 6-troop perfect teams already activate both <strong>${a}</strong> and <strong>${b}</strong>. Adding your 7th troop pushes those two traits from 2-stack to 3-stack.</p>
      `;
      const wrap = document.createElement('div');
      renderTeams(fallback, wrap, req);
      results.appendChild(wrap);
      return;
    }

    // Even fallback empty.
    const relaxed = perfectSixTeams({ required: req, excluded: exc });
    const coversA = relaxed.filter(t => t.traits.includes(a)).length;
    const coversB = relaxed.filter(t => t.traits.includes(b)).length;
    results.innerHTML = `
      <div class="result-mode error">No perfect team available for this pair.</div>
      <p class="reason">${reason}</p>
      <p class="reason">No 6-troop perfect team activates both ${a} and ${b}.
      6-teams covering only ${a}: ${coversA}. Covering only ${b}: ${coversB}.
      Total matching 6-trait teams: ${relaxed.length}.</p>
    `;
  };

  buildPicker(picker, 'seventh', update, { maxRequired: 2 });
  aSel.addEventListener('change', update);
  bSel.addEventListener('change', update);
  $('#seventh-clear').addEventListener('click', () => clearPicker('seventh', update));
  update();
}

// --- ALL tab -------------------------------------------------------------

function setupAll() {
  const teams = perfectSixTeams();
  renderTeams(teams, $('#all-results'));
}

// --- SWEEP tab -----------------------------------------------------------

function setupSweep() {
  const container = $('#sweep-results');
  const tableRows = [];
  const choices = ALL_TRAITS.filter(t => !EXCLUDED_TRAITS.has(t));

  for (let i = 0; i < choices.length; i++) {
    for (let j = i + 1; j < choices.length; j++) {
      const a = choices[i], b = choices[j];
      const n = perfectSevenTeams(a, b).length;
      tableRows.push({ a, b, n });
    }
  }
  tableRows.sort((x, y) => y.n - x.n);

  const withSol = tableRows.filter(r => r.n > 0);
  const noSol = tableRows.filter(r => r.n === 0);

  container.innerHTML = `
    <div class="summary">
      ${withSol.length} pairs with valid 7-trait teams, ${noSol.length} without.
    </div>
    <h3>Pairs with solutions</h3>
    <div class="sweep-table">
      ${withSol.map(r => `
        <div class="sweep-row">
          ${traitBadge(r.a)} ${traitBadge(r.b)}
          <span class="sweep-count">${r.n}</span>
        </div>
      `).join('')}
    </div>
    <h3>Pairs with no valid 7-trait team</h3>
    <p class="reason">Adding the 7th troop with these traits will fall back to a 6-trait perfect team (where it pushes those two traits to 3-stack).</p>
    <div class="sweep-table">
      ${noSol.map(r => {
        const dup = existingTroopWithTraits(r.a, r.b);
        return `
          <div class="sweep-row">
            ${traitBadge(r.a)} ${traitBadge(r.b)}
            ${dup ? `<span class="dup-note">= ${dup}</span>` : `<span class="dup-note">graph-impossible</span>`}
          </div>
        `;
      }).join('')}
    </div>
  `;
}

// --- ROSTER tab ---------------------------------------------------------

function setupRoster() {
  const c = $('#roster-results');
  c.innerHTML = `
    <div class="roster-grid">
      ${TROOP_NAMES.map(name => {
        const traits = TROOPS[name];
        const locked = traits.some(t => EXCLUDED_TRAITS.has(t));
        return `
          <div class="troop-card ${locked ? 'is-excluded' : ''}">
            <div class="troop-card-name">${name}</div>
            <div class="troop-card-traits">
              ${traits.map(t => `<span class="trait-badge" style="--c:${TRAIT_COLORS[t]}">${t}</span>`).join('')}
            </div>
            ${locked ? '<div class="locked-label">filtered (Goblin)</div>' : ''}
          </div>
        `;
      }).join('')}
    </div>
  `;
}

// --- init ----------------------------------------------------------------

document.addEventListener('DOMContentLoaded', () => {
  setupTabs();
  setupLookup();
  setupSeventh();
  setupAll();
  setupSweep();
  setupRoster();
});
