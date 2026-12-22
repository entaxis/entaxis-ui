spec 0.1

# Forms and record editing of an interactive surface (0.6.x
# entaxis-ui-surface): input rules, form layouts, references to components,
# and the record stores a form writes through. Each application owns its
# formats and any rule across records.

package ui

# An independent test oracle for an application's field component. When a
# collision uses a formatted draft, `conflictCanonical` gives the wire value.
type FieldExamples {
    initial : Text
    change : Text
    canonical : Text
    invalid : Option<Text>
    conflict : Option<Text>
    conflictCanonical : Option<Text>
}

# A field component binds a display hint, a checked input language and an
# optional normalization: `max` characters, `limit` items of a labels
# control, `pattern` the accepted input, `remove` what normalization strips,
# `prefix` what it prepends, `message` the refusal shown, `duplicate` the
# message for a duplicate refusal.
type InputRule {
    component : Option<Text>
    required : Option<Bool>
    max : Natural
    limit : Option<Natural>
    mode : Option<Text>
    pattern : Option<Text>
    remove : Option<Text>
    prefix : Option<Text>
    example : Option<Text>
    help : Option<Text>
    message : Text
    duplicate : Option<Text>
    samples : Option<FieldExamples>

    check message != ""
    # Open: `pattern` and `remove` are valid patterns and the samples obey the
    # rule. Needs paths through `Option` (samples.*) and a built-in that
    # tells a well-formed pattern; the rules' patterns are regular
    # expressions with anchors and groups, which spec patterns lack.
    check samplesObeyRule(pattern, remove, prefix, samples)
}

# Inclusive limits on a whole number, which may be required, and its unit. A
# blank is distinct from zero. The limits are open: 0.6.x types them Int, and
# spec 0.1 has no signed integer (Natural and Decimal are never negative).
type IntegerRange {
    required : Bool
    unit : Text
}

# A control in reading order. Its key is the owner's field name and the
# form-local identity; `kind` is the input kind (text, number, choice, ...),
# `control` the component that renders it.
type FormControl {
    key : Text
    label : Text
    kind : Text
    control : Text
    range : Option<IntegerRange>
    nullable : Option<Bool>

    check key != ""
}

# A group addresses members of one record in the loaded document.
type FormGroup {
    id : Text
    prefix : Text
}

# The source and public controls of an authored form. Owner rules and
# samples stay separate.
type FormLayout {
    owner : Text
    name : Text
    label : Text
    fields : List<FormControl>
    code : Text
    group : Option<FormGroup>

    check unique(fields)
    # One control per key.
    check unique(fields.key)
}

# Controls that share one record-update contract.
type InputPolicy {
    partial : Bool
    fields : Map<Text, InputRule>
    layout : Option<FormLayout>
}

# A reference to a control or component from a page, also in conditional
# branches. The component namespace is local to the surface.
type ComponentUse {
    scope : Text
    name : Text
    source : Text
    page : Text
    command : Text
    field : Text
    kind : Option<Text>
    range : Option<IntegerRange>
    nullable : Option<Bool>

    check name != ""
}

# How the mandatory inputs of a command are supplied: by an editable scalar
# control, by a binding, or not inferable by the form. Missing metadata is
# distinct from a command known to have no mandatory inputs.
type FormRequirements {
    known : Bool
    controls : List<Text>
    bindings : List<Text>
    unresolved : List<Text>

    check unique(controls)
    check unique(bindings)
    check unique(unresolved)
    check not known implies empty(controls) and empty(bindings) and empty(unresolved)
    # The three lists are disjoint.
    check all c in controls : not contains(bindings, c) and not contains(unresolved, c)
    check all b in bindings : not contains(unresolved, b)
}

# The transformations an owner declares for submitted fields.
type RecordNormalization = Trim | Labels | LowercaseLabels

# A collection field with generated member keys or an owner-defined order.
# On replacement an edit starts from a complete, current copy.
type RecordCollection {
    ordered : Bool
    generated : Option<Text>
    replace : Option<Bool>
}

# A named collection and the record view its editor uses. An empty operation
# name means unavailable. The key in a record can differ from an operation's
# identity parameter; a parent scopes the read.
type RecordStore {
    rows : Text
    detail : Text
    key : Text
    parameter : Text
    parent : Text
    create : Text
    edit : Text
    remove : Text
    normalize : Option<Map<Text, RecordNormalization>>
    writable : Option<List<Text>>
    collections : Option<Map<Text, RecordCollection>>

    # A list without a detail view cannot prove a save (record_checks).
    check detail != "" implies rows != "" and rows != detail
    check detail != "" and parent != "" implies parent != parameter
    check create != "" implies create != edit and create != remove
    check edit != "" implies edit != remove
    # A write projection lists data fields only (record_fields_valid).
    check unique(writable)
    check not contains(writable, key) and not contains(writable, parameter) and not contains(writable, parent)
    # Names resolve as target symbols ^[a-zA-Z_][a-zA-Z_0-9]*$ and are not
    # __proto__, constructor or prototype; an empty parent is none.
    check matches(key, "[a-zA-Z_][a-zA-Z_0-9]*") and key != "__proto__" and key != "constructor" and key != "prototype"
    check matches(parameter, "[a-zA-Z_][a-zA-Z_0-9]*") and parameter != "__proto__" and parameter != "constructor" and parameter != "prototype"
    check parent != "" implies matches(parent, "[a-zA-Z_][a-zA-Z_0-9]*") and parent != "__proto__" and parent != "constructor" and parent != "prototype"
    check all w in writable : matches(w, "[a-zA-Z_][a-zA-Z_0-9]*") and w != "__proto__" and w != "constructor" and w != "prototype"
    # Every normalized or collection field is writable, and a replaced
    # collection is never keyed by the parent.
    check all k in keys(normalize) : contains(writable, k)
    check all k in keys(collections) : contains(writable, k)
    check all k in keys(collections) : collections[k].replace implies key != parent
    # Open: a generated collection is not trimmed. Needs `present`
    # evaluated at check time (whether a collection's `generated` is given).
    check policiesWritable(normalize, collections)
}

# The check of one write: creation takes its identity from the answer, an
# edit keeps the identity the caller submitted, a parent scopes the read.
type RecordCheck {
    view : Text
    key : Text
    parameter : Text
    lookup : Text
    parent : Text
    created : Bool
    normalize : Option<Map<Text, RecordNormalization>>
    writable : Option<List<Text>>
    collections : Option<Map<Text, RecordCollection>>

    check view != ""
    check unique(writable)
}

# Invalid or ambiguous associations never yield a partial plan.
type RecordChecks {
    valid : Bool
    bindings : Map<Text, RecordCheck>

    check not valid implies empty(bindings)
}

# The original values to check before a destructive replacement: `input`
# the baseline values by field, each a value of any kind (0.6.x
# `Map<String, Any>`; the built-in type Value, spec batch 2b).
type RecordPrecondition {
    input : Map<Text, Value> = []
    valid : Bool
    needsRead : Bool

    check needsRead implies valid
}
