spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A single-line field for a decimal number, which always needs one, written as digits with an optional point and at most nine digits after it; the draft holds its canonical numeral under its form key. Put the instructions in the body.
kitDecimalField : Component {
    symbol = "DecimalField"
    parameters = [kitDecimalField_p_id, kitDecimalField_p_name, kitDecimalField_p_label]
    slots = [kitDecimalField_s_children]
    body = kitDecimalField_n0
}

kitDecimalField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitDecimalField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitDecimalField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitDecimalField_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitDecimalField_n0 : Body {
    form = Element
    element = kitDecimalField_n0_el
}

kitDecimalField_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitDecimalField_n0_id
    text = kitDecimalField_n0_runs
    field = kitDecimalField_n0_name
    appearance = kitDecimalField_n0_app
    semantics = kitDecimalField_n0_sem
}

kitDecimalField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitDecimalField_n0_runs : TextRuns {
    runs = [kitDecimalField_n0_r0]
}

kitDecimalField_n0_r0 : Run {
    form = SlotRef
    slot = kitDecimalField_n0_r0_slot
}

kitDecimalField_n0_r0_slot : SlotRef {
    name = "children"
}

kitDecimalField_n0_name : TextRuns {
    runs = [kitDecimalField_n0_name_r0]
}

kitDecimalField_n0_name_r0 : Run {
    form = Binding
    binding = kitDecimalField_n0_name_r0_v
}

kitDecimalField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitDecimalField_n0_app : Appearance {
    variant = kitDecimalField_n0_variant
}

kitDecimalField_n0_variant : TextRuns {
    runs = [kitDecimalField_n0_variant_r0]
}

kitDecimalField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-field"
}

kitDecimalField_n0_sem : Semantics {
    role = Field
    control = DecimalField
    label = kitDecimalField_n0_label
}

kitDecimalField_n0_label : TextRuns {
    runs = [kitDecimalField_n0_label_r0]
}

kitDecimalField_n0_label_r0 : Run {
    form = Binding
    binding = kitDecimalField_n0_label_r0_v
}

kitDecimalField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
