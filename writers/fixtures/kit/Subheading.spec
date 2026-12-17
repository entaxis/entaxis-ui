spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A section heading.
kitSubheading : Component {
    symbol = "Subheading"
    parameters = [kitSubheading_p_id]
    slots = [kitSubheading_s_children]
    body = kitSubheading_n0
}

kitSubheading_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitSubheading_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitSubheading_n0 : Body {
    form = Element
    element = kitSubheading_n0_el
}

kitSubheading_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitSubheading_n0_id
    text = kitSubheading_n0_runs
    appearance = kitSubheading_n0_app
    semantics = kitSubheading_n0_sem
}

kitSubheading_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitSubheading_n0_runs : TextRuns {
    runs = [kitSubheading_n0_r0]
}

kitSubheading_n0_r0 : Run {
    form = SlotRef
    slot = kitSubheading_n0_r0_slot
}

kitSubheading_n0_r0_slot : SlotRef {
    name = "children"
}

kitSubheading_n0_app : Appearance {
    variant = kitSubheading_n0_variant
}

kitSubheading_n0_variant : TextRuns {
    runs = [kitSubheading_n0_variant_r0]
}

kitSubheading_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-subheading"
}

kitSubheading_n0_sem : Semantics {
    role = Subheading
}
