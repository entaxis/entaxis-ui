/// Browser projection for checked interactive surfaces.
package entaxis-ui-surface-web;
use entaxis-ui-surface;

/// An application supplies only its registered bindings and field accessor. The result is a tree of
/// control descriptors. Rendering and state changes remain with their declared owners.
fn surface_module() -> String {
    "export function surfaceProjection(view,bind,field){\n  const locals=Object.create(null);\
        \n  function term(index,env=locals){\n    const \
        {op,symbol:s,args,keys,value}=view.terms[index];\n    const at=i=>term(args[i],env);\
        \n    switch(op){\n      case \"literal\":return value;\n      case \"missing\":return \
        undefined;\n      case \"reference\":return env[s];\n      case \"field\":return \
        field(at(0),s);\n      case \"slot\":return arg=>term(args[0],s?{...env,[s]:arg}:env);\
        \n      case \"list\":return args.map((_,i)=>at(i));\n      case \"if\":return \
        at(0)?at(1):at(2);\n      case \"not\":return !at(0);\n      case \"different\":return \
        at(0)!==at(1);\n      case \"fallback\":return at(0)??at(1);\n      case \"or\":return \
        at(0)||at(1);\n      case \"binding\":return bind(s,args.map((_,i)=>at(i)));\n      case \
        \"record\":case \"control\":{\n        const props={};\n        keys.forEach((name,i)=>\
        {\n          const input=at(i);\n          const \
        entries=name?[[name,input]]:Object.entries(input??{});\n          for(const [key,item] \
        of entries){\n            if([\"__proto__\",\"prototype\",\"constructor\"].includes(key\
        ))throw Error(\"Unsafe surface property\");\n            props[key]=item;\n          }\
        \n        });\n        if(op===\"record\")return props;\n        const \
        children=args.slice(keys.length).map(x=>term(x,env));\n        return \
        {kind:s,props,children};\n      }\n      default:throw Error(\"Unsupported surface \
        expression \"+op);\n    }\n  }\n  for(const b of view.bindings){\n    const \
        result=term(b.source);\n    b.names.forEach((name,i)=>locals[name]=b.names.length>1?res\
        ult[i]:result);\n  }\n  return term(view.root);\n}"
}

/// Web bindings for public field policies. The host can report invalid drafts before any write.
fn input_module() -> String {
    "\nexport function normalizedInput(rule,raw) {\n  const value=raw.trim()\n  if (!value) \
        return rule.required ? null : ''\n  if ([...value].length>rule.max || rule.pattern && \
        new RegExp(rule.pattern,'u').exec(value)?.[0]!==value) return null\n  return \
        (rule.prefix??'')+(rule.remove ? value.replace(new RegExp(rule.remove,'gu'),'') : \
        value)\n}\nexport function bindInput(input,rule) {\n  if (rule.required) \
        input.setAttribute('aria-required','true')\n  if (rule.example) \
        input.placeholder=rule.example\n  if (rule.mode) input.inputMode=rule.mode\n  if \
        (rule.mode==='tel') input.type='tel'\n  if (rule.component) \
        input.dataset.component=rule.component\n}\n"
        + requirement_module()
}

