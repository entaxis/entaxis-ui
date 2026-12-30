if (app.app !== policy.app || app.placement !== policy.placement ||
    app.transport.credentials !== 'include' || (app.transport.base || '') !== policy.transport.base ||
    app.transport.signed_out !== policy.transport.signed_out) {
  throw new Error('Application and transport disagree. Reload the page.');
}
const signedOut = app.screens.find(s => s.id === policy.transport.signed_out);
if (!signedOut) throw new Error('Missing signed-out screen');
const routes = new Map(policy.routes.map(route => [route.name, route]));
const empty = {steps: [], state: {}, measures: {}, answers: []};
const check = policy.session;
let identity = null;
let viewer = null;
let channel;
let gone = false;
let opening = policy.opening;
let active = false;
let pending = null;

function leave() {
  gone = true;
  identity = viewer = null;
  channel?.close();
  S.steps = [];
  S.records = [];
  S.sent = 0;
  S.picks = {};
  S.open = {};
  S.drafts = {};
  S.made = 0;
  S.last = null;
  log.length = 0;
  window.appSession = empty;
  window.appProblems = [];
  status.textContent = '';
  delete root.dataset.unavailable;
  root.replaceChildren();
  // A query may expire after the renderer selected a screen for this draw.
  // Convert that selection too, before handing control back to the renderer.
  for (const screen of app.screens) Object.assign(screen, signedOut);
  app.screens = [signedOut];
  app.navigation = [];
}

function failure(name, reason) {
  return {do: name, accepted: false, refused: {refused: reason}};
}

function address(route, input) {
  const used = new Set(route.body);
  const parts = route.path.split('/').map(segment => {
    if (!segment.startsWith('{')) return segment;
    const key = segment.slice(1, -1);
    const value = input[key];
    if (!Object.hasOwn(input, key) ||
        !(typeof value === 'string' || Number.isFinite(value)) ||
        !String(value).trim() || ['.', '..'].includes(String(value)) ||
        /[\\/%?#\u0000-\u001f\u007f]/.test(String(value))) {
      throw new Error('Invalid path input');
    }
    used.add(key);
    return encodeURIComponent(value);
  });
  if (Object.keys(input).some(k => !used.has(k))) throw new Error('Unexpected input');
  if (parts[1] === '.entaxis') throw new Error('Reserved endpoint');
  return policy.transport.base + parts.join('/');
}

async function request(name, input, method) {
  const route = routes.get(name);
  if (!route || route.method !== method) return failure(name, 'unsupported binding');
  let url;
  try {
    url = address(route, input);
  } catch {
    return failure(name, 'invalid request inputs');
  }
  const options = {
    method, credentials: 'include', cache: 'no-store', redirect: 'error',
    signal: AbortSignal.timeout(30000)
  };
  if (method === 'POST') {
    options.headers = {'content-type': 'application/json'};
    const body = Object.fromEntries(route.body
      .filter(k => Object.hasOwn(input, k)).map(k => [k, input[k]]));
    if (check.precondition && name !== policy.opening) {
      if (!identity || !route.body.includes(check.precondition) ||
          Object.hasOwn(input, check.precondition)) return failure(name, 'invalid request inputs');
      // Compare the identity used to display the form. Only the server authenticates.
      const values = JSON.parse(identity);
      body[check.precondition] = Object.fromEntries(check.identity.map((k, i) => [k, values[i]]));
    }
    options.body = JSON.stringify(body);
  }
  let response;
  try {
    response = await fetch(url, options);
  } catch {
    return failure(name, method === 'POST' ? 'outcome unknown, refresh before retrying' : 'query unavailable');
  }
  if (response.status === 401 || (check.precondition && response.status === 412)) {
    leave();
    return failure(name, 'signed out');
  }
  let value;
  try {
    const raw = await response.text();
    // Fail closed if an unquoted JSON integer exceeds JS exact safe integer bounds (e.g. 9007199254740993).
    const stripped = raw.replace(/"(?:\\.|[^"\\])*"/g, '""');
    for (const m of stripped.matchAll(/(?<![\d.eE+-])-?\d+(?![.\deE])/g)) {
      const tok = m[0];
      if (tok.length >= 16) {
        const bi = BigInt(tok);
        if (bi < BigInt(Number.MIN_SAFE_INTEGER) || bi > BigInt(Number.MAX_SAFE_INTEGER)) {
          return failure(name, 'unsafe integer in reply');
        }
      }
    }
    value = JSON.parse(raw);
  } catch {
    return failure(name, response.ok ? 'invalid JSON reply' : 'HTTP ' + response.status);
  }
  if (!response.ok) {
    // Only a short reason code is displayable. Error details may contain request data.
    const reason = value && value.reason;
    const code = typeof reason === 'string' && /^[a-z][a-z0-9-]{0,62}$/.test(reason);
    return failure(name, code ? reason : 'HTTP ' + response.status);
  }
  // Compare the identity used to authorize this answer, before any renderer sees it.
  if (method === 'GET' && check.readback && name !== check.read) {
    const proof = value?.[check.readback];
    if (!identity || !proof || Object.keys(proof).length !== check.identity.length ||
        JSON.stringify(check.identity.map(k => proof[k])) !== identity) {
      leave();
      return failure(name, 'signed out');
    }
    delete value[check.readback];
  }
  return {do: name, accepted: true, answer: value};
}

