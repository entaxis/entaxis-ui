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
