spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A short muted label that names the row it starts.
kitLabel : Component {
    symbol = "Label"
    parameters = [kitLabel_p_id]
    slots = [kitLabel_s_children]
    body = kitLabel_n0
}

kitLabel_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitLabel_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitLabel_n0 : Body {
    form = Element
    element = kitLabel_n0_el
}

kitLabel_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitLabel_n0_id
    text = kitLabel_n0_runs
    appearance = kitLabel_n0_app
    semantics = kitLabel_n0_sem
}

kitLabel_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitLabel_n0_runs : TextRuns {
    runs = [kitLabel_n0_r0]
}

kitLabel_n0_r0 : Run {
    form = SlotRef
    slot = kitLabel_n0_r0_slot
}

kitLabel_n0_r0_slot : SlotRef {
    name = "children"
}

kitLabel_n0_app : Appearance {
    variant = kitLabel_n0_variant
}

kitLabel_n0_variant : TextRuns {
    runs = [kitLabel_n0_variant_r0]
}

kitLabel_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-label"
}

kitLabel_n0_sem : Semantics {
    role = Paragraph
}
