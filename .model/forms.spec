spec 0.3

// Forms and record editing of an interactive surface (0.6.x
// entaxis-ui-surface): input rules, form layouts, references to components,
// and the record stores a form writes through. Each application owns its
// formats and any rule across records.
package ui;

// An independent test oracle for an application's field component. When a
// collision uses a formatted draft, `conflictCanonical` gives the wire value.
#[seq(16)]
struct FieldExamples {
    initial: String;
    change: String;
    canonical: String;
    invalid: String?;
    conflict: String?;
    conflictCanonical: String?;
}

// A field component binds a display hint, a checked input language and an
// optional normalization: `max` characters, `limit` items of a labels
// control, `pattern` the accepted input, `remove` what normalization strips,
// `prefix` what it prepends, `message` the refusal shown, `duplicate` the
// message for a duplicate refusal.
// Open: `pattern` and `remove` are valid patterns and the samples obey the
// rule. Needs paths through `Option` (samples.*) and a built-in that
// tells a well-formed pattern; the rules' patterns are regular
// expressions with anchors and groups, which spec patterns lack.
#[undeclared]
fn samplesObeyRule(pattern: String?, remove: String?, prefix: String?, samples: FieldExamples?) -> Bool;

#[seq(17)]
#[rules([
self.message != "",
samplesObeyRule(self.pattern, self.remove, self.prefix, self.samples)
])]
struct InputRule {
    component: String?;
    required: Bool?;
    max: Natural;
    limit: Natural?;
    mode: String?;
    pattern: String?;
    remove: String?;
    prefix: String?;
    example: String?;
    help: String?;
    message: String;
    duplicate: String?;
    samples: FieldExamples?;
}

// Inclusive limits on a whole number, which may be required, and its unit. A
// blank is distinct from zero. The limits are open: 0.6.x types them Int, and
// spec 0.1 has no signed integer (Natural and Decimal are never negative).
#[seq(18)]
struct IntegerRange {
    required: Bool;
    unit: String;
}

// A control in reading order. Its key is the owner's field name and the
// form-local identity; `kind` is the input kind (text, number, choice, ...),
// `control` the component that renders it.
#[seq(19)]
#[rules([
self.key != ""
])]
struct FormControl {
    key: String;
    label: String;
    kind: String;
    control: String;
    range: IntegerRange?;
    nullable: Bool?;
}

// A group addresses members of one record in the loaded document.
#[seq(20)]
struct FormGroup {
    id: String;
    prefix: String;
}

// The source and public controls of an authored form. Owner rules and
// samples stay separate.
// One control per key.
#[seq(21)]
#[rules([
spec01::unique(self.fields),
spec01::unique(map(self.fields, |item| item.key))
])]
struct FormLayout {
    owner: String;
    name: String;
    label: String;
    fields: List<FormControl>;
    code: String;
    group: FormGroup?;
}

// Controls that share one record-update contract.
#[seq(22)]
struct InputPolicy {
    partial: Bool;
    fields: Map<String, InputRule>;
    layout: FormLayout?;
}

// A reference to a control or component from a page, also in conditional
// branches. The component namespace is local to the surface.
#[seq(23)]
#[rules([
self.name != ""
])]
struct ComponentUse {
    scope: String;
    name: String;
    source: String;
    page: String;
    command: String;
    field: String;
    kind: String?;
    range: IntegerRange?;
    nullable: Bool?;
}

// How the mandatory inputs of a command are supplied: by an editable scalar
// control, by a binding, or not inferable by the form. Missing metadata is
// distinct from a command known to have no mandatory inputs.
// The three lists are disjoint.
#[seq(24)]
#[rules([
spec01::unique(self.controls),
spec01::unique(self.bindings),
spec01::unique(self.unresolved),
!!self.known || spec01::empty(self.controls) && spec01::empty(self.bindings) && spec01::empty(self.unresolved),
all(self.controls, |c| !spec01::contains(self.bindings, c) && !spec01::contains(self.unresolved, c)),
all(self.bindings, |b| !spec01::contains(self.unresolved, b))
])]
struct FormRequirements {
    known: Bool;
    controls: List<String>;
    bindings: List<String>;
    unresolved: List<String>;
}