/// Web form controls consume the same required flags as other targets.
fn requirement_module() -> String {
    join_with(
        [
            "// Restore values without promoting a stale selection to a valid required option.",
            "export function bindChoice(input, offered, {required, placeholder, read, change}) {",
            "  const values = new Map()",
            "  const labels = new Map()",
            "  const ambiguous = new Set()",
            "  function selected() {",
            "    const current = read()",
            "    if (!required) return [current].flat().filter(v => v != null).map(String)",
            "    const key = String(current)",
            "    return values.has(key) && values.get(key) === current ? [key] : []",
            "  }",
            "  for (const {value, label, disabled} of offered) {",
            "    if (required && (disabled || !(typeof value === 'boolean' || \
                Number.isFinite(value)",
            "        || typeof value === 'string' && value.trim()))) continue",
            "    const key = String(value)",
            "    if (values.has(key)) {",
            "      if (required && values.get(key) !== value) ambiguous.add(key)",
            "      continue",
            "    }",
            "    values.set(key, value)",
            "    labels.set(key, label ?? key)",
            "  }",
            "  for (const key of ambiguous) values.delete(key)",
            "  if (!required) for (const key of selected()) {",
            "    if (!values.has(key)) values.set(key, key)",
            "  }",
            "  input.replaceChildren()",
            "  const Option = input.ownerDocument.defaultView.Option",
            "  if (!input.multiple) input.append(new Option(placeholder ?? 'Select…', ''))",
            "  for (const key of values.keys()) input.append(new Option(labels.get(key) ?? key, \
                key))",
            "  function restore() {",
            "    const keys = selected()",
            "    for (const option of input.options) option.selected = \
                keys.includes(option.value)",
            "    if (!input.multiple && !values.has(keys[0])) input.selectedIndex = 0",
            "  }",
            "  restore()",
            "  input.onchange = () => {",
            "    const picked = [...input.selectedOptions].map(o => values.get(o.value))",
            "    change(input.multiple ? picked : picked[0] ?? null, restore)",
            "  }",
            "  return values.size > 0",
            "}",
            "",
            "// A disabled select would silently bypass constraint validation.",
            "let requirementId = 0",
            "const unbindRequirement = new WeakMap()",
            "export function bindRequirement(input, field, {optionsReady, note} = {}) {",
            "  unbindRequirement.get(input)?.()",
            "  unbindRequirement.delete(input)",
            "  if (!field.required || input.type === 'checkbox' || input.multiple) return",
            "  const previous = input.required",
            "  const clear = []",
            "  unbindRequirement.set(input, () => {",
            "    input.required = previous",
            "    for (const reset of clear) reset()",
            "  })",
            "  input.required = true",
            "  if (input.tagName === 'SELECT' && optionsReady === false) {",
            "    const problem = 'No options are available. Refresh and try again.'",
            "    const invalid = input.getAttribute('aria-invalid')",
            "    function restore(name, value) {",
            "      if (value == null) input.removeAttribute(name)",
            "      else input.setAttribute(name, value)",
            "    }",
            "    clear.push(() => {",
            "      if (input.validationMessage === problem) input.setCustomValidity('')",
            "      if (input.getAttribute('aria-invalid') === 'true') restore('aria-invalid', \
                invalid)",
            "    })",
            "    input.setCustomValidity(problem)",
            "    input.setAttribute('aria-invalid', 'true')",
            "    if (note) {",
            "      note.id ||= input.id ? input.id + '-options' : 'ui-options-' + ++requirementId",
            "      const prior = input.getAttribute('aria-describedby')",
            "      const before = note.textContent",
            "      note.textContent = problem",
            "      const ids = new Set((prior ?? '').split(/\\s+/).filter(Boolean))",
            "      if (!ids.has(note.id)) {",
            "        ids.add(note.id)",
            "        input.setAttribute('aria-describedby', [...ids].join(' '))",
            "        clear.push(() => {",
            "          const links = input.getAttribute('aria-describedby') ?? ''",
            "          restore('aria-describedby', links.split(/\\s+/).filter(id => id && id !== \
                note.id).join(' ') || null)",
            "        })",
            "      }",
            "      clear.push(() => { if (note.textContent === problem) note.textContent = \
                before })",
            "    }",
            "  } else if (['text', 'search', 'tel', 'email', 'url'].includes(input.type)) {",
            "    const message = 'Enter a value.'",
            "    function validate() {",
            "      if (!input.validity.customError || input.validationMessage === message) {",
            "        input.setCustomValidity(input.value && !input.value.trim() ? message : '')",
            "      }",
            "    }",
            "    input.addEventListener('input', validate)",
            "    clear.push(() => {",
            "      input.removeEventListener('input', validate)",
            "      if (input.validationMessage === message) input.setCustomValidity('')",
            "    })",
            "    validate()",
            "  }",
            "}",
        ],
        "\n",
    )
        + "\n"
}

