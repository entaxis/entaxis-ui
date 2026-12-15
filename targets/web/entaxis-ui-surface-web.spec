/// Browser projection for checked interactive surfaces.
package entaxis-ui-surface-web;
use entaxis-ui-surface;

/// The request information needed to verify the identity of a detail route. The host retains the
/// transport, session and any credentials.
struct RecordRoute {
    method: String,
    path: String,
    params: List<String>,
    rest: String?,
    pick: String?,
    open: Bool?,
}

/// An application supplies only its registered bindings and field accessor. The result is a tree of
/// control descriptors. Rendering and state changes remain with their declared owners.
fn surface_module() -> String {
    simulation_module() + "\nexport {surfaceProjection, bindSimulation};"
}

/// A local preview has no import loader or service access. Its data comes from escaped markup.
fn simulation_module() -> String {
    trim(decl("embedded-code:entaxis-ui-surface-web/projection").text)
}

/// Reject ambiguous segments, unknown placeholders and unscoped nested records.
fn record_path(stem: String, parent: String) -> Bool {
    let parts = split(stem, "/");
    let slot = "{" + parent + "}";
    startswith(stem, "/") && !contains(stem, "//")
        && len(filter(parts, |p| p == slot)) == (if parent == "" { 0 } else { 1 })
        && all(
            slice(parts, 1, len(parts)),
            |p| p == slot || matches_regex(p, "^[A-Za-z0-9._~-]+$") && !contains([".", ".."], p),
        )
}

examples record_path {
    case("/stores/{parent}/items", "parent") => true;
    case("/stores/items", "parent") => false;
    case("/stores/{other}/items", "parent") => false;
    case("/stores/{parent}/{parent}", "parent") => false;
    case("/stores/../items", "") => false;
    case("//host/items", "") => false;
}

/// An edit changes a member of its collection. A create addresses the collection directly.
fn record_collection(rule: entaxis-ui-surface::RecordCheck, url: String) -> String {
    let end = "/{" + rule.parameter + "}";
    if rule.created {
        url
    } else if endswith(url, end) {
        slice(url, 0, len(url) - len(end))
    } else {
        ""
    }
}

/// Accept a single declared detail GET for the exact resource, including its parent. An edit route
/// and a detail read may give the final key different local names.
fn record_lookup(rule: entaxis-ui-surface::RecordCheck, writes: List<RecordRoute>,
    reads: List<RecordRoute>) -> String {
    if len(writes) != 1 || len(reads) != 1 {
        ""
    } else {
        let w = writes[0];
        let r = reads[0];
        let parent = if rule.parent == "" { [] } else { [rule.parent] };
        let key = default(r.params[len(parent)], "");
        let stem = record_collection(rule, w.path);
        if record_path(stem, rule.parent) && surface_symbol(key) && key != rule.parent
            && r.params == parent + [key]
            && r.method == "GET"
            && r.path == stem + "/{" + key + "}"
            && default(w.open, false) == default(r.open, false)
            && default(w.pick, "") == ""
            && default(r.pick, "") == ""
            && default(w.rest, "body") == "body"
            && default(r.rest, "query") == "query"
            && (if rule.created {
                w.method == "POST" && w.params == parent
            } else {
                contains(["PUT", "PATCH"], w.method) && w.params == parent + [rule.parameter]
            }) {
            key
        } else {
            ""
        }
    }
}

/// Compile only declared associations. A missing, ambiguous or mismatched route fails the plan.
fn record_confirmations(stores: List<entaxis-ui-surface::RecordStore>,
    commands: Map<String, List<RecordRoute>>,
    views: Map<String, List<RecordRoute>>) -> entaxis-ui-surface::RecordChecks {
    let plan = record_checks(stores);
    let links = map(
        entries(plan.bindings),
        |entry| {
            let rule = entry.value;
            let key = record_lookup(
                rule,
                default(commands[entry.key], []),
                default(views[rule.view], []),
            );
            {name: entry.key, rule: merge(rule, {lookup: key})}
        },
    );
    let valid = plan.valid && all(links, |link| link.rule.lookup != "");
    {
        valid: valid,
        bindings: if valid { from_entries(map(links, |link| [link.name, link.rule])) } else { {} },
    }
}

/// Browser implementation of the declared input normalization and exact JSON comparison.
fn record_values_module() -> String {
    join_with(
        [
            "",
            "export function recordInput(rule,input) {",
            "  const result=rule.writable?.length ? Object.fromEntries([",
            "    ...rule.writable,rule.parent,...(rule.created?[]:[rule.parameter])",
            "  ].filter(k=>k && Object.hasOwn(input,k) && \
                input[k]!==undefined).map(k=>[k,input[k]])) : {...input}",
            "  for (const [field,mode] of Object.entries(rule.normalize??{})) {",
            "    if (!Object.hasOwn(result,field)) continue",
            "    const value=result[field]",
            "    if (mode==='trim' && typeof value==='string') result[field]=value.trim()",
            "    if ((mode==='labels' || mode==='lowercaseLabels') && Array.isArray(value) && \
                value.every(v=>typeof v==='string'))",
            "      result[field]=[...new \
                Set(value.filter(v=>v.trim()).map(v=>mode==='labels'?v.trim():v.toLowerCase()))]",
            "  }",
            "  for (const [field,policy] of Object.entries(rule.collections??{})) {",
            "    const key=childKey(policy)",
            "    if (key && members(result[field],key,false)) \
                result[field]=content(result[field],key)",
            "  }",
            "  return result",
            "}",
            "// Match only the submitted projection. Extra fields of a returned record are not \
                assertions.",
            "function matchesSubmission(expected, observed) {",
            "  if (expected === observed) return expected !== undefined",
            "  if (!expected || !observed || typeof expected !== 'object' || typeof observed !== \
                'object') return false",
            "  if (Array.isArray(expected)) return Array.isArray(observed) && expected.length \
                === observed.length &&",
            "    expected.every((value,i) => matchesSubmission(value,observed[i]))",
            "  return !Array.isArray(observed) && Object.keys(expected).length === \
                Object.keys(observed).length &&",
            "    Object.keys(expected).every(key => Object.hasOwn(observed,key) && \
                matchesSubmission(expected[key],observed[key]))",
            "}",
            "",
        ],
        "\n",
    )
}

/// A connected host supplies an authorized fresh read and an identity guard. No transport is
/// installed.
fn confirmation_module() -> String {
    record_values_module() + join_with(
        [
            "export async function confirmRecord(rule,input,answer,{read,current}) {",
            "  const valid = value => Number.isSafeInteger(value) || typeof value === 'string' &&",
            "    value.trim() !== '' && !['.','..'].includes(value) && !/[\\\\/#?]/.test(value)",
            "  const record = row => row !== null && typeof row === 'object' && \
                !Array.isArray(row)",
            "  const own = (row,key) => record(row) && Object.hasOwn(row,key) ? row[key] : \
                undefined",
            "  try {",
            "    const {view,key,parameter,lookup,parent,created} = rule",
            "    const id = created ? own(answer,key) : own(input,parameter)",
            "    if (!valid(id) || !record(input) || answer?.success===false || \
                answer?.ok===false ||",
            "        (answer && Object.hasOwn(answer,key) && answer[key] !== id)) return false",
            "    const params = {[lookup]:id}",
            "    if (parent) {",
            "      if (!valid(own(input,parent))) return false",
            "      params[parent] = input[parent]",
            "    }",
            "    if (current() !== true) return false",
            "    const {rows,total,status,ok,success,error} = await \
                read({view,params,refresh:true})",
            "    if (ok===false || success===false || error || status!=null && status!=='ready' \
                &&",
            "        !(Number.isInteger(status) && status>=200 && status<300)) return false",
            "    if (current() !== true || !Array.isArray(rows) || rows.length !== 1 ||",
            "        (total != null && total !== 1) || own(rows[0],key) !== id) return false",
            "    if (parent && parent!==key && Object.hasOwn(rows[0],parent) &&",
            "        rows[0][parent]!==input[parent]) return false",
            "    return Object.keys(input).every(k => parent && k === parent || !created && k \
                === parameter ||",
            "      (/^[A-Za-z_][A-Za-z0-9_]*$/.test(k) && \
                !['__proto__','constructor','prototype'].includes(k) &&",
            "        matchesField(rule,k,input[k],own(rows[0],k))))",
            "  } catch {",
            "    // A reply without fresh evidence is inconclusive. Never repeat the write.",
            "    return false",
            "  }",
            "}",
            "",
            "const childKey = (policy) => policy.generated ?? ''",
            "const content = (items,key) => key ? items.map(item=>{",
            "  const copy={...item}",
            "  delete copy[key]",
            "  return copy",
            "}) : items",
            "function members(items,key,observed) {",
            "  if (!Array.isArray(items)) return false",
            "  if (!key) return true",
            "  const seen=new Set()",
            "  for (const item of items) {",
            "    if (!item || typeof item!=='object' || Array.isArray(item) ||",
            "        !Object.keys(item).some(k=>k!==key)) return false",
            "    if (!observed) continue",
            "    const id=item[key]",
            "    if (!Object.hasOwn(item,key) || seen.has(id) || !(Number.isSafeInteger(id) ||",
            "        typeof id==='string' && id.trim())) return false",
            "    seen.add(id)",
            "  }",
            "  return true",
            "}",
            "function memberKey(value) {",
            "  return JSON.stringify(value,(_,v)=>{",
            "    if (v===undefined || typeof v==='number' && !Number.isFinite(v)) throw \
                Error('Invalid JSON member')",
            "    return v && typeof v==='object' && !Array.isArray(v)",
            "      ? Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])) : v",
            "  })",
            "}",
            "function matchesField(rule,k,expected,observed) {",
            "  if (!Object.hasOwn(rule.collections??{},k)) return \
                matchesSubmission(expected,observed)",
            "  return recordCollectionMatches(rule.collections[k],expected,observed)",
            "}",
            "export function recordCollectionMatches(policy,expected,observed) {",
            "  const key=childKey(policy)",
            "  if (!members(expected,key,false) || !members(observed,key,true) ||",
            "      expected.length!==observed.length) return false",
            "  const left=content(expected,key),right=content(observed,key)",
            "  if (matchesSubmission(left,right)) return true",
            "  if (policy.ordered!==false) return false",
            "  const counts=new Map()",
            "  for (const item of left) {",
            "    const value=memberKey(item)",
            "    counts.set(value,(counts.get(value)??0)+1)",
            "  }",
            "  for (const item of right) {",
            "    const value=memberKey(item)",
            "    if (!counts.get(value)) return false",
            "    counts.set(value,counts.get(value)-1)",
            "  }",
            "  return true",
            "}",
            "// A replacement is safe to submit only against the snapshot the user edited.",
            "export async function prepareRecord(rule,input,baseline,owner) {",
            "  try {",
            "    if (!input || typeof input!=='object' || Array.isArray(input) || \
                owner.current()!==true) return null",
            "    const request=recordInput(rule,input)",
            "    const guard={}",
            "    let check=false",
            "    for (const [field,policy] of Object.entries(rule.collections??{})) {",
            "      const key=childKey(policy)",
            "      if (Object.hasOwn(request,field) && !members(request[field],key,false)) \
                return null",
            "      if (rule.created || !policy.replace) continue",
            "      if (!baseline || !Object.hasOwn(baseline,rule.key) || \
                !Object.hasOwn(request,field) ||",
            "          request[rule.parameter]!==baseline[rule.key] || \
                !Object.hasOwn(baseline,field) ||",
            "          !members(baseline[field],key,true)) return null",
            "      check=true",
            "    }",
            "    if (check) {",
            "      if (rule.parent && (rule.parent===rule.key || \
                !Object.hasOwn(baseline,rule.parent) ||",
            "          baseline[rule.parent]!==request[rule.parent])) return null",
            "      for (const k of Object.keys(request)) {",
            "        if (k===rule.parameter || k===rule.parent) continue",
            "        if (!Object.hasOwn(baseline,k) || baseline[k]===undefined) return null",
            "        guard[k]=baseline[k]",
            "      }",
            "      guard[rule.parameter]=request[rule.parameter]",
            "      if (rule.parent) guard[rule.parent]=request[rule.parent]",
            "      if (!await confirmRecord(rule,guard,null,owner)) return null",
            "    }",
            "    return request",
            "  } catch { return null }",
            "}",
            "",
        ],
        "\n",
    )
}

