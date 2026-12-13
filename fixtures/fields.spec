/// A real JSX library used by two commands and a form with a hidden record key.
package form-fixtures;
use entaxis-ui-forms, entaxis-ui-kit, entaxis-ui-jsx, entaxis-ui-surface;

/// Control oracles belong only to the owner's tests.
fn ticket() -> entaxis-ui-surface::InputPolicy {
    jsx_fields(
        "form-fixtures",
        "TicketFields",
        {
            CodeInput: {
                component: "CodeInput",
                required: true,
                max: 6,
                message: "Enter the ticket code.",
                samples: {initial: "G", change: "H", canonical: "H"},
            },
            Topics: {limit: 5, max: 12, message: "Use up to five topics."},
        },
    )
}

/// Resolve unique identity, public labels and per-operation requirements.
fn field_contract(partial: Bool) -> Bool {
    let policy = merge(ticket(), {partial: partial});
    let fields = form_controls("path", policy);
    let public = public_inputs({save: policy}).save;
    policy.layout.code == "" && pluck(fields, "field") == ["code", "topics"]
        && fields[0].label == "Ticket code"
        && fields[0]["data-ui-path"] == "path/fields/code"
        && fields[1].as == "tags"
        && default(fields[0].required, false) != partial
        && policy.fields.code.samples.change == "H"
        && !has(public.fields.code, "samples")
        && !has(public, "layout")
}

examples field_contract {
    case(false) => true;
    case(true) => true;
}

/// The owner supplies command identity and the uneditable route argument.
fn compose_ticket(fault: String) -> String {
    let standard = ticket();
    let policy = if fault == "rules" {
        merge(standard, {fields: {}})
    } else if fault == "control" {
        merge(standard, {fields: merge(standard.fields, {code: standard.fields.topics})})
    } else {
        standard
    };
    let identity = {
        field: "id",
        name: "id",
        binds: "params.id",
        visible: "false",
        "data-ui-path": "ticket/fields/id",
    };
    let code = {name: "code", field: "code", label: "Old", "data-ui-path": "ticket/fields/code"};
    let topics = {
        name: "topics",
        field: "topics",
        as: "tags",
        "data-ui-path": "ticket/fields/topics",
    };
    let fields = if fault == "missing" {
        [identity, code]
    } else if fault == "duplicate" {
        [code, topics, topics]
    } else if fault == "conditional" {
        [merge(code, {visible: "state.enabled"}), topics]
    } else if fault == "type" {
        [code, merge(topics, {as: "secret"})]
    } else if fault == "identity" {
        [merge(identity, {binds: "draft.id"}), code, topics]
    } else if fault == "parameter" {
        [merge(identity, {binds: "params.other"}), code, topics]
    } else if fault == "unknown" {
        [
            identity,
            merge(
                identity,
                {
                    name: "admin",
                    field: "admin",
                    binds: "params.admin",
                    "data-ui-path": "ticket/fields/admin",
                },
            ),
            code,
            topics,
        ]
    } else if fault == "absent" {
        [code, topics]
    } else if fault == "scalar" {
        ["code", "topics"]
    } else {
        [identity, topics, code]
    };
    let literal = {op: "literal", args: [], keys: [], symbol: ""};
    let form = {
        op: "control",
        symbol: "Form",
        args: [0, 1],
        keys: ["does", "fields"],
        value: null,
    };
    let terms = [
        merge(literal, {value: if fault == "other" { "remove" } else { "save" }}),
        merge(literal, {value: fields}),
        if fault == "no-fields" { merge(form, {keys: ["does"], args: [0]}) } else { form },
    ];
    let view = {
        name: "Editor",
        bindings: [],
        root: if fault == "unused" || fault == "spread" { 3 } else { 2 },
        terms: if fault == "unused" {
            terms + [merge(form, {symbol: "Text", keys: [], args: []})]
        } else if fault == "spread" {
            terms + [merge(form, {keys: [""], args: [2]})]
        } else {
            terms
        },
    };
    let unit = {area: "screens", id: "ticket", name: "Ticket", main: "Editor", views: [view]};
    let store = {
        rows: "tickets",
        detail: "ticket",
        key: "id",
        parameter: "id",
        parent: "",
        create: "new",
        edit: "save",
        remove: "",
    };
    let result = compose_forms(
        [unit],
        {save: policy},
        if fault == "unregistered" { [] } else { [store] },
    );
    if result.code == "" {
        let items = result.units[0].views[0].terms[1].value;
        if items == [identity] + form_controls("ticket", policy) {
            "bound"
        } else {
            "wrong-fields"
        }
    } else if len(result.units) > 0 {
        "partial-publication"
    } else {
        result.code
    }
}