// The gateway supplies the credential afresh on each request. Check the same fixed
// query before a write, even if a different tab changed users without a 401.
async function verify() {
  if (!check.read) return true;
  const current = await request(check.read, check.input, 'GET');
  if (gone) return false;
  const values = check.identity.map(k => current.answer?.[k]);
  const key = JSON.stringify(values);
  if (!current.accepted || !values.every(v => typeof v === 'string' && v.trim()) ||
      (identity !== null && identity !== key)) {
    leave();
    return false;
  }
  identity = key;
  viewer = current;
  return true;
}

if (check.read) {
  let generation = 0;
  const conceal = () => {
    generation++;
    root.inert = true;
    root.style.visibility = status.style.visibility = 'hidden';
  };
  const resume = async () => {
    if (document.hidden) return;
    conceal();
    const id = generation;
    if (!gone && identity !== null && !await verify()) redraw();
    if (id === generation) {
      root.inert = false;
      root.style.visibility = status.style.visibility = '';
    }
  };
  window.addEventListener('pagehide', conceal);
  window.addEventListener('pageshow', event => { if (event.persisted) resume(); });
  window.addEventListener('focus', resume);
  document.addEventListener('visibilitychange', () => document.hidden ? conceal() : resume());
  if (check.logout && 'BroadcastChannel' in window) {
    channel = new BroadcastChannel('entaxis-ui:logout:' + policy.app);
    channel.onmessage = () => { leave(); redraw(); };
  }
}

// Refresh preserves only dirty fields keyed strictly by (screen, element, row, field) —
// NEVER by DOM ordinal — so reordered or removed rows can never cross-contaminate drafts.
async function refreshScreen() {
  const screen = document.body.dataset.screen;
  const controls = () => Array.from(root.querySelectorAll('input[name], select[name]'));
  const keyOf = field => {
    const sc = field.dataset.screen || screen || '';
    const elId = field.dataset.element || '';
    const rowId = field.dataset.row ?? '';
    const fname = field.dataset.field || field.name || '';
    if (!elId || !fname) return null;
    return JSON.stringify([sc, elId, rowId, fname]);
  };
  const before = controls();
  const counts = new Map();
  for (const f of before) {
    const k = keyOf(f);
    if (k) counts.set(k, (counts.get(k) || 0) + 1);
  }
  const saved = new Map();
  for (const f of before) {
    const k = keyOf(f);
    if (!k || counts.get(k) !== 1) continue;
    // For keyed/prefilled rows managed by S.drafts, only preserve explicitly dirty fields.
    const isRowScoped = (f.dataset.row ?? '') !== '';
    if (isRowScoped && f.dataset.dirty !== 'true') continue;
    saved.set(k, {type: f.type, value: f.value, checked: f.checked, dirty: f.dataset.dirty === 'true'});
  }
  await draw();
  if (gone || screen !== document.body.dataset.screen) return;
  const after = controls();
  const afterCounts = new Map();
  for (const f of after) {
    const k = keyOf(f);
    if (k) afterCounts.set(k, (afterCounts.get(k) || 0) + 1);
  }
  for (const field of after) {
    const k = keyOf(field);
    if (!k || afterCounts.get(k) !== 1) continue;
    const prev = saved.get(k);
    if (!prev) continue;
    if (field.type === 'checkbox') field.checked = prev.checked;
    else if (!field.options || Array.from(field.options).some(o => o.value === prev.value)) {
      field.value = prev.value;
    }
    if (prev.dirty) field.dataset.dirty = 'true';
  }
}