// The transformations an owner declares for submitted fields.
#[seq(25)]
enum RecordNormalization { Trim, Labels, LowercaseLabels }

// A collection field with generated member keys or an owner-defined order.
// On replacement an edit starts from a complete, current copy.
#[seq(26)]
struct RecordCollection {
    ordered: Bool;
    generated: String?;
    replace: Bool?;
}

// A named collection and the record view its editor uses. An empty operation
// name means unavailable. The key in a record can differ from an operation's
// identity parameter; a parent scopes the read.
// A list without a detail view cannot prove a save (record_checks).
// A write projection lists data fields only (record_fields_valid).
// Names resolve as target symbols ^[a-zA-Z_][a-zA-Z_0-9]*$ and are not
// __proto__, constructor or prototype; an empty parent is none.
// Every normalized or collection field is writable, and a replaced
// collection is never keyed by the parent.
// Open: a generated collection is not trimmed. Needs `present`
// evaluated at check time (whether a collection's `generated` is given).
#[undeclared]
fn policiesWritable(normalize: Map<String, RecordNormalization>?, collections: Map<String, RecordCollection>?) -> Bool;

#[seq(27)]
#[rules([
!(self.detail != "") || self.rows != "" && self.rows != self.detail,
!(self.detail != "" && self.parent != "") || self.parent != self.parameter,
!(self.create != "") || self.create != self.edit && self.create != self.remove,
!(self.edit != "") || self.edit != self.remove,
spec01::unique(self.writable),
!spec01::contains(self.writable, self.key) && !spec01::contains(self.writable, self.parameter) && !spec01::contains(self.writable, self.parent),
spec01::matches(self.key, "[a-zA-Z_][a-zA-Z_0-9]*") && self.key != "__proto__" && self.key != "constructor" && self.key != "prototype",
spec01::matches(self.parameter, "[a-zA-Z_][a-zA-Z_0-9]*") && self.parameter != "__proto__" && self.parameter != "constructor" && self.parameter != "prototype",
!(self.parent != "") || spec01::matches(self.parent, "[a-zA-Z_][a-zA-Z_0-9]*") && self.parent != "__proto__" && self.parent != "constructor" && self.parent != "prototype",
all(self.writable, |w| spec01::matches(w, "[a-zA-Z_][a-zA-Z_0-9]*") && w != "__proto__" && w != "constructor" && w != "prototype"),
all(spec01::keys(self.normalize), |k| spec01::contains(self.writable, k)),
all(spec01::keys(self.collections), |k| spec01::contains(self.writable, k)),
all(spec01::keys(self.collections), |k| !self.collections[k].replace || self.key != self.parent),
policiesWritable(self.normalize, self.collections)
])]
struct RecordStore {
    rows: String;
    detail: String;
    key: String;
    parameter: String;
    parent: String;
    create: String;
    edit: String;
    remove: String;
    normalize: Map<String, RecordNormalization>?;
    writable: List<String>?;
    collections: Map<String, RecordCollection>?;
}

// The check of one write: creation takes its identity from the answer, an
// edit keeps the identity the caller submitted, a parent scopes the read.
#[seq(28)]
#[rules([
self.view != "",
spec01::unique(self.writable)
])]
struct RecordCheck {
    view: String;
    key: String;
    parameter: String;
    lookup: String;
    parent: String;
    created: Bool;
    normalize: Map<String, RecordNormalization>?;
    writable: List<String>?;
    collections: Map<String, RecordCollection>?;
}

// Invalid or ambiguous associations never yield a partial plan.
#[seq(29)]
#[rules([
!!self.valid || spec01::empty(self.bindings)
])]
struct RecordChecks {
    valid: Bool;
    bindings: Map<String, RecordCheck>;
}

// The original values to check before a destructive replacement: `input`
// the baseline values by field, each a value of any kind (0.6.x
// `Map<String, Any>`; the built-in type Value, spec batch 2b).
#[seq(30)]
#[rules([
!self.needsRead || self.valid
])]
struct RecordPrecondition {
    #[default({})]
    input: Map<String, Any>;
    valid: Bool;
    needsRead: Bool;
}