examples compose_ticket {
    case("") => "bound";
    case("missing") => "incompatible-form";
    case("duplicate") => "incompatible-form";
    case("conditional") => "incompatible-form";
    case("type") => "incompatible-form";
    case("identity") => "incompatible-form";
    case("other") => "unbound-form";
    case("unregistered") => "unbound-form";
    case("parameter") => "incompatible-form";
    case("absent") => "incompatible-form";
    case("unknown") => "incompatible-form";
    case("scalar") => "incompatible-form";
    case("unused") => "incompatible-form";
    case("spread") => "incompatible-form";
    case("no-fields") => "incompatible-form";
    case("rules") => "invalid-form";
    case("control") => "invalid-form";
}

/// Component identity comes from the declaration, including rules with no redundant name.
fn independent_forms(entry: String) -> String {
    let policy = jsx_fields("form-fixtures", entry, {Other: {max: 12, message: "Required"}});
    if policy.layout.code != "" { policy.layout.code } else { policy.fields.name.component }
}

examples independent_forms {
    case("OtherFields") => "Other";
    case("UnsupportedFields") => "invalid-form";
    case("TicketFields") => "UI401";
}

/// A numeric field needs an ordered range. The switch has no numeric contract.
fn options_layout(entry: String, fault: String) -> entaxis-ui-surface::FormLayout {
    let bounds = {
        minimum: if fault == "reversed" { 61 } else { 2 },
        maximum: 60,
        required: true,
        unit: "minutes",
    };
    let controls: Map<String, entaxis-ui-forms::GroupControl> = {
        Delay: if fault == "no-range" {
            {kind: "number"}
        } else if fault == "number-nullability" {
            {kind: "number", range: bounds, nullable: true}
        } else if fault == "kind" {
            {kind: "toggle"}
        } else {
            {kind: "number", range: bounds}
        },
        Switch: if fault == "extra-range" {
            {kind: "toggle", range: bounds}
        } else {
            {kind: "toggle", nullable: fault == "nullable"}
        },
    };
    jsx_group("form-fixtures", entry, "options", controls)
}

/// The imported group has a different order and labels. Its behavior must survive composition.
fn options_source(id: String, fault: String) -> entaxis-ui-surface::Surface {
    let section = "pages/" + id + "/sections/delivery";
    let path = section + "/groups/options";
    let delay = {
        name: "delay",
        field: "options.delay",
        label: "Old delay",
        as: if fault == "type" { "text" } else { "number" },
        "data-ui-path": path + "/fields/delay",
    };
    let enabled = {
        name: "enabled",
        field: "options.enabled",
        label: "Old switch",
        as: "toggle",
        "data-ui-path": path + "/fields/enabled",
    };
    let fields = if fault == "missing" {
        [delay]
    } else if fault == "conditional" {
        [enabled, merge(delay, {visible: "state.enabled"})]
    } else if fault == "alias" {
        [enabled, merge(delay, {field: "other.delay"})]
    } else {
        [enabled, delay]
    };
    let group = {
        "data-ui-path": path,
        name: if fault == "group" { "other" } else { "options" },
        label: "Old options",
        save: if fault == "save" { "explicit" } else { "on_change" },
        fields: fields,
    };
    let values = [
        if fault == "other" { "other" } else { "save" },
        if fault == "no-read" {
            {}
        } else if fault == "null-params" {
            {view: "preferences", params: null}
        } else {
            {view: "preferences"}
        },
        if fault == "explicit" { "explicit" } else { "on_change" },
        if fault == "multiple" { [group, group] } else { [group] },
        section,
    ];
    let form = {
        op: "control",
        symbol: "Form",
        keys: ["does", "loads", "save", "groups", "data-ui-path"],
        args: [0, 1, 2, 3, 4],
        value: null,
    };
    let view = {
        name: "Settings",
        root: len(values),
        bindings: if fault == "shared" { [{names: ["mirror"], source: 3}] } else { [] },
        terms: map(values, |v| {op: "literal", symbol: "", keys: [], args: [], value: v}) + [form],
    };
    {area: "pages", id: id, name: "Settings", main: "Settings", views: [view]}
}