/// Translate layout, keyboard and focus events for the portable panel.
fn drawer_events() -> String {
    join_with(
        [
            "// A stable view instance retains the open groups and the focused item on redraw.",
            "// Changing views starts fresh. The host chooses the breakpoint by showing the \
                trigger.",
            "let navId = 0",
            "const captures = new WeakMap()",
            "export function bindDrawer(root, button, panel, view = root) {",
            "  const doc = root.ownerDocument",
            "  const stop = new doc.defaultView.AbortController()",
            "  const options = {signal:stop.signal}",
            "  let prior = captures.get(view)?.()",
            "  if (!panel.id) {",
            "    if (prior) panel.id = prior.id",
            "    else do { panel.id = 'ui-panel-' + ++navId } while \
                (doc.getElementById(panel.id))",
            "  }",
            "  panel.dataset.uiDrawer = ''",
            "  button.setAttribute('aria-controls', panel.id)",
            "  button.setAttribute('aria-expanded','false')",
            "  const search = panel.querySelector('input[type=search]')",
            "  const first = search ?? panel.querySelector('summary,a[href],button')",
            "  const groups = [...panel.querySelectorAll('details[data-section]')]",
            "  let mode = 'closed', focus",
            "  function apply(event) {",
            "    const next = policy[mode][event]",
            "    const hidePanel = next.mode === 'closed' && focus === 'panel'",
            "    const hideButton = next.mode === 'docked' && focus === 'trigger'",
            "    mode = next.mode",
            "    panel.toggleAttribute('data-ui-open', mode === 'opened')",
            "    button.setAttribute('aria-expanded', String(mode !== 'closed'))",
            "    if (next.focus === 'trigger' || hidePanel) button.focus({preventScroll:true})",
            "    if (next.focus === 'panel' || hideButton) first?.focus()",
            "  }",
            "  const compact = () => button.getClientRects().length > 0",
            "  function layout() {",
            "    if (compact() === (mode === 'docked')) apply(mode === 'docked' ? 'compact' : \
                'dock')",
            "  }",
        ],
        "\n",
    )
}

/// Observe the mounted view and release document listeners when it goes away.
fn drawer_listeners() -> String {
    join_with(
        [
            "  button.addEventListener('click', () => {",
            "    if (!connected) connect()",
            "    layout()",
            "    apply('activate')",
            "  },options)",
            "  const escape = e => {",
            "    if (root.isConnected && e.key === 'Escape' && !e.defaultPrevented && mode === \
                'opened') {",
            "      e.preventDefault()",
            "      apply('escape')",
            "    }",
            "  }",
            "  function track(e) {",
            "    focus = button.contains(e.target) ? 'trigger' : panel.contains(e.target) ? \
                'panel' : null",
            "    if (!focus && mode === 'opened') apply('leave')",
            "  }",
            "  let connected = false",
            "  function connect() {",
            "    connected = true",
            "    doc.addEventListener('keydown',escape,options)",
            "    doc.addEventListener('focusin',track,options)",
            "    doc.addEventListener('pointerdown',track,options)",
            "  }",
            "  const dispose = () => { monitor.disconnect(); stop.abort(); captures.delete(view) \
                }",
        ],
        "\n",
    )
}

/// Preserve selection on a refresh of the same view. A new view carries no prior data.
fn drawer_refresh() -> String {
    join_with(
        [
            "  captures.set(view, () => {",
            "    if (!connected && prior) { dispose(); return prior }",
            "    const current = doc.activeElement",
            "    const saved = \
                {id:panel.id,mode,focus,scroll:panel.scrollTop,query:search?.value,",
            "      start:search?.selectionStart,end:search?.selectionEnd,",
            "      open:new Map(groups.filter(g=>!g.hidden).map(g=>[g.dataset.section,",
            "        {open:g.open,current:g.classList.contains('current')}])),",
            "      section:current?.closest('details')?.dataset.section, \
                href:current?.getAttribute('href')}",
            "    dispose()",
            "    return saved",
            "  })",
            "  const monitor = new doc.defaultView.ResizeObserver(() => {",
            "    if (!root.isConnected) return dispose()",
            "    if (!connected) connect()",
            "    layout()",
            "    if (prior) { restore(); prior = null }",
            "  })",
            "  function restore() {",
            "    if (prior.mode === 'opened' && mode === 'closed') apply('activate')",
            "    if (search && prior.query) {",
            "      search.value = prior.query",
            "      search.dispatchEvent(new doc.defaultView.Event('input'))",
            "      search.setSelectionRange(prior.start,prior.end)",
            "    }",
            "    for (const group of groups) {",
            "      const was = prior.open.get(group.dataset.section)",
            "      if (was && was.current === group.classList.contains('current')) group.open = \
                was.open",
            "    }",
            "    const group = groups.find(g=>g.dataset.section === prior.section)",
            "    const item = prior.href ? [...(group?.querySelectorAll('a') ?? [])]",
            "      .find(a=>a.getAttribute('href') === prior.href) : \
                group?.querySelector('summary')",
            "    if (prior.focus === 'panel' || prior.focus === 'trigger') {",
            "      const trigger = mode === 'closed' || (mode === 'opened' && prior.focus === \
                'trigger')",
            "      const target = trigger ? button : item?.getClientRects().length ? item : first",
            "      target?.focus({preventScroll:true})",
            "    }",
            "    panel.scrollTop = prior.scroll",
            "  }",
            "  monitor.observe(root)",
            "  monitor.observe(button)",
            "}",
        ],
        "\n",
    )
}

