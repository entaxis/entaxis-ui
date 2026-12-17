spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# An optional choice, initially unchecked; the draft holds true or false under its form key. The body supplies its visible name.
kitCheckbox : Component {
    symbol = "Checkbox"
    parameters = [kitCheckbox_p_id, kitCheckbox_p_name]
    slots = [kitCheckbox_s_children]
    body = kitCheckbox_n0
}

kitCheckbox_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitCheckbox_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitCheckbox_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitCheckbox_n0 : Body {
    form = Element
    element = kitCheckbox_n0_el
}

kitCheckbox_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitCheckbox_n0_id
    text = kitCheckbox_n0_runs
    field = kitCheckbox_n0_name
    appearance = kitCheckbox_n0_app
    semantics = kitCheckbox_n0_sem
}

kitCheckbox_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitCheckbox_n0_runs : TextRuns {
    runs = [kitCheckbox_n0_r0]
}

kitCheckbox_n0_r0 : Run {
    form = SlotRef
    slot = kitCheckbox_n0_r0_slot
}

kitCheckbox_n0_r0_slot : SlotRef {
    name = "children"
}

kitCheckbox_n0_name : TextRuns {
    runs = [kitCheckbox_n0_name_r0]
}

kitCheckbox_n0_name_r0 : Run {
    form = Binding
    binding = kitCheckbox_n0_name_r0_v
}

kitCheckbox_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitCheckbox_n0_app : Appearance {
    variant = kitCheckbox_n0_variant
}

kitCheckbox_n0_variant : TextRuns {
    runs = [kitCheckbox_n0_variant_r0]
}

kitCheckbox_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-checkbox"
}

kitCheckbox_n0_sem : Semantics {
    role = Checkbox
    control = Checkbox
}