/// The inspector and the target must resolve the same public fields from the projected group.
fn options_published(units: List<entaxis-ui-surface::Surface>) -> Bool {
    let group = units[0].views[0].terms[3].value[0];
    let fields = group.fields;
    let library = surface_library(units, {controls: ["Form"], bindings: {}}, {});
    let refs = filter(library.pages[0].refs, |r| r.scope == "fields");
    group.label == "Options" && pluck(fields, "field") == ["options.delay", "options.enabled"]
        && pluck(fields, "label") == ["Delivery delay", "Enabled"]
        && pluck(fields, "component") == ["Delay", "Switch"]
        && fields[0].range == {minimum: 2, maximum: 60, required: true, unit: "minutes"}
        && !has(fields[1], "range")
        && fields[1].nullable == false
        && library.layouts[0].fields[1].nullable == false
        && refs[1].nullable == false
        && pluck(refs, "field") == pluck(fields, "field")
        && pluck(refs, "name") == pluck(fields, "component")
        && len(library.layouts) == 1
        && pluck(library.layouts[0].fields, "key") == ["delay", "enabled"]
}

/// A refused layout never publishes the original group or an incomplete replacement.
fn compose_options(fault: String) -> String {
    let layout = options_layout("OptionsGroup", fault);
    let layouts = if fault == "nullable-drift" {
        {save: layout, other: options_layout("ReminderGroup", "nullable")}
    } else if fault == "drift" {
        let changed = merge(
            layout.fields[0],
            {range: merge(layout.fields[0].range, {maximum: 10})},
        );
        {save: layout, other: merge(layout, {fields: [changed]})}
    } else {
        {save: layout}
    };
    let result = compose_layouts([options_source("preferences", fault)], {}, [], layouts);
    if result.code == "" {
        if options_published(result.units) { "bound" } else { "wrong-fields" }
    } else if len(result.units) > 0 {
        "partial-publication"
    } else {
        result.code
    }
}

examples compose_options {
    case("") => "bound";
    case("no-range") => "invalid-form";
    case("number-nullability") => "invalid-form";
    case("nullable-drift") => "invalid-form";
    case("reversed") => "invalid-form";
    case("extra-range") => "invalid-form";
    case("kind") => "invalid-form";
    case("drift") => "invalid-form";
    case("other") => "unbound-form";
    case("group") => "incompatible-form";
    case("multiple") => "incompatible-form";
    case("missing") => "incompatible-form";
    case("type") => "incompatible-form";
    case("save") => "incompatible-form";
    case("no-read") => "incompatible-form";
    case("null-params") => "incompatible-form";
    case("explicit") => "incompatible-form";
    case("conditional") => "incompatible-form";
    case("alias") => "incompatible-form";
    case("shared") => "incompatible-form";
}

/// Two forms share a write command and view. One loads a literal, the other a record of literals.
fn keyed_source(id: String, fault: String) -> entaxis-ui-surface::Surface {
    let unit = options_source(id, "");
    let view = unit.views[0];
    let t = view.terms;
    let terms = if id == "reminder" {
        let params = if fault == "dynamic" {
            {op: "reference", symbol: "selection", keys: [], args: [], value: null}
        } else {
            merge(t[1], {value: {key: id, scope: "team"}})
        };
        let read = {
            op: "record",
            symbol: "",
            keys: ["view", "params"],
            args: if fault == "mismatch" { [1] } else { [1, 5] },
            value: null,
        };
        [
            t[0],
            merge(t[1], {value: "preferences"}),
            t[2],
            t[3],
            t[4],
            params,
            read,
            merge(t[5], {args: [0, 6, 2, 3, 4]}),
        ]
    } else {
        let params = if fault == "extra" {
            {key: id, scope: "team", extra: "another"}
        } else if fault == "missing" {
            {key: id}
        } else {
            {key: id, scope: if fault == "value" { "personal" } else { "team" }}
        };
        let read = {view: if fault == "view" { "other" } else { "preferences" }, params: params};
        [t[0], merge(t[1], {value: read}), t[2], t[3], t[4], t[5]]
    };
    merge(unit, {views: [merge(view, {terms: terms, root: len(terms) - 1})]})
}

