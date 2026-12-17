spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A single-line text field, required unless required is false; the draft holds its text under its form key. Put the instructions in the body.
kitTextField : Component {
    symbol = "TextField"
    parameters = [kitTextField_p_id, kitTextField_p_name, kitTextField_p_label, kitTextField_p_required]
    slots = [kitTextField_s_children]
    body = kitTextField_n0
}

kitTextField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTextField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitTextField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitTextField_p_required : Parameter {
    name = "required"
    valueType = "Bool"
}

kitTextField_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitTextField_n0 : Body {
    form = Element
    element = kitTextField_n0_el
}

kitTextField_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitTextField_n0_id
    text = kitTextField_n0_runs
    field = kitTextField_n0_name
    required = kitTextField_n0_required
    appearance = kitTextField_n0_app
    semantics = kitTextField_n0_sem
}

kitTextField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTextField_n0_runs : TextRuns {
    runs = [kitTextField_n0_r0]
}

kitTextField_n0_r0 : Run {
    form = SlotRef
    slot = kitTextField_n0_r0_slot
}

kitTextField_n0_r0_slot : SlotRef {
    name = "children"
}

kitTextField_n0_name : TextRuns {
    runs = [kitTextField_n0_name_r0]
}

kitTextField_n0_name_r0 : Run {
    form = Binding
    binding = kitTextField_n0_name_r0_v
}

kitTextField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitTextField_n0_required : Binding {
    expression = "required"
    dependencies = ["required"]
}

kitTextField_n0_app : Appearance {
    variant = kitTextField_n0_variant
}

kitTextField_n0_variant : TextRuns {
    runs = [kitTextField_n0_variant_r0]
}

kitTextField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-field"
}

kitTextField_n0_sem : Semantics {
    role = Field
    control = TextField
    label = kitTextField_n0_label
}

kitTextField_n0_label : TextRuns {
    runs = [kitTextField_n0_label_r0]
}

kitTextField_n0_label_r0 : Run {
    form = Binding
    binding = kitTextField_n0_label_r0_v
}

kitTextField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