/// Native disclosure groups and filtering retain link order and accessible names.
fn navigation_controls() -> String {
    join_with(
        [
            "export function navigationSection({label, name, links}, link) {",
            "  const group = document.createElement('details')",
            "  group.dataset.section = name",
            "  const title = document.createElement('summary')",
            "  title.textContent = label",
            "  const list = document.createElement('div')",
            "  list.dataset.uiNavLinks = ''",
            "  group.append(title, list)",
            "  for (const item of links) {",
            "    const a = link(item)",
            "    if (!a) continue",
            "    a.dataset.lookup = [item.label,...(item.synonyms ?? [])].join(' ').toLowerCase()",
            "    if (a.getAttribute('aria-current') && a.getAttribute('aria-current') !== \
                'false') group.open = true",
            "    list.append(a)",
            "  }",
            "  if (group.open) group.classList.add('current')",
            "  group.hidden = !list.childElementCount",
            "  return group",
            "}",
            "",
            "export function navigation(groups, label, prompt) {",
            "  const nav = document.createElement('nav')",
            "  nav.setAttribute('aria-label', label)",
            "  const search = document.createElement('input')",
            "  search.type = 'search'",
            "  search.placeholder = prompt",
            "  search.setAttribute('aria-label', prompt)",
            "  nav.append(search, groups)",
            "  search.addEventListener('input', () => {",
            "    const q = search.value.trim().toLowerCase()",
            "    for (const group of nav.querySelectorAll('details')) {",
            "      let matches = 0",
            "      for (const a of group.querySelectorAll('a[data-lookup]')) {",
            "        a.hidden = !a.dataset.lookup.includes(q)",
            "        if (!a.hidden) matches++",
            "      }",
            "      group.hidden = !matches",
            "      group.open = !!q || group.classList.contains('current')",
            "    }",
            "  })",
            "  return nav",
            "}",
        ],
        "\n",
    )
}

/// The application supplies the permitted links. Every view shares the same compiled policy.
fn navigation_module() -> String {
    join_with(
        [
            "const policy = " + to_json(panel_transitions()),
            drawer_events(),
            drawer_listeners(),
            drawer_refresh(),
            navigation_controls(),
        ],
        "\n",
    )
}

/// Preserve document order while using available width for long sections. A host can customize the
/// minimum column width and target size through its theme.
fn navigation_css() -> String {
    join_with(
        [
            "[data-ui-nav-links] { display:grid; grid-template-columns:minmax(0,1fr) }",
            "[data-ui-nav-links]:has(>a:nth-child(4)) {",
            "  grid-template-columns:repeat(auto-fit,minmax(min(100%,var(--ui-nav-column,8rem))\
                ,1fr))",
            "}",
            "[data-ui-nav-links]>a:not([hidden]) {",
            "  display:flex; align-items:center; overflow-wrap:anywhere; min-inline-size:0;",
            "  min-block-size:var(--ui-nav-target,44px); box-sizing:border-box",
            "}",
        ],
        "\n",
    )
}