/// Only the group operand changes. The inspector must agree with the rendered group at each site.
fn keyed_publication(source: List<entaxis-ui-surface::Surface>,
    units: List<entaxis-ui-surface::Surface>,
    bindings: List<entaxis-ui-forms::GroupBinding>) -> Bool {
    let library = surface_library(units, {controls: ["Form"], bindings: {}}, {});
    len(units) == 2 && len(library.layouts) == 2 && all(
        range(2),
        |i| {
            let before = source[i].views[0];
            let after = units[i].views[0];
            let group = after.terms[3].value[0];
            let layout = if source[i].id == "delivery" {
                bindings[0].layout
            } else {
                bindings[1].layout
            };
            let refs = library.pages[i].refs;
            units[i].id == source[i].id && before.root == after.root
                && len(before.terms) == len(after.terms)
                && all(range(len(before.terms)), |j| j == 3 || before.terms[j] == after.terms[j])
                && group.label == layout.label
                && pluck(group.fields, "label") == pluck(layout.fields, "label")
                && pluck(group.fields, "name") == pluck(layout.fields, "key")
                && library.layouts[i] == layout
                && pluck(filter(refs, |r| r.scope == layout.owner), "name") == [layout.name]
                && pluck(filter(refs, |r| r.scope == "fields"), "name")
                    == pluck(layout.fields, "control")
        },
    )
}

/// A selector matches the complete static read. One unsupported use refuses the entire publication.
fn compose_keyed(fault: String) -> String {
    let delivery = {
        command: "save",
        read: {view: "preferences", params: {scope: "team", key: "delivery"}},
        layout: options_layout("OptionsGroup", ""),
    };
    let reminder = {command: "save", layout: options_layout("ReminderGroup", "")};
    let read: entaxis-ui-forms::GroupRead = {
        view: if fault == "blank-view" { "" } else { "preferences" },
        params: {
            key: if fault == "duplicate" {
                "delivery"
            } else if fault == "blank-value" {
                ""
            } else {
                "reminder"
            },
            scope: "team",
        },
    };
    let bindings: List<entaxis-ui-forms::GroupBinding> = [
        delivery,
        if fault == "mixed" { reminder } else { merge(reminder, {read: read}) },
    ];
    let pair = [keyed_source("delivery", fault), keyed_source("reminder", fault)];
    let source = if fault == "reverse" {
        reverse(pair)
    } else if fault == "unused" {
        [pair[0]]
    } else if fault == "unknown" {
        pair + [keyed_source("archive", "")]
    } else {
        pair
    };
    let result = compose_bindings(source, {}, [], bindings);
    if result.code == "" {
        if keyed_publication(source, result.units, bindings) { "bound" } else { "wrong-fields" }
    } else if len(result.units) > 0 {
        "partial-publication"
    } else {
        result.code
    }
}

examples compose_keyed {
    case("") => "bound";
    case("reverse") => "bound";
    case("view") => "incompatible-form";
    case("value") => "incompatible-form";
    case("extra") => "incompatible-form";
    case("missing") => "incompatible-form";
    case("dynamic") => "incompatible-form";
    case("mismatch") => "incompatible-form";
    case("unknown") => "incompatible-form";
    case("unused") => "unbound-form";
    case("duplicate") => "invalid-form";
    case("mixed") => "invalid-form";
    case("blank-view") => "invalid-form";
    case("blank-value") => "invalid-form";
}

/// Independent entries own distinct control registries in one package.
component OtherFields() {
    <Form id="other" label="Other">
      <Host id="name" role="field" name="Other" label="Name" />
    </Form>
}

/// Controls without a typed input contract must never fall back to text.
component UnsupportedFields() {
    <Form id="secret" label="Secret">
      <Host id="key" role="field" name="Other" label="Key" variant="secret" />
    </Form>
}

/// Both instances refer to the same registered control.
component Reference(id: String, label: String) {
    <Host role="field" name="CodeInput" id={id} label={label} />
}

/// The display order intentionally differs from the original form.
component TicketFields() {
    <Form id="ticket" label="Ticket">
      <Reference id="code" label="Ticket code" />
      <Host id="topics" role="field" name="Topics" variant="tags" label="Topics" />
    </Form>
}

/// A delayed notification and its switch share the same settings record.
component OptionsGroup() {
    <Form id="options" label="Options">
      <Host id="delay" role="field" name="Delay" variant="number" label="Delivery delay" />
      <Host id="enabled" role="field" name="Switch" variant="toggle" label="Enabled" />
    </Form>
}

/// This document uses the same controls with its own order and labels.
component ReminderGroup() {
    <Form id="options" label="Reminders">
      <Host id="enabled" role="field" name="Switch" variant="toggle" label="Send reminders" />
      <Host id="delay" role="field" name="Delay" variant="number" label="Reminder delay" />
    </Form>
}