// Calls are serialized by the renderer. Keep an in-flight button from being
// queued twice. An explicit refresh asks for the screen without replaying a step.
root.addEventListener('click', event => {
  const link = event.target.closest('a');
  if (check.logout && link && link.dataset.element === check.logout &&
      link.origin === location.origin && !gone) {
    channel?.postMessage('logout');
    leave();
    redraw();
    return;
  }
  const refresh = policy.refresh && link && link.dataset.element === policy.refresh &&
    link.origin === location.origin && link.pathname === location.pathname &&
    link.hash === location.hash;
  const command = event.target.closest('button[data-element]');
  if ((command || refresh || event.target.closest('nav a')) &&
      (active || root.inert || S.steps.length > S.sent || (command && gone))) {
    event.preventDefault();
    event.stopImmediatePropagation();
  } else if (refresh && !gone && !event.ctrlKey && !event.metaKey &&
             !event.shiftKey && !event.altKey) {
    event.preventDefault();
    refreshScreen().catch(() => { status.textContent = 'Could not refresh'; });
  }
}, true);

session = async asks => {
  if (gone) return empty;
  active = true;
  try {
    if (opening) {
      const name = opening;
      opening = '';
      const opened = await request(name, {}, 'POST');
      if (gone) return empty;
      if (!opened.accepted) pending = opened;
    }
    if (pending) return {error: pending.do + ': ' + pending.refused.refused};
    if (!asks.length) {
      // Keep a refusal on the draw that submitted it. A later refresh or a
      // different screen must not display a stale reason for a new request.
      S.records = [];
      delete root.dataset.unavailable;
      while (S.sent < S.steps.length) {
        // Consume before issuing the request. A lost response never retries a write.
        const step = S.steps[S.sent++];
        if (!await verify()) return empty;
        const record = (step.then || []).length
          ? failure(step.do, 'unsupported chained operation')
          : await request(step.do, step.input, 'POST');
        if (gone) return empty;
        S.records.push({records: [record]});
      }
      if (!await verify()) return empty;
    }
    const answers = [];
    const unique = new Map();
    for (const ask of asks) {
      if (check.read && ask.do === check.read) {
        answers.push(viewer);
        continue;
      }
      const key = JSON.stringify([ask.do, ask.input]);
      if (!unique.has(key)) unique.set(key, await request(ask.do, ask.input, 'GET'));
      if (gone) return empty;
      answers.push(unique.get(key));
    }
    if (check.precondition && !check.readback && unique.size && !await verify()) return empty;
    const denied = answers.filter(a => !a.accepted);
    const steps = S.records.slice();
    if (denied.length) {
      root.dataset.unavailable = [...new Set(denied.map(a => a.do).filter(name => routes.has(name)))].join(' ');
      const last = steps[steps.length - 1];
      const refused = last ? last.records.filter(r => !r.accepted) : [];
      const notices = last?.records.some(r => r.accepted)
        ? denied.map(a => failure(a.do, 'Update accepted. Could not read ' + a.do + ' (' + a.refused.refused + ').'))
        : denied;
      steps.push({records: refused.concat(notices)});
    }
    return {steps, state: {}, measures: {}, answers};
  } finally {
    active = false;
  }
};