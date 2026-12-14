/// Ordered expressions and host capabilities of an interactive page or shell.
package entaxis-ui-surface;

/// A persistent panel and its transient presentation share the same content.
enum PanelMode { docked, closed, opened }

/// A target reports changes to available space separately from user actions.
enum PanelEvent { dock, compact, activate, escape, leave }

/// Logical focus destination after a presentation change.
enum PanelFocus { keep, trigger, panel }

/// Moving focus is a target effect. A dismissal after leaving never steals it back.
struct PanelChange {
    mode: PanelMode,
    focus: PanelFocus,
}

/// The target supplies a named set of controls and application bindings.
struct Profile {
    controls: List<String>,
    bindings: Map<String, List<Int>>,
}

/// A literal or a typed reference to earlier expressions in this component.
struct Term {
    op: String,
    symbol: String,
    args: List<Int>,
    keys: List<String>,
    value: Any,
}

/// A named result or tuple from the application's client.
struct Local {
    names: List<String>,
    source: Int,
}

/// Named component with an ordered graph, local bindings and one root.
struct Component {
    name: String,
    bindings: List<Local>,
    terms: List<Term>,
    root: Int,
}

/// A page and its scoped components share one namespace.
struct Surface {
    area: String,
    id: String,
    main: String,
    name: String,
    views: List<Component>,
}

/// An independent test oracle for an application-specific field component. When a collision uses a
/// formatted draft, conflictCanonical supplies the corresponding wire value.
struct FieldExamples {
    initial: String,
    change: String,
    canonical: String,
    invalid: String?,
    conflict: String?,
    conflictCanonical: String?,
}

/// A field component binds a display hint, a checked input language and optional normalization.
/// Each application owns the format and any cross-record uniqueness rule.
struct InputRule {
    component: String?,
    required: Bool?,
    max: Int,
    limit: Int?,
    mode: String?,
    pattern: String?,
    remove: String?,
    prefix: String?,
    example: String?,
    help: String?,
    message: String,
    duplicate: String?,
    samples: FieldExamples?,
}

/// Inclusive limits on a whole number. A blank is distinct from zero.
struct IntegerRange {
    minimum: Int,
    maximum: Int,
    required: Bool,
    unit: String,
}

/// A control in reading order. Its key is the owner's field name and the form-local identity.
struct FormControl {
    key: String,
    label: String,
    kind: String,
    control: String,
    range: IntegerRange?,
    nullable: Bool?,
}

/// A group addresses members of one record in the loaded document.
struct FormGroup {
    id: String,
    prefix: String,
}

/// Source and public controls of an authored form. Keep owner rules and samples separate.
struct FormLayout {
    owner: String,
    name: String,
    label: String,
    fields: List<FormControl>,
    code: String,
    group: FormGroup?,
}

/// Controls that share the same record-update contract.
struct InputPolicy {
    partial: Bool,
    fields: Map<String, InputRule>,
    layout: FormLayout?,
}

/// A reference to a control or component. The component namespace is local to the surface.
/// References include conditional branches, independent of the currently displayed record.
struct ComponentUse {
    scope: String,
    name: String,
    source: String,
    page: String,
    command: String,
    field: String,
    kind: String?,
    range: IntegerRange?,
    nullable: Bool?,
}

/// A required command member may be an editable scalar, a binding, or an input the form cannot
/// infer. A binding is a declaration, not proof of a runtime value.
struct FormRequirements {
    known: Bool,
    controls: List<String>,
    bindings: List<String>,
    unresolved: List<String>,
}

/// Apply only transformations the owner declares for submitted fields.
enum RecordNormalization { trim, labels, lowercaseLabels }

/// A collection can have generated member keys or an owner-defined order. On replacement an edit
/// must start from a complete, current copy, including when clearing the last member.
struct RecordCollection {
    ordered: Bool,
    generated: String?,
    replace: Bool?,
}

/// A named collection and the record view used by its editor. Empty operation names mean
/// unavailable. The map key in a record can differ from an operation's identity parameter.
struct RecordStore {
    rows: String,
    detail: String,
    key: String,
    parameter: String,
    parent: String,
    create: String,
    edit: String,
    remove: String,
    normalize: Map<String, RecordNormalization>?,
    writable: List<String>?,
    collections: Map<String, RecordCollection>?,
}

/// Creation takes its identity from the answer. An edit must preserve the identity submitted by the
/// caller. A parent scopes the read independently from the child's key.
struct RecordCheck {
    view: String,
    key: String,
    parameter: String,
    lookup: String,
    parent: String,
    created: Bool,
    normalize: Map<String, RecordNormalization>?,
    writable: List<String>?,
    collections: Map<String, RecordCollection>?,
}

/// Invalid or ambiguous associations never yield a partial plan.
struct RecordChecks {
    valid: Bool,
    bindings: Map<String, RecordCheck>,
}

/// Project the original values to check before a destructive replacement. A create has no existing
/// record. On edits an explicit empty list clears it, but an absent list is unsafe.
struct RecordPrecondition {
    valid: Bool,
    needsRead: Bool,
    input: Map<String, Any>,
}

/// A filter group occupies one position even if several of its fields are bound. Search, pinned
/// fields and reset stay outside the disclosure.
struct FilterLayout {
    limit: Int,
    keep: Int,
}

/// A row editor, a toggle or an upload keeps its native interaction. Only secondary commands belong
/// in a menu.
enum RowPart { primary, secondary, field }

/// Movement among enabled commands, with wrapping at either end.
enum MenuKey { up, down, home, end }

/// The target resolves the destination against the current list of enabled items.
enum MenuMove { first, last, previous, next }

/// Stable parts of a pager across page and page-size changes.
enum PagerControl { previous, next, size }

/// Project all finite control decisions once. The host supplies the available space, the rendered
/// controls and the state of their bindings.
struct DisclosurePolicy {
    compact_max_width: Int,
    compact: FilterLayout,
    wide: FilterLayout,
    menu: Map<String, Bool>,
    edge: Map<String, MenuMove>,
    inside: Map<String, MenuMove>,
    changes: Map<String, Map<String, Map<String, PanelChange>>>,
}

/// A duplicate refusal names a control only when exactly one submitted value can explain it. An
/// empty field asks the application for form-level feedback. No eligible value returns null.
fn duplicate_feedback(policy: InputPolicy, input: Map<String, Any>) -> Any {
    let candidates = filter(
        keys(policy.fields),
        |k| default(policy.fields[k].duplicate, "") != "" && has(input, k)
            && type_of(input[k]) == "string"
            && trim(input[k]) != "",
    );
    if len(candidates) == 1 {
        let field = candidates[0];
        {field: field, message: policy.fields[field].duplicate}
    } else if len(candidates) == 0 {
        null
    } else {
        {field: "", message: ""}
    }
}

/// A write projection lists only data fields. Identity and parent parameters travel separately.
fn record_fields_valid(store: RecordStore) -> Bool {
    let fields = default(store.writable, []);
    let normalize = default(store.normalize, {});
    let collections = default(store.collections, {});
    let policies = keys(normalize) + keys(collections);
    (default(store.writable, null) == null
        || len(fields) > 0 && len(set(fields)) == len(fields)
            && all(policies, |k| contains(fields, k)))
        && all(
            fields + policies,
            |k| surface_symbol(k) && !contains([store.key, store.parameter, store.parent], k),
        )
        && all(
            entries(collections),
            |entry| {
                let policy = entry.value;
                let generated = default(policy.generated, "");
                (default(policy.generated, null) == null || surface_symbol(generated))
                    && (!default(policy.replace, false) || store.edit == ""
                        || store.parent != store.key)
                    && (!has(normalize, entry.key)
                        || generated == "" && normalize[entry.key] != "trim")
            },
        )
}

/// Use only explicit record associations. A list without a detail view cannot prove a save. The
/// target may bind the detail's lookup parameter to a different name.
fn record_checks(stores: List<RecordStore>) -> RecordChecks {
    let names = filter(flatten(map(stores, |s| [s.create, s.edit, s.remove])), |n| n != "");
    let bound = filter(stores, |s| s.detail != "");
    let valid = len(names) == len(set(names)) && all(
        bound,
        |s| s.rows != "" && s.rows != s.detail && surface_symbol(s.key)
            && surface_symbol(s.parameter)
            && record_fields_valid(s)
            && (s.parent == "" || s.parent != s.parameter && surface_symbol(s.parent)),
    );
    let ops = flatten(
        map(
            bound,
            |s| map(
                filter([s.create, s.edit], |n| n != ""),
                |n| {
                    let base: RecordCheck = {
                        view: s.detail,
                        key: s.key,
                        parameter: s.parameter,
                        lookup: s.parameter,
                        parent: s.parent,
                        created: n == s.create,
                        normalize: default(s.normalize, {}),
                    };
                    let rule = if len(default(s.writable, [])) == 0 {
                        base
                    } else {
                        merge(base, {writable: s.writable})
                    };
                    let binding = if len(keys(default(s.collections, {}))) == 0 {
                        rule
                    } else {
                        merge(rule, {collections: s.collections})
                    };
                    [n, binding]
                },
            ),
        ),
    );
    {valid: valid, bindings: if valid { from_entries(ops) } else { {} }}
}

examples record_checks {
    case(
        [
            {
                rows: "books",
                detail: "book",
                key: "id",
                parameter: "id",
                parent: "",
                create: "add",
                edit: "revise",
                remove: "erase",
            },
        ],
    ) => {
             valid: true,
             bindings: {
                 add: {
                     view: "book",
                     key: "id",
                     parameter: "id",
                     lookup: "id",
                     parent: "",
                     created: true,
                     normalize: {},
                 },
                 revise: {
                     view: "book",
                     key: "id",
                     parameter: "id",
                     lookup: "id",
                     parent: "",
                     created: false,
                     normalize: {},
                 },
             },
         };
    case(
        [
            {
                rows: "books",
                detail: "",
                key: "id",
                parameter: "id",
                parent: "",
                create: "add",
                edit: "",
                remove: "",
            },
        ],
    ) => {valid: true, bindings: {}};
    case(
        [
            {
                rows: "books",
                detail: "book",
                key: "id",
                parameter: "id",
                parent: "",
                create: "save",
                edit: "save",
                remove: "",
            },
        ],
    ) => {valid: false, bindings: {}};
    case(
        [
            {
                rows: "books",
                detail: "book",
                key: "id",
                parameter: "id",
                parent: "id",
                create: "add",
                edit: "",
                remove: "",
            },
        ],
    ) => {valid: false, bindings: {}};
}

/// Child identities assigned by the owner are neither writes nor user-editable values.
fn record_content(items: List<Any>, key: String) -> List<Any> {
    if key == "" {
        items
    } else {
        map(items, |item| if type_of(item) == "map" { remove(item, key) } else { item })
    }
}

/// Prepare the one input shared by the write and its subsequent check. Do not synthesize missing
/// fields of a partial edit. The service remains responsible for input validation.
fn record_input(rule: RecordCheck, input: Any) -> Any {
    let fields = default(rule.writable, []);
    let keep = fields + [rule.parent] + (if rule.created { [] } else { [rule.parameter] });
    let projected = if len(fields) == 0 {
        input
    } else {
        from_entries(
            map(
                filter(entries(input), |e| e.key != "" && contains(keep, e.key)),
                |e| [e.key, e.value],
            ),
        )
    };
    let normalized = fold(
        entries(default(rule.normalize, {})),
        projected,
        |request, field| {
            let value = default(request[field.key], null);
            if field.value == "trim" && type_of(value) == "string" {
                put(request, field.key, trim(value))
            } else if contains(["labels", "lowercaseLabels"], field.value)
                && type_of(value) == "list"
                && all(value, |v| type_of(v) == "string") {
                let parts = map(
                    filter(value, |v| trim(v) != ""),
                    |v| if field.value == "labels" { trim(v) } else { lower(v) },
                );
                let indices = filter(range(len(parts)), |i| index_of(parts, parts[i]) == i);
                put(request, field.key, map(indices, |i| parts[i]))
            } else {
                request
            }
        },
    );
    fold(
        entries(default(rule.collections, {})),
        normalized,
        |request, entry| {
            let value = default(request[entry.key], null);
            let key = default(entry.value.generated, "");
            if key != "" && type_of(value) == "list" {
                put(request, entry.key, record_content(value, key))
            } else {
                request
            }
        },
    )
}

examples record_input {
    case(
        {
            view: "item",
            key: "id",
            parameter: "id",
            lookup: "id",
            parent: "",
            created: true,
            normalize: {title: "trim", tags: "labels"},
        },
        {title: " A ", tags: ["b", " a ", "", "b"]},
    ) => {title: "A", tags: ["b", "a"]};
    case(
        {
            view: "item",
            key: "id",
            parameter: "id",
            lookup: "id",
            parent: "",
            created: false,
            normalize: {title: "trim", tags: "labels"},
        },
        {id: 1, tags: []},
    ) => {id: 1, tags: []};
}

/// A record key is opaque text or a whole number. A zero key is valid.
fn record_identity(value: Any) -> Bool {
    type_of(value) == "string" && trim(value) != ""
        || type_of(value) == "number" && value == floor(value)
}

/// Every returned child has a distinct owner key. No other member is ignored.
fn record_members(items: Any, key: String, observed: Bool) -> Bool {
    type_of(items) == "list"
        && (key == ""
            || all(
                items,
                |row| type_of(row) == "map" && len(keys(remove(row, key))) > 0
                    && (!observed || has(row, key) && record_identity(row[key])),
            )
                && (!observed || len(set(pluck(items, key))) == len(items)))
}

/// Unordered comparison preserves multiplicity, explicit nulls and every nested value.
fn record_collection_matches(policy: RecordCollection, expected: Any, observed: Any) -> Bool {
    let key = default(policy.generated, "");
    if !record_members(expected, key, false) || !record_members(observed, key, true)
        || len(expected) != len(observed) {
        false
    } else {
        let before = record_content(expected, key);
        let after = record_content(observed, key);
        before == after
            || !policy.ordered && all(
                set(before),
                |item| len(filter(before, |v| v == item)) == len(filter(after, |v| v == item)),
            )
    }
}

examples record_collection_matches {
    case(
        {ordered: false, generated: "id"},
        [{qty: 1}, {qty: 2}],
        [{id: 0, qty: 2}, {id: 1, qty: 1}],
    ) => true;
    case(
        {ordered: true, generated: "id"},
        [{qty: 1}, {qty: 2}],
        [{id: 0, qty: 2}, {id: 1, qty: 1}],
    ) => false;
    case(
        {ordered: false, generated: "id"},
        [{qty: 1}, {qty: 1}],
        [{id: 0, qty: 1}, {id: 0, qty: 1}],
    ) => false;
    case({ordered: false, generated: "id"}, [{qty: 1}], [{qty: 1}]) => false;
    case({ordered: false}, [1, 2, 1], [1, 2, 2]) => false;
    case({ordered: false}, [{field: null}, {n: 2}], [{n: 2}, {}]) => false;
    case({ordered: false}, [], []) => true;
}

/// Validate the projected request and retrieve any replacement baseline the owner must confirm.
fn record_precondition(rule: RecordCheck, request: Any, baseline: Any) -> RecordPrecondition {
    let policies = entries(default(rule.collections, {}));
    let replacing = filter(policies, |e| !rule.created && default(e.value.replace, false));
    let check = len(replacing) > 0;
    let valid = type_of(request) == "map" && all(
        policies,
        |e| !has(request, e.key) || record_members(
            request[e.key],
            default(e.value.generated, ""),
            false,
        ),
    )
        && (!check
            || type_of(baseline) == "map" && has(baseline, rule.key)
                && has(request, rule.parameter)
                && request[rule.parameter] == baseline[rule.key]
                && record_identity(baseline[rule.key])
                && all(
                    keys(request),
                    |k| k == rule.parameter || k == rule.parent || has(baseline, k),
                )
                && (rule.parent == ""
                    || has(request, rule.parent) && record_identity(request[rule.parent])
                        && rule.parent != rule.key
                        && has(baseline, rule.parent)
                        && request[rule.parent] == baseline[rule.parent])
                && all(
                    replacing,
                    |e| has(request, e.key) && has(baseline, e.key)
                        && record_members(baseline[e.key], default(e.value.generated, ""), true),
                ));
    let input = if valid && check {
        let params = filter([rule.parameter, rule.parent], |k| k != "");
        let compared = filter(keys(request), |k| !contains(params, k));
        from_entries(map(params, |k| [k, request[k]]) + map(compared, |k| [k, baseline[k]]))
    } else {
        {}
    };
    {valid: valid, needsRead: valid && check, input: input}
}

examples record_precondition {
    case(
        {
            view: "book",
            key: "id",
            parameter: "book",
            lookup: "id",
            parent: "shelf",
            created: false,
            collections: {parts: {ordered: false, generated: "key", replace: true}},
        },
        {book: "b", shelf: "a", parts: [], title: "Revised"},
        {id: "b", shelf: "a", title: "First", parts: [{key: 1, page: 8}], metadata: 12},
    ) => {
             valid: true,
             needsRead: true,
             input: {shelf: "a", book: "b", title: "First", parts: [{key: 1, page: 8}]},
         };
    case(
        {
            view: "book",
            key: "id",
            parameter: "book",
            lookup: "id",
            parent: "",
            created: false,
            collections: {parts: {ordered: false, replace: true}},
        },
        {book: "b"},
        {id: "b", parts: []},
    ) => {valid: false, needsRead: false, input: {}};
}

/// Check one fresh, scoped owner observation. Unsubmitted members of a partially edited record may
/// have changed concurrently. Missing fields are distinct from explicit nulls.
fn record_matches(rule: RecordCheck, input: Any, answer: Any, rows: List<Any>) -> Bool {
    let id = if rule.created {
        default(answer[rule.key], null)
    } else {
        default(input[rule.parameter], null)
    };
    let skip = if rule.created { [rule.parent] } else { [rule.parent, rule.parameter] };
    let row = if len(rows) == 1 { rows[0] } else { null };
    let collections = default(rule.collections, {});
    type_of(input) == "map" && type_of(row) == "map" && record_identity(id)
        && (rule.parent == "" || has(input, rule.parent) && record_identity(input[rule.parent]))
        && has(row, rule.key)
        && row[rule.key] == id
        && default(answer.success, true) != false
        && default(answer.ok, true) != false
        && (rule.parent == "" || rule.parent == rule.key || !has(row, rule.parent)
            || row[rule.parent] == input[rule.parent])
        && (type_of(answer) != "map" || !has(answer, rule.key) || answer[rule.key] == id)
        && all(
            entries(input),
            |e| e.key != "" && contains(skip, e.key)
                || surface_symbol(e.key) && has(row, e.key)
                    && (if has(collections, e.key) {
                        record_collection_matches(collections[e.key], e.value, row[e.key])
                    } else {
                        row[e.key] == e.value
                    }),
        )
}

examples record_matches {
    case(
        {view: "book", key: "id", parameter: "id", lookup: "id", parent: "", created: true},
        {rank: 0, available: false},
        {id: "b"},
        [{id: "b", rank: 0, available: false}],
    ) => true;
    case(
        {view: "book", key: "id", parameter: "id", lookup: "id", parent: "", created: true},
        {rank: 0},
        {id: "b"},
        [],
    ) => false;
    case(
        {view: "book", key: "id", parameter: "book", lookup: "book", parent: "id", created: false},
        {id: "parent", book: "b", title: "New"},
        null,
        [{id: "b", title: "New", editions: 3}],
    ) => true;
    case(
        {view: "book", key: "id", parameter: "id", lookup: "id", parent: "", created: false},
        {id: "b", rank: null},
        null,
        [{id: "b"}],
    ) => false;
    case(
        {view: "book", key: "id", parameter: "id", lookup: "id", parent: "", created: false},
        {id: "b", rank: 1},
        {id: "a"},
        [{id: "b", rank: 1}],
    ) => false;
}

/// Resizing inside one layout preserves the current choice.
fn panel_change(mode: PanelMode, event: PanelEvent) -> PanelChange {
    if event == "dock" {
        {mode: "docked", focus: "keep"}
    } else if mode == "docked" {
        {mode: if event == "compact" { "closed" } else { "docked" }, focus: "keep"}
    } else if event == "activate" && mode == "closed" {
        {mode: "opened", focus: "panel"}
    } else if mode == "opened" && event != "compact" {
        {mode: "closed", focus: if event == "leave" { "keep" } else { "trigger" }}
    } else {
        {mode: mode, focus: "keep"}
    }
}

examples panel_change {
    case("docked", "compact") => {mode: "closed", focus: "keep"};
    case("closed", "activate") => {mode: "opened", focus: "panel"};
    case("opened", "compact") => {mode: "opened", focus: "keep"};
    case("opened", "activate") => {mode: "closed", focus: "trigger"};
    case("opened", "escape") => {mode: "closed", focus: "trigger"};
    case("opened", "leave") => {mode: "closed", focus: "keep"};
    case("opened", "dock") => {mode: "docked", focus: "keep"};
    case("docked", "escape") => {mode: "docked", focus: "keep"};
    case("closed", "escape") => {mode: "closed", focus: "keep"};
}

/// Project the finite policy once for targets that operate without an interpreter.
fn panel_transitions() -> Map<String, Map<String, PanelChange>> {
    let modes: List<PanelMode> = decl("type:entaxis-ui-surface/PanelMode").enum;
    let events: List<PanelEvent> = decl("type:entaxis-ui-surface/PanelEvent").enum;
    from_entries(map(modes, |m| [m, from_entries(map(events, |e| [e, panel_change(m, e)]))]))
}

/// Wide bars retain their first three unpinned fields when a fifth needs more space.
fn filter_layout(compact: Bool) -> FilterLayout {
    if compact { {limit: 0, keep: 0} } else { {limit: 4, keep: 3} }
}

/// Where a command lives is independent of its enabled state and its confirmation.
fn row_in_menu(part: RowPart) -> Bool {
    part == "secondary"
}

/// Use the edge in the direction of travel.
fn menu_move(key: MenuKey, at_edge: Bool) -> MenuMove {
    if key == "home" || key == "down" && at_edge {
        "first"
    } else if key == "end" || key == "up" && at_edge {
        "last"
    } else if key == "down" {
        "next"
    } else {
        "previous"
    }
}

/// Keep focus on the invoker when available. At an endpoint prefer the reverse direction. If a
/// refresh leaves only one page, the size control can still accept focus.
fn pager_focus(invoked: PagerControl) -> List<PagerControl> {
    if invoked == "next" {
        ["next", "previous", "size"]
    } else if invoked == "previous" {
        ["previous", "next", "size"]
    } else {
        ["size"]
    }
}

examples pager_focus {
    case("next") => ["next", "previous", "size"];
    case("previous") => ["previous", "next", "size"];
    case("size") => ["size"];
}

/// Targets choose the first available control in the same pager.
fn pager_policy() -> Map<String, List<PagerControl>> {
    let parts: List<PagerControl> = decl("type:entaxis-ui-surface/PagerControl").enum;
    from_entries(map(parts, |part| [part, pager_focus(part)]))
}

/// Resizing must transfer focus before hiding its current owner. Leaving a menu after Tab or a
/// pointer dismissal must respect the new destination.
fn disclosure_change(mode: PanelMode, event: PanelEvent, current: PanelFocus) -> PanelChange {
    let next = panel_change(mode, event);
    if event == "compact" && next.mode == "closed" && current == "panel" {
        {mode: next.mode, focus: "trigger"}
    } else if next.mode == "docked" && current == "trigger" {
        {mode: next.mode, focus: "panel"}
    } else {
        next
    }
}

examples disclosure_change {
    case("docked", "compact", "panel") => {mode: "closed", focus: "trigger"};
    case("closed", "dock", "trigger") => {mode: "docked", focus: "panel"};
    case("opened", "compact", "panel") => {mode: "opened", focus: "keep"};
    case("opened", "escape", "panel") => {mode: "closed", focus: "trigger"};
    case("opened", "leave", "panel") => {mode: "closed", focus: "keep"};
}

/// Derive each table from the same enum used for model exploration.
fn disclosure_policy() -> DisclosurePolicy {
    let modes: List<PanelMode> = decl("type:entaxis-ui-surface/PanelMode").enum;
    let events: List<PanelEvent> = decl("type:entaxis-ui-surface/PanelEvent").enum;
    let focus: List<PanelFocus> = decl("type:entaxis-ui-surface/PanelFocus").enum;
    let keys: List<MenuKey> = decl("type:entaxis-ui-surface/MenuKey").enum;
    let parts: List<RowPart> = decl("type:entaxis-ui-surface/RowPart").enum;
    {
        compact_max_width: 600,
        compact: filter_layout(true),
        wide: filter_layout(false),
        menu: from_entries(map(parts, |p| [p, row_in_menu(p)])),
        edge: from_entries(map(keys, |k| [k, menu_move(k, true)])),
        inside: from_entries(map(keys, |k| [k, menu_move(k, false)])),
        changes: from_entries(
            map(
                modes,
                |m| [
                    m,
                    from_entries(
                        map(
                            events,
                            |e| [e, from_entries(map(focus, |f| [f, disclosure_change(m, e, f)]))],
                        ),
                    ),
                ],
            ),
        ),
    }
}

/// Restrict names that can be resolved by a target.
fn surface_symbol(name: String) -> Bool {
    matches_regex(name, "^[a-zA-Z_][a-zA-Z_0-9]*$")
        && !contains(["__proto__", "constructor", "prototype"], name)
}

/// A display or identity field must be a nonblank string. Preserve the original value, including
/// whitespace, to avoid changing the identity. Never stringify a missing field.
fn surface_nonempty_text(value: Any) -> String? {
    if type_of(value) == "string" && trim(value) != "" && !contains(value, "[object Object]") {
        value
    } else {
        null
    }
}

examples surface_nonempty_text {
    case(" history ") => " history ";
    case("   ") => null;
    case(null) => null;
    case(false) => null;
    case(0) => null;
    case({label: "One"}) => null;
    case(["One"]) => null;
    case("Selected [object Object] today") => null;
}

/// Validate the operand count and named capabilities before evaluation.
fn surface_arity(term: Term, profile: Profile) -> Bool {
    let n = len(term.args);
    let op = term.op;
    if op == "control" {
        contains(profile.controls, term.symbol) && len(term.keys) <= n
            && len(set(term.keys)) == len(term.keys)
    } else if op == "binding" {
        contains(default(profile.bindings[term.symbol], []), n)
    } else if op == "record" {
        let fields = filter(term.keys, |k| k != "");
        len(term.keys) == n && len(set(fields)) == len(fields)
    } else if op == "list" {
        true
    } else if op == "nonempty_text" {
        n == 1 && term.symbol == "" && term.keys == []
    } else if op == "field" {
        n == 1 && surface_symbol(term.symbol)
    } else if op == "slot" {
        n == 1 && (term.symbol == "" || surface_symbol(term.symbol))
    } else {
        default(
            {
                literal: 0,
                missing: 0,
                reference: 0,
                not: 1,
                if: 3,
                different: 2,
                or: 2,
                fallback: 2,
            }[op],
            -1,
        )
            == n
    }
}

/// Each visible root belongs to exactly one scope.
fn surface_view(view: Component, profile: Profile) -> Bool {
    let size = len(view.terms);
    let names = flatten(map(view.bindings, |b| b.names));
    let slots = pluck(filter(view.terms, |t| t.op == "slot" && t.symbol != ""), "symbol");
    surface_symbol(view.name) && size > 0 && size <= 4096 && view.root == size - 1
        && view.terms[view.root].op == "control"
        && len(set(names)) == len(names)
        && all(names, |k| surface_symbol(k))
        && all(
            range(len(view.bindings)),
            |i| {
                let source = view.bindings[i].source;
                source >= 0 && source < view.root
                    && (i == 0 || view.bindings[i - 1].source < source)
            },
        )
        && all(
            range(size),
            |i| {
                let term = view.terms[i];
                if term.op == "literal" && term.keys == [] {
                    term.args == []
                } else {
                    surface_term(term, i, profile, view.bindings, slots)
                }
            },
        )
        && all(set(slots), |s| !contains(names, s) && surface_captured(view, s))
}

/// A row parameter may only escape through the function that binds it.
fn surface_captured(view: Component, name: String) -> Bool {
    let free = fold(
        view.terms,
        [],
        |seen, term| {
            let bound = term.op == "slot" && term.symbol == name;
            let used = term.op == "reference" && term.symbol == name;
            append(seen, used || !bound && any(term.args, |i| seen[i]))
        },
    );
    !free[view.root] && !any(view.bindings, |b| free[b.source])
}

/// Expressions can only depend on earlier entries in their scope.
fn surface_term(term: Term, i: Int, profile: Profile, locals: List<Local>,
    slots: List<String>) -> Bool {
    surface_arity(term, profile) && all(term.args, |x| x >= 0 && x < i)
        && (term.op != "reference" || contains(slots, term.symbol)
            || any(locals, |b| b.source < i && contains(b.names, term.symbol)))
        && !any(term.keys, |k| contains(["__proto__", "constructor", "prototype"], k))
}

/// Local component edges must form a directed acyclic graph.
fn surface_closed(views: List<Component>, controls: List<String>) -> Bool {
    let graph = map(
        views,
        |v| {name: v.name, needs: set(pluck(filter(v.terms, |t| t.op == "control"), "symbol"))},
    );
    let reached = fold(
        range(len(views)),
        controls,
        |seen, i| seen + pluck(
            filter(graph, |v| !contains(seen, v.name) && all(v.needs, |k| contains(seen, k))),
            "name",
        ),
    );
    all(views, |v| contains(reached, v.name))
}

/// Check every component of a page against the target.
fn surface_valid(surface: Surface, profile: Profile) -> Bool {
    let names = pluck(surface.views, "name");
    let controls = profile.controls + names;
    let known = {controls: controls, bindings: profile.bindings};
    surface_symbol(surface.area) && surface_symbol(surface.name)
        && matches_regex(surface.id, "^[a-zA-Z0-9_][a-zA-Z0-9_.-]*$")
        && contains(names, surface.main)
        && len(names) <= 128
        && len(set(controls)) == len(controls)
        && all(surface.views, |v| surface_view(v, known))
        && surface_closed(surface.views, profile.controls)
}

/// Work only with statically named fields. Lists, toggles, and custom editors need their own rules.
/// A required boolean can be false and a list may be empty.
fn requirement_control(f: Any) -> Bool {
    let choice = default(f.choice, {});
    !contains([false, "false"], default(f.visible, true)) && default(f.binds, "") == ""
        && contains(
            ["text", "number", "duration", "date", "secret", "search", "choice"],
            default(f.as, "text"),
        )
        && default(choice.multiple, false) == false
}

/// Plain fields, groups, tabs and tab groups share their enclosing command unless a section
/// declares its own. Nested forms are projected separately by the importer.
fn input_sections(form: Any) -> List<Any> {
    let command = default(form.does, "");
    let sections = [form] + default(form.tabs, []);
    flatten(
        map(
            sections,
            |s| {
                let own = default(s.does, command);
                let children = [s] + default(s.groups, []);
                filter(children, |g| default(g.does, own) == command)
            },
        ),
    )
}

/// Classify each mandatory input once. Missing metadata stays distinct from a command known to have
/// no mandatory inputs.
fn form_requirements(form: Any, inputs: Map<String, List<String>>) -> FormRequirements {
    let command = default(form.does, "");
    let known = command != "" && has(inputs, command);
    let mandatory = if known { inputs[command] } else { [] };
    let fields = flatten(
        map(
            input_sections(form),
            |s| if type_of(default(s.fields, null)) == "list" {
                map(s.fields, |f| if type_of(f) == "string" { {field: f} } else { f })
            } else {
                []
            },
        ),
    );
    let controls = filter(
        mandatory,
        |k| any(fields, |f| default(f.field, "") == k && requirement_control(f)),
    );
    let bindings = filter(
        mandatory,
        |k| !contains(controls, k) && any(
            fields,
            |f| default(f.field, "") == k && default(f.binds, "") != "",
        ),
    );
    {
        known: known,
        controls: controls,
        bindings: bindings,
        unresolved: filter(mandatory, |k| !contains(controls, k) && !contains(bindings, k)),
    }
}

examples form_requirements {
    case(
        {
            does: "save",
            fields: [{field: "id", binds: "params.id"}, {field: "on", as: "toggle"}],
            tabs: [{fields: [{field: "count", as: "number"}]}],
        },
        {save: ["id", "count", "on", "parts"]},
    ) => {known: true, controls: ["count"], bindings: ["id"], unresolved: ["on", "parts"]};
    case({does: "missing"}, {}) => {known: false, controls: [], bindings: [], unresolved: []};
    case({does: "edit"}, {edit: []}) => {known: true, controls: [], bindings: [], unresolved: []};
}

/// Preserve authored constraints and every non-field attribute. Do not copy service declarations or
/// example data to the target.
fn require_section(section: Any, command: String, inputs: Map<String, List<String>>) -> Any {
    let own = default(section.does, command);
    if own == "" || !has(inputs, own) || type_of(default(section.fields, null)) != "list" {
        section
    } else {
        put(
            section,
            "fields",
            map(
                section.fields,
                |f| {
                    let item = if type_of(f) == "string" { {field: f} } else { f };
                    if contains(inputs[own], default(item.field, "")) && requirement_control(item) {
                        put(item, "required", true)
                    } else {
                        f
                    }
                },
            ),
        )
    }
}

/// Apply a section's input contract to its own controls and groups.
fn require_groups(section: Any, command: String, inputs: Map<String, List<String>>) -> Any {
    let own = default(section.does, command);
    let result = require_section(section, own, inputs);
    if type_of(default(section.groups, null)) == "list" {
        put(result, "groups", map(section.groups, |g| require_section(g, own, inputs)))
    } else {
        result
    }
}

/// Project the owner's mandatory command inputs before compiling a form.
fn form_with_requirements(form: Any, inputs: Map<String, List<String>>) -> Any {
    let command = default(form.does, "");
    let result = require_groups(form, command, inputs);
    if type_of(default(form.tabs, null)) == "list" {
        put(result, "tabs", map(form.tabs, |t| require_groups(t, command, inputs)))
    } else {
        result
    }
}

examples form_with_requirements {
    case(
        {
            does: "new",
            fields: [
                "label",
                {field: "title", required: false},
                {field: "stamp", binds: "params.id"},
            ],
        },
        {new: ["title", "stamp"]},
    ) => {
             does: "new",
             fields: [
                 "label",
                 {field: "title", required: true},
                 {field: "stamp", binds: "params.id"},
             ],
         };
    case(
        {does: "edit", fields: [{field: "label", required: true}, "title"]},
        {new: ["title"], edit: []},
    ) => {does: "edit", fields: [{field: "label", required: true}, "title"]};
    case(
        {
            does: "new",
            groups: [{fields: ["title"]}],
            tabs: [{does: "edit", groups: [{fields: ["title", "count"]}]}],
        },
        {new: ["title"], edit: ["count"]},
    ) => {
             does: "new",
             groups: [{fields: [{field: "title", required: true}]}],
             tabs: [
                 {does: "edit", groups: [{fields: ["title", {field: "count", required: true}]}]},
             ],
         };
    case(
        {
            does: "a",
            fields: [
                {field: "x", as: "toggle"},
                {field: "y", visible: false},
                {field: "z", choice: {multiple: true}},
            ],
        },
        {a: ["x", "y", "z"]},
    ) => {
             does: "a",
             fields: [
                 {field: "x", as: "toggle"},
                 {field: "y", visible: false},
                 {field: "z", choice: {multiple: true}},
             ],
         };
}

/// The web projection never needs the test oracle.
fn public_inputs(policies: Map<String, InputPolicy>) -> Any {
    from_entries(
        map(
            entries(policies),
            |p| [
                p.key,
                {
                    partial: p.value.partial,
                    fields: from_entries(
                        map(
                            entries(p.value.fields),
                            |f| [
                                f.key,
                                from_entries(filter(entries(f.value), |e| e.key != "samples")),
                            ],
                        ),
                    ),
                },
            ],
        ),
    )
}

/// A labels control supplies its parsed items. Preserve their order until the owner normalizes
/// them.
fn valid_labels(rule: InputRule, labels: List<String>) -> Bool {
    default(rule.limit, 0) > 0 && len(labels) <= rule.limit
        && (!default(rule.required, false) || len(labels) > 0)
        && all(labels, |item| trim(item) != "" && len(item) <= rule.max)
}

examples valid_labels {
    case({limit: 2, max: 2, message: "Invalid"}, ["hi", "🌿"]) => true;
    case({limit: 2, max: 2, message: "Invalid"}, ["hey"]) => false;
    case({limit: 2, max: 2, message: "Invalid"}, ["a", "b", "c"]) => false;
    case({limit: 2, max: 2, message: "Invalid", required: true}, []) => false;
}

/// Canonical input for single-line fields. Null refuses the draft. Empty means clear.
fn normalized_input(rule: InputRule, raw: String) -> String? {
    let value = trim(raw);
    let pattern = default(rule.pattern, "");
    let remove = default(rule.remove, "");
    if value == "" {
        if default(rule.required, false) { null } else { "" }
    } else if len(value) > rule.max || pattern != "" && !matches_regex(value, pattern) {
        null
    } else {
        default(rule.prefix, "")
            + (if remove != "" { regex_replace(value, remove, "") } else { value })
    }
}

examples normalized_input {
    case({max: 4, message: "Too long"}, "  A  ") => "A";
    case({max: 4, message: "Too long"}, "12345") => null;
    case({max: 4, message: "Required", required: true}, "  ") => null;
    case({max: 4, message: "Optional"}, "  ") => "";
    case(
        {max: 5, message: "Digits", pattern: "^[0-9 -]+$", remove: "[ -]", prefix: "REF-"},
        "1 2-3",
    ) => "REF-123";
}

/// Locate statically bound commands on a control. Computed expressions are never executed here.
fn surface_command(view: Component, term: Term) -> String {
    let i = index_of(term.keys, "does");
    if i < 0 {
        ""
    } else {
        let binding = view.terms[term.args[i]];
        if binding.op == "literal" && type_of(binding.value) == "string" {
            binding.value
        } else {
            ""
        }
    }
}

/// Read only the public fields of a composed group. The browser and inspector see the same order.
fn surface_group(view: Component, term: Term) -> FormLayout? {
    let i = index_of(term.keys, "groups");
    if term.symbol != "Form" || i < 0 {
        null
    } else {
        let operand = view.terms[term.args[i]];
        let groups = operand.value;
        if operand.op != "literal" || type_of(groups) != "list" || len(groups) != 1
            || default(groups[0].composition.name, "") == "" {
            null
        } else {
            let g = groups[0];
            {
                code: "",
                name: g.composition.name,
                owner: g.composition.owner,
                label: g.label,
                group: {id: g.name, prefix: g.composition.prefix},
                fields: map(
                    g.fields,
                    |f| {
                        let item = {key: f.name, control: f.component, kind: f.as, label: f.label};
                        if has(f, "range") {
                            merge(item, {range: f.range})
                        } else if has(f, "nullable") {
                            merge(item, {nullable: f.nullable})
                        } else {
                            item
                        }
                    },
                ),
            }
        }
    }
}

/// The inspector receives only the field path and the public input contract.
fn group_reference(ref: ComponentUse, prefix: String, f: FormControl) -> ComponentUse {
    merge(
        ref,
        {
            scope: "fields",
            name: f.control,
            field: prefix + "." + f.key,
            kind: f.kind,
            range: default(f.range, null),
            nullable: default(f.nullable, null),
        },
    )
}

/// Keep unused declarations alongside references so the inspector can show both.
fn surface_library(units: List<Surface>, profile: Profile,
    policies: Map<String, InputPolicy>) -> Any {
    let pages = map(
        units,
        |unit| {
            let scope = unit.area + "/" + unit.id;
            let names = pluck(unit.views, "name");
            let root = {
                scope: scope,
                name: unit.main,
                source: "Entry",
                page: scope,
                command: "",
                field: "",
            };
            let uses = flatten(
                map(
                    unit.views,
                    |v| map(
                        filter(v.terms, |t| t.op == "control"),
                        |t| {
                            let command = surface_command(v, t);
                            let bindings = if has(policies, command) {
                                entries(policies[command].fields)
                            } else {
                                []
                            };
                            let ref = {
                                scope: if contains(names, t.symbol) { scope } else { "controls" },
                                name: t.symbol,
                                source: v.name,
                                page: scope,
                                command: command,
                                field: "",
                            };
                            let group = surface_group(v, t);
                            let layout = default(group, default(policies[command].layout, null));
                            let composed = if t.symbol == "Form" && layout != null
                                && layout.code == "" {
                                [merge(ref, {scope: layout.owner, name: layout.name})]
                            } else {
                                []
                            };
                            let fields = if group != null {
                                map(group.fields, |f| group_reference(ref, group.group.prefix, f))
                            } else {
                                map(
                                    filter(bindings, |f| default(f.value.component, "") != ""),
                                    |f| merge(
                                        ref,
                                        {scope: "fields", name: f.value.component, field: f.key},
                                    ),
                                )
                            };
                            {refs: [ref] + composed + fields, group: group}
                        },
                    ),
                ),
            );
            {
                page: {scope: scope, names: names, refs: [root] + flatten(pluck(uses, "refs"))},
                groups: filter(pluck(uses, "group"), |g| g != null),
            }
        },
    );
    let layouts = map(
        filter(values(policies), |p| has(p, "layout") && p.layout.code == ""),
        |p| p.layout,
    );
    {
        controls: profile.controls,
        pages: pluck(pages, "page"),
        inputs: public_inputs(policies),
        layouts: layouts + flatten(pluck(pages, "groups")),
    }
}
