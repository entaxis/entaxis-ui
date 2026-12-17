spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The page title.
kitHeading : Component {
    symbol = "Heading"
    parameters = [kitHeading_p_id]
    slots = [kitHeading_s_children]
    body = kitHeading_n0
}

kitHeading_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitHeading_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitHeading_n0 : Body {
    form = Element
    element = kitHeading_n0_el
}

kitHeading_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitHeading_n0_id
    text = kitHeading_n0_runs
    appearance = kitHeading_n0_app
    semantics = kitHeading_n0_sem
}

kitHeading_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitHeading_n0_runs : TextRuns {
    runs = [kitHeading_n0_r0]
}

kitHeading_n0_r0 : Run {
    form = SlotRef
    slot = kitHeading_n0_r0_slot
}

kitHeading_n0_r0_slot : SlotRef {
    name = "children"
}

kitHeading_n0_app : Appearance {
    variant = kitHeading_n0_variant
}

kitHeading_n0_variant : TextRuns {
    runs = [kitHeading_n0_variant_r0]
}

kitHeading_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-heading"
}

kitHeading_n0_sem : Semantics {
    role = Heading
}