/// Web bindings for public field policies. The host can report invalid drafts before any write.
fn input_module() -> String {
    "\nexport function inputLabels(text) {\n  return \
        text.split(',').map(t=>t.trim()).filter(Boolean)\n}\nexport function \
        normalizedInput(rule,raw) {\n  if (rule.limit>0) {\n    if (!Array.isArray(raw) || \
        raw.length>rule.limit || (rule.required && !raw.length)) return null\n    return \
        raw.every(v=>typeof v==='string' && v.trim() && [...v].length<=rule.max) ? raw : null\
        \n  }\n  if (typeof raw!=='string') return null\n  const value=raw.trim()\n  if (!value) \
        return rule.required ? null : ''\n  if ([...value].length>rule.max || rule.pattern && \
        new RegExp(rule.pattern,'u').exec(value)?.[0]!==value) return null\n  return \
        (rule.prefix??'')+(rule.remove ? value.replace(new RegExp(rule.remove,'gu'),'') : \
        value)\n}\nexport function bindInput(input,rule) {\n  if (rule.required) \
        input.setAttribute('aria-required','true')\n  if (rule.example) \
        input.placeholder=inputDisplay.text(rule.example)\n  if (rule.mode) \
        input.inputMode=rule.mode\n  if (rule.mode==='tel') input.type='tel'\n  if \
        (rule.component) input.dataset.component=rule.component\n}\n"
        + join_with(
            [
                "export function duplicateFeedback(policy,input) {",
                "  const candidates = Object.keys(policy.fields).filter(k => \
                    policy.fields[k].duplicate &&",
                "    Object.hasOwn(input,k) && typeof input[k]==='string' && input[k].trim())",
                "  if (!candidates.length) return null",
                "  if (candidates.length>1) return {field:'',message:''}",
                "  const field = candidates[0]",
                "  return {field,message:policy.fields[field].duplicate}",
                "}\n",
            ],
            "\n",
        )
        + integer_module()
        + requirement_module()
        + "\nexport function reportFormMessage(node,message,error=false) {\n  node.setAttribute\
            ('role',error?'alert':'status')\n  node.textContent=inputDisplay.text(message??'')\
            \n  if(error && message && node.isConnected) \
            node.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'})\n}\n"
}

/// The caller owns draft lifetime and commit timing. Invalid input cannot become an optional clear.
fn integer_module() -> String {
    join_with(
        [
            "function validInteger({minimum,maximum,required},value) {",
            "  if (value===null) return !required",
            "  return Number.isSafeInteger(value) && minimum<=value && value<=maximum",
            "}",
            "",
            "export function acceptsGroupValue(field,value) {",
            "  if (field.as==='toggle') return typeof value==='boolean' || value===null && \
                field.nullable!==false",
            "  return field.as==='number' && !!field.range && validInteger(field.range,value)",
            "}",
            "",
            "export function bindInteger(input, {minimum,maximum,required,unit}, {hint,error}) {",
            "  if (!Number.isSafeInteger(minimum) || !Number.isSafeInteger(maximum) || \
                minimum>maximum ||",
            "      typeof required!=='boolean' || typeof unit!=='string') throw Error('Invalid \
                integer range')",
            "  input.type='number'",
            "  input.step='1'",
            "  input.min=String(minimum)",
            "  input.max=String(maximum)",
            "  input.required=required",
            "  hint.id ||= (input.id || 'integer-'+ ++requirementId)+'-range'",
            "  error.id ||= hint.id+'-error'",
            "  hint.textContent=minimum+'–'+maximum+(unit?' '+unit:'')+(required?'':' or \
                blank')",
            "  const descriptions=new Set((input.getAttribute('aria-describedby') || \
                '').split(/\\s+/).filter(Boolean))",
            "  input.setAttribute('aria-describedby',[...descriptions.add(hint.id)].join(' '))",
            "  return () => {",
            "    const value=input.value==='' ? null : input.valueAsNumber",
            "    if (!input.validity.valid || !validInteger({minimum,maximum,required},value)) {",
            "      error.textContent='Enter a whole number from '+minimum+' to '+maximum+'.'",
            "      input.setAttribute('aria-invalid','true')",
            "      input.setAttribute('aria-errormessage',error.id)",
            "      return undefined",
            "    }",
            "    error.textContent=''",
            "    input.removeAttribute('aria-invalid')",
            "    input.removeAttribute('aria-errormessage')",
            "    return value",
            "  }",
            "}",
            "",
        ],
        "\n",
    )
}

/// Web form controls consume the same required flags as other targets.
fn requirement_module() -> String {
    "\nconst inputDisplay = " + trim(decl("embedded-code:entaxis-ui-surface-web/display").text)
        + "\n"
        + decl("embedded-code:entaxis-ui-surface-web/requirements").text
        + "\n"
}

/// Native disclosure groups and filtering retain link order and accessible names.
fn navigation_controls() -> String {
    join_with(
        [
            "const navDisplay = " + trim(decl("embedded-code:entaxis-ui-surface-web/display").text),
            "export function navigationSection({label, name, links}, link) {",
            "  const group = document.createElement('details')",
            "  group.dataset.section = name",
            "  const title = document.createElement('summary')",
            "  title.textContent = navDisplay.text(label)",
            "  const list = document.createElement('div')",
            "  list.dataset.uiNavLinks = ''",
            "  group.append(title, list)",
            "  for (const item of links) {",
            "    navDisplay.text(item.label)",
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
            "  nav.setAttribute('aria-label', navDisplay.text(label))",
            "  const search = document.createElement('input')",
            "  search.type = 'search'",
            "  search.placeholder = navDisplay.text(prompt)",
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
            trim(decl("embedded-code:entaxis-ui-surface-web/drawer").text),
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

/// Include once in a surface host. Targets receive a finite table and the native bindings.
fn controls_module() -> String {
    join_with(
        [
            "const controlRules = " + to_json(disclosure_policy()),
            "const pagerRules = " + to_json(pager_policy()),
            "const controlDisplay = " + trim(decl("embedded-code:entaxis-ui-surface-web/display").text),
            decl("embedded-code:entaxis-ui-surface-web/disclosures").text,
        ],
        "\n",
    )
}

/// Evaluate each guarded operand once. A failed text guard takes the same path as a missing field.
code js projection {
    function surfaceProjection(view,bind,field){
      const locals=Object.create(null);
      function term(index,env=locals){
        const {op,symbol:s,args,keys,value}=view.terms[index];
        const at=i=>term(args[i],env);
        switch(op){
          case "literal":return value;
          case "missing":return undefined;
          case "reference":return env[s];
          case "field":return field(at(0),s);
          case "nonempty_text":{
            const text=at(0);
            return typeof text==="string" && text.trim() && !text.includes("[object Object]") ? text : undefined;
          }
          case "slot":return arg=>term(args[0],s?{...env,[s]:arg}:env);
          case "list":return args.map((_,i)=>at(i));
          case "if":return at(0)?at(1):at(2);
          case "not":return !at(0);
          case "different":return at(0)!==at(1);
          case "fallback":return at(0)??at(1);
          case "or":return at(0)||at(1);
          case "binding":return bind(s,args.map((_,i)=>at(i)));
          case "record":case "control":{
            const props={};
            keys.forEach((name,i)=>{
              const input=at(i);
              const entries=name?[[name,input]]:Object.entries(input??{});
              for(const [key,item] of entries){
                if(["__proto__","prototype","constructor"].includes(key))throw Error("Unsafe surface property");
                props[key]=item;
              }
            });
            if(op==="record")return props;
            const children=args.slice(keys.length).map(x=>term(x,env));
            return {kind:s,props,children};
          }
          default:throw Error("Unsupported surface expression "+op);
        }
      }
      for(const b of view.bindings){
        const result=term(b.source);
        b.names.forEach((name,i)=>locals[name]=b.names.length>1?result[i]:result);
      }
      return term(view.root);
    }

    // Native controls translate events only. Core's finite graph owns guards and next states.
    function bindSimulation(doc, {controls, playback}) {
      const byId = id => doc.getElementById(id)
      const entries = Object.entries(controls).map(([id, kind]) => [byId(id), kind])
      if (playback.code || entries.some(([node]) => !node)) throw Error("Incomplete screen")
      let frame = playback.frames[playback.first]
      const invokers = new Map()
      const enabled = id => frame.moves.some(m => m.id === id)
      function draw(trigger) {
        for (const [node,kind] of entries) {
          const value = frame.values[node.id]
          if (kind === "Choice") {
            node.disabled = !enabled(node.id)
            if (value !== undefined) node.value = value
            for (const option of node.options)
              option.disabled = !frame.moves.some(m => m.id === node.id && m.value === option.value)
          } else if (kind === "ActionButton") {
            node.disabled = !enabled(node.id)
          } else if (kind === "SubmitButton") {
            node.disabled = !node.form || !enabled(node.form.id)
          } else if (value !== undefined && (kind === "Text" || kind === "AccessNotice")) {
            node.textContent = value
          }
        }
        for (const [node,kind] of entries) {
          if (kind !== "Dialog") continue
          const show = frame.values[node.id] === "open"
          if (show && !node.open) {
            if (trigger) invokers.set(node,trigger)
            node.showModal()
          }
          if (!show && node.open) {
            node.close()
            invokers.get(node)?.focus({preventScroll:true})
            invokers.delete(node)
          }
        }
      }
      function dispatch(node,kind,trigger) {
        const value = kind === "Choice" ? node.value : ""
        const move = frame.moves.find(m => m.id === node.id && m.value === value)
        if (!move) return draw()
        frame = playback.frames[move.to]
        draw(trigger)
      }
      const events = {Form:"submit", Dialog:"cancel", Choice:"change", ActionButton:"click"}
      for (const [node,kind] of entries) {
        if (Object.hasOwn(events,kind)) node.addEventListener(events[kind], event => {
          if (event.target !== node) return
          event.preventDefault()
          dispatch(node,kind,event.submitter || node)
        })
      }
      draw()
    }

    // Module imports are inert. A classic preview script receives the page's public frames.
    if (typeof document !== "undefined" && document.currentScript) {
      const preview = document.querySelector("main[data-preview]")
      if (preview) bindSimulation(document, JSON.parse(preview.dataset.preview))
    }
}

/// Reject invalid captions at the point where a dynamic value enters a browser control. A binding
/// must select its own display field. Never log the input.
code js display {
    ({
      accepts(value) {
        return (typeof value === 'string' && !value.includes('[object Object]')) ||
          typeof value === 'boolean' || Number.isFinite(value)
      },
      text(value) {
        if (!this.accepts(value)) throw new TypeError('Expected a scalar display field')
        return String(value)
      }
    })
}

/// Keep original choice identities and offer required controls native validation.
code js requirements {
    // On any refusal the previous options and their callback have already been detached.
    export function bindChoice(input, offered, {required, placeholder, read, change}) {
      input.onchange = null
      input.replaceChildren()
      const values = new Map(), labels = new Map(), ambiguous = new Set()
      for (const {value, label, disabled} of offered) {
        if (required && (disabled || !inputDisplay.accepts(value) || !String(value).trim())) continue
        const key = inputDisplay.text(value)
        if (values.has(key)) {
          if (values.get(key) !== value) ambiguous.add(key)
          continue
        }
        values.set(key, value)
        labels.set(key, inputDisplay.text(label ?? key))
      }
      if (!required && ambiguous.size) throw new TypeError('Ambiguous choice key')
      for (const key of ambiguous) values.delete(key)

      function selected(keepStale) {
        const current = read()
        if (required) {
          if (!inputDisplay.accepts(current)) return []
          const key = String(current)
          return values.get(key) === current ? [key] : []
        }
        const items = Array.isArray(current) ? current : current == null || current === '' ? [] : [current]
        return items.map(value => {
          const key = inputDisplay.text(value)
          if (values.has(key) && values.get(key) !== value) throw new TypeError('Ambiguous choice key')
          if (keepStale) values.set(key, value)
          return key
        })
      }
      const initial = selected(true)
      const Option = input.ownerDocument.defaultView.Option
      if (!input.multiple) input.append(new Option(inputDisplay.text(placeholder ?? 'Select…'), ''))
      for (const key of values.keys()) input.append(new Option(labels.get(key) ?? key, key))
      function restore(keys) {
        for (const option of input.options) option.selected = keys.includes(option.value)
        if (!input.multiple && !values.has(keys[0])) input.selectedIndex = 0
      }
      restore(initial)
      input.onchange = () => {
        const picked = [...input.selectedOptions].map(o => values.get(o.value))
        change(input.multiple ? picked : picked[0] ?? null, () => restore(selected(false)))
      }
      return values.size > 0
    }

    // A disabled select would silently bypass constraint validation.
    let requirementId = 0
    const unbindRequirement = new WeakMap()
    export function bindRequirement(input, field, {optionsReady, note} = {}) {
      unbindRequirement.get(input)?.()
      unbindRequirement.delete(input)
      if (!field.required || input.type === 'checkbox' || input.multiple) return
      const previous = input.required
      const clear = []
      unbindRequirement.set(input, () => {
        input.required = previous
        for (const reset of clear) reset()
      })
      input.required = true
      if (input.tagName === 'SELECT' && optionsReady === false) {
        const problem = 'No options are available. Refresh and try again.'
        const invalid = input.getAttribute('aria-invalid')
        function restore(name, value) {
          if (value == null) input.removeAttribute(name)
          else input.setAttribute(name, value)
        }
        clear.push(() => {
          if (input.validationMessage === problem) input.setCustomValidity('')
          if (input.getAttribute('aria-invalid') === 'true') restore('aria-invalid', invalid)
        })
        input.setCustomValidity(problem)
        input.setAttribute('aria-invalid', 'true')
        if (note) {
          note.id ||= input.id ? input.id + '-options' : 'ui-options-' + ++requirementId
          const prior = input.getAttribute('aria-describedby')
          const before = note.textContent
          note.textContent = problem
          const ids = new Set((prior ?? '').split(/\s+/).filter(Boolean))
          if (!ids.has(note.id)) {
            ids.add(note.id)
            input.setAttribute('aria-describedby', [...ids].join(' '))
            clear.push(() => {
              const links = input.getAttribute('aria-describedby') ?? ''
              restore('aria-describedby', links.split(/\s+/).filter(id => id && id !== note.id).join(' ') || null)
            })
          }
          clear.push(() => { if (note.textContent === problem) note.textContent = before })
        }
      } else if (['text', 'search', 'tel', 'email', 'url'].includes(input.type)) {
        const message = 'Enter a value.'
        function validate() {
          if (!input.validity.customError || input.validationMessage === message) {
            input.setCustomValidity(input.value && !input.value.trim() ? message : '')
          }
        }
        input.addEventListener('input', validate)
        clear.push(() => {
          input.removeEventListener('input', validate)
          if (input.validationMessage === message) input.setCustomValidity('')
        })
        validate()
      }
    }
}

/// Keep the drawer, its refresh and the lifetime of its listeners in one binding.
code js drawer {
    // A stable view instance retains the open groups and the focused item on redraw.
    // Changing views starts fresh. The host chooses the breakpoint by showing the trigger.
    let navId = 0
    const captures = new WeakMap()
    export function bindDrawer(root, button, panel, view = root) {
      const doc = root.ownerDocument
      const stop = new doc.defaultView.AbortController()
      const options = {signal:stop.signal}
      let prior = captures.get(view)?.()
      if (!panel.id) {
        if (prior) panel.id = prior.id
        else do { panel.id = 'ui-panel-' + ++navId } while (doc.getElementById(panel.id))
      }
      panel.dataset.uiDrawer = ''
      button.setAttribute('aria-controls', panel.id)
      button.setAttribute('aria-expanded','false')
      const search = panel.querySelector('input[type=search]')
      const first = search ?? panel.querySelector('summary,a[href],button')
      const groups = [...panel.querySelectorAll('details[data-section]')]
      let mode = 'closed', focus
      function apply(event) {
        const next = policy[mode][event]
        const hidePanel = next.mode === 'closed' && focus === 'panel'
        const hideButton = next.mode === 'docked' && focus === 'trigger'
        mode = next.mode
        panel.toggleAttribute('data-ui-open', mode === 'opened')
        button.setAttribute('aria-expanded', String(mode !== 'closed'))
        if (next.focus === 'trigger' || hidePanel) button.focus({preventScroll:true})
        if (next.focus === 'panel' || hideButton) first?.focus()
      }
      const compact = () => button.getClientRects().length > 0
      function layout() {
        if (compact() === (mode === 'docked')) apply(mode === 'docked' ? 'compact' : 'dock')
      }
      button.addEventListener('click', () => {
        if (!connected) connect()
        layout()
        apply('activate')
      },options)
      const escape = e => {
        if (root.isConnected && e.key === 'Escape' && !e.defaultPrevented && mode === 'opened') {
          e.preventDefault()
          apply('escape')
        }
      }
      function track(e) {
        focus = button.contains(e.target) ? 'trigger' : panel.contains(e.target) ? 'panel' : null
        if (!focus && mode === 'opened') apply('leave')
      }
      let connected = false
      function connect() {
        connected = true
        doc.addEventListener('keydown',escape,options)
        doc.addEventListener('focusin',track,options)
        doc.addEventListener('pointerdown',track,options)
      }
      const dispose = () => { monitor.disconnect(); stop.abort(); captures.delete(view) }
      captures.set(view, () => {
        if (!connected && prior) { dispose(); return prior }
        const current = doc.activeElement
        const saved = {id:panel.id,mode,focus,scroll:panel.scrollTop,query:search?.value,
          start:search?.selectionStart,end:search?.selectionEnd,
          open:new Map(groups.filter(g=>!g.hidden).map(g=>[g.dataset.section,
            {open:g.open,current:g.classList.contains('current')}])),
          section:current?.closest('details')?.dataset.section, href:current?.getAttribute('href')}
        dispose()
        return saved
      })
      const monitor = new doc.defaultView.ResizeObserver(() => {
        if (!root.isConnected) return dispose()
        if (!connected) connect()
        layout()
        if (prior) { restore(); prior = null }
      })
      function restore() {
        if (prior.mode === 'opened' && mode === 'closed') apply('activate')
        if (search && prior.query) {
          search.value = prior.query
          search.dispatchEvent(new doc.defaultView.Event('input'))
          search.setSelectionRange(prior.start,prior.end)
        }
        for (const group of groups) {
          const was = prior.open.get(group.dataset.section)
          if (was && was.current === group.classList.contains('current')) group.open = was.open
        }
        const group = groups.find(g=>g.dataset.section === prior.section)
        const item = prior.href ? [...(group?.querySelectorAll('a') ?? [])]
          .find(a=>a.getAttribute('href') === prior.href) : group?.querySelector('summary')
        if (prior.focus === 'panel' || prior.focus === 'trigger') {
          const trigger = mode === 'closed' || (mode === 'opened' && prior.focus === 'trigger')
          const target = trigger ? button : item?.getClientRects().length ? item : first
          target?.focus({preventScroll:true})
        }
        panel.scrollTop = prior.scroll
      }
      monitor.observe(root)
      monitor.observe(button)
    }
}

/// Filter panels, pagers and row menus share focus within one document. Only the host writes state
/// and history or dispatches the original action.
code js disclosures {
    let controlId = 0
    // The host supplies the new controls after redraw. Respect focus that has already moved.
    export function restorePagerFocus(pager, invoked, controls) {
      const doc = pager.ownerDocument
      if (doc.activeElement !== doc.body || !Object.hasOwn(pagerRules, invoked)) return
      const target = pagerRules[invoked].map(key => controls[key]).find(node =>
        node && pager.contains(node) && !node.matches(':disabled,[aria-disabled="true"]') &&
        !node.closest('[inert]') && node.checkVisibility({visibilityProperty:true,opacityProperty:true}))
      target?.focus({preventScroll:true})
    }
    function identify(node) {
      if (!node.id) {
        let id
        do { id = 'ui-control-' + ++controlId } while (node.ownerDocument.getElementById(id))
        node.id = id
      }
      return node.id
    }
    function triggerFor(parent, label) {
      const button = parent.ownerDocument.createElement('button')
      button.type = 'button'
      button.textContent = controlDisplay.text(label)
      button.setAttribute('aria-expanded', 'false')
      button.dataset.uiTrigger = ''
      return button
    }
    function hasValue(value) {
      if (Array.isArray(value)) return value.length > 0
      if (typeof value === 'string') return value.trim().length > 0
      return value != null && value !== false
    }
    // A malformed restored selection cannot be presented as a member or silently
    // dropped. Recovery uses the same clear action as a valid filter.
    export function bindFilterSelection(node, raw, label, clear) {
      const items = Array.isArray(raw) ? raw : raw == null || raw === '' ? [] : [raw]
      if (items.every(value => controlDisplay.accepts(value) && value !== '')) return items
      const reset = node.ownerDocument.createElement('button')
      reset.type = 'button'
      reset.textContent = 'Clear invalid selection for ' + controlDisplay.text(label)
      reset.addEventListener('click', clear)
      node.replaceChildren(reset)
      return null
    }
    export function bindFilters(bar, fields, {get, memory}, key, {
      maxWidth = controlRules.compact_max_width, label = 'Filters', active = n => n + ' active'
    } = {}) {
      const doc = bar.ownerDocument
      const prior = doc.activeElement
      const restore = prior?.closest('[data-ui-filters]')?.dataset.uiFilters === key
      const caret = restore && prior.selectionStart != null && [prior.selectionStart, prior.selectionEnd]
      const candidates = fields.filter(f => !f.pinned)
      bar.dataset.uiFilters = key
      const trigger = triggerFor(bar, label)
      trigger.dataset.bind = key
      trigger.hidden = true
      for (const field of fields) {
        if (field === candidates[0]) bar.append(trigger)
        bar.append(field.node)
      }
      let mode = memory.get(key) ? 'opened' : 'closed', folded = []
      const contains = node => folded.some(f => f.node.contains(node))
      const available = () => [...bar.querySelectorAll('input,select,button,textarea,a[href],[tabindex]')]
        .filter(n => n.tabIndex >= 0 && !n.matches(':disabled') && !n.closest('[inert]') &&
          n.checkVisibility({visibilityProperty:true,opacityProperty:true}))
      function update() {
        const bindings = new Set(folded.flatMap(f => f.binds).filter(Boolean))
        const count = [...bindings].filter(k => hasValue(get(k))).length
        trigger.textContent = count ? label + ' (' + controlDisplay.text(active(count)) + ')' : label
      }
      function apply(event) {
        const here = doc.activeElement
        const focus = here === trigger ? 'trigger' : contains(here) ? 'panel' : 'keep'
        const next = controlRules.changes[mode][event][focus]
        mode = next.mode
        trigger.hidden = mode === 'docked'
        trigger.setAttribute('aria-expanded', String(mode === 'opened'))
        if (mode === 'opened') memory.set(key, true)
        else memory.delete(key)
        for (const field of candidates) {
          field.node.hidden = mode === 'closed' && folded.includes(field)
        }
        if (next.focus === 'trigger') trigger.focus()
        if (next.focus === 'panel') {
          const first = available().find(n => mode === 'docked' ?
            candidates.some(f => f.node.contains(n)) : contains(n))
          first?.focus()
        }
      }
      function layout() {
        const width = bar.clientWidth || doc.defaultView.innerWidth
        const rule = width <= maxWidth ? controlRules.compact : controlRules.wide
        folded = candidates.length > rule.limit ? candidates.slice(rule.keep) : []
        if (folded.length) trigger.setAttribute('aria-controls', folded.map(f => identify(f.node)).join(' '))
        else trigger.removeAttribute('aria-controls')
        apply(folded.length ? 'compact' : 'dock')
        update()
      }
      trigger.addEventListener('click', () => apply('activate'))
      bar.addEventListener('keydown', e => {
        if (e.key !== 'Escape' || e.defaultPrevented || mode !== 'opened') return
        if (e.target !== trigger && !contains(e.target)) return
        e.preventDefault()
        e.stopPropagation()
        apply('escape')
      })
      bar.addEventListener('change', () => queueMicrotask(update))
      const resize = new doc.defaultView.ResizeObserver(() => {
        if (bar.isConnected) layout()
        else resize.disconnect()
      })
      resize.observe(bar)
      queueMicrotask(() => {
        if (!bar.isConnected) return
        layout()
        if (!restore || doc.activeElement !== doc.body) return
        const controls = available()
        const field = controls.find(n => n.dataset.bind && n.dataset.bind === prior.dataset.bind)
        const target = field ?? controls.find(n => n === trigger) ??
          controls.find(n => n.type === 'search') ?? controls[0]
        target?.focus({preventScroll:true})
        if (caret && field && target === field) field.setSelectionRange(...caret)
      })
      return trigger
    }

    // Keep secondary commands in their row. The original handler owns confirmation.
    export function bindRowActions(group, {primary, label = 'More actions'} = {}) {
      const doc = group.ownerDocument
      const row = group.closest('[data-ui-path]') ?? group
      const path = row.dataset.uiPath
      const command = 'button:not([role],[aria-pressed],[aria-checked],[aria-expanded],[aria-haspopup])'
      const nodes = [...group.children].map(node => ({
        node, button:node.matches(command) ? node : node.querySelector(':scope > '+command+':only-child')
      })).filter(p => !p.node.hidden && !p.button?.hidden)
      if (!nodes.some(p => p.button && p.button === primary)) primary = nodes.find(p => p.button)?.button
      const items = nodes.filter(({button}) =>
        controlRules.menu[!button ? 'field' : button === primary ? 'primary' : 'secondary'])
      if (!items.length) return
      const trigger = triggerFor(group, label)
      const menu = doc.createElement('div')
      if (!menu.showPopover) return
      menu.setAttribute('role','menu')
      menu.setAttribute('aria-labelledby',identify(trigger))
      menu.popover = 'auto'
      menu.dataset.uiRowActions = ''
      trigger.setAttribute('aria-haspopup','menu')
      trigger.setAttribute('aria-controls',identify(menu))
      trigger.popoverTargetElement = menu
      const enabled = () => items.map(p => p.button)
        .filter(b => !b.disabled && b.getAttribute('aria-disabled') !== 'true')
      const stack = doc.createElement('div')
      stack.style.display = 'grid'
      menu.append(stack)
      for (const {node,button} of items) {
        button.setAttribute('role','menuitem')
        button.tabIndex = -1
        stack.append(node)
      }
      group.append(trigger,menu)
      // A native popover stays outside scroll clips. The trigger is its implicit anchor.
      if (doc.defaultView.CSS.supports('position-area: bottom')) {
        Object.assign(menu.style, {
          positionArea:'bottom span-left',positionTryFallbacks:'flip-block, flip-inline, flip-block flip-inline',
          inset:'auto',margin:'0',boxSizing:'border-box',overflowWrap:'anywhere',
          maxHeight:'calc((100dvh - anchor-size(height)) / 2)',
          maxWidth:'calc((100dvw + anchor-size(width)) / 2)'
        })
      }
      let mode = 'closed'
      const move = key => {
        const list = enabled(), i = list.indexOf(doc.activeElement)
        const edge = key === 'up' ? i <= 0 : i < 0 || i === list.length - 1
        const to = (edge ? controlRules.edge : controlRules.inside)[key]
        const destination = {first:0,last:list.length-1,previous:i-1,next:i+1}[to]
        list[destination]?.focus()
      }
      const apply = event => {
        const next = controlRules.changes[mode][event].panel
        mode = next.mode
        trigger.setAttribute('aria-expanded',String(mode === 'opened'))
        if (next.focus === 'trigger') trigger.focus({preventScroll:true})
      }
      menu.addEventListener('beforetoggle', e => {
        if (e.newState === 'closed') {
          if (mode === 'opened') apply('leave')
        } else if (enabled().length) apply('activate')
        else e.preventDefault()
      })
      function open(key) {
        if (!menu.matches(':popover-open')) menu.showPopover({source:trigger})
        if (mode !== 'opened') return
        move(key)
      }
      function close() {
        apply('escape')
        menu.hidePopover()
      }
      trigger.disabled = !enabled().length
      trigger.addEventListener('focusout', e => {
        const dialog = e.relatedTarget?.closest('dialog[open]')
        if (!dialog || !path) return
        dialog.addEventListener('close', () => {
          if (trigger.isConnected || dialog.open) return
          if (doc.activeElement !== doc.body && !dialog.contains(doc.activeElement)) return
          const matches = doc.querySelectorAll('[data-ui-path="'+doc.defaultView.CSS.escape(path)+'"]')
          if (matches.length === 1) matches[0].querySelector('[data-ui-trigger][aria-haspopup]')?.focus()
        }, {once:true})
      })
      trigger.addEventListener('click', e => {
        e.preventDefault()
        if (mode === 'opened') close()
        else open('home')
      })
      trigger.addEventListener('keydown', e => {
        if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return
        e.preventDefault()
        open(e.key === 'ArrowUp' ? 'end' : 'home')
      })
      menu.addEventListener('keydown', e => {
        const key = {ArrowDown:'down', ArrowUp:'up', Home:'home', End:'end'}[e.key]
        if (e.defaultPrevented || !key && !['Escape','Tab'].includes(e.key)) return
        if (e.key !== 'Tab') e.preventDefault()
        e.stopPropagation()
        if (key) move(key)
        else close()
      })
      menu.addEventListener('click', e => {
        const button = e.target.closest('[role=menuitem]')
        if (!button) return
        const ready = mode === 'opened' && enabled().includes(button)
        // Focus the visible owner before the actual handler disables its button or opens a dialog.
        if (ready) close()
        if (!ready || !row.isConnected || row.dataset.uiPath !== path ||
            !row.contains(group) || !group.contains(menu) || !menu.contains(button)) {
          e.preventDefault()
          e.stopImmediatePropagation()
        }
      },true)
      menu.addEventListener('focusout', e => {
        if (e.relatedTarget && e.relatedTarget !== trigger && !menu.contains(e.relatedTarget) &&
            mode === 'opened') menu.hidePopover()
      })
      return trigger
    }
}
