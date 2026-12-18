spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A short status beside a title, set off in the accent color.
kitStatus : Component {
    symbol = "Status"
    parameters = [kitStatus_p_id]
    slots = [kitStatus_s_children]
    body = kitStatus_n0
}

kitStatus_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitStatus_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitStatus_n0 : Body {
    form = Element
    element = kitStatus_n0_el
}

kitStatus_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitStatus_n0_id
    text = kitStatus_n0_runs
    appearance = kitStatus_n0_app
    semantics = kitStatus_n0_sem
}

kitStatus_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitStatus_n0_runs : TextRuns {
    runs = [kitStatus_n0_r0]
}

kitStatus_n0_r0 : Run {
    form = SlotRef
    slot = kitStatus_n0_r0_slot
}

kitStatus_n0_r0_slot : SlotRef {
    name = "children"
}

kitStatus_n0_app : Appearance {
    variant = kitStatus_n0_variant
}

kitStatus_n0_variant : TextRuns {
    runs = [kitStatus_n0_variant_r0]
}

kitStatus_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-status"
}

kitStatus_n0_sem : Semantics {
    role = Paragraph
}
