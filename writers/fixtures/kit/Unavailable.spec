spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A short note why an action is unavailable; it shows only in a Disclosure that is not available, neither given available true nor holding an Available note, and a closed Disclosure in an ActionRow that is not available is hidden.
kitUnavailable : Component {
    symbol = "Unavailable"
    parameters = [kitUnavailable_p_id]
    slots = [kitUnavailable_s_children]
    body = kitUnavailable_n0
}

kitUnavailable_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitUnavailable_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitUnavailable_n0 : Body {
    form = Element
    element = kitUnavailable_n0_el
}

kitUnavailable_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitUnavailable_n0_id
    text = kitUnavailable_n0_runs
    appearance = kitUnavailable_n0_app
    semantics = kitUnavailable_n0_sem
}

kitUnavailable_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitUnavailable_n0_runs : TextRuns {
    runs = [kitUnavailable_n0_r0]
}

kitUnavailable_n0_r0 : Run {
    form = SlotRef
    slot = kitUnavailable_n0_r0_slot
}

kitUnavailable_n0_r0_slot : SlotRef {
    name = "children"
}

kitUnavailable_n0_app : Appearance {
    variant = kitUnavailable_n0_variant
}

kitUnavailable_n0_variant : TextRuns {
    runs = [kitUnavailable_n0_variant_r0]
}

kitUnavailable_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-unavailable"
}

kitUnavailable_n0_sem : Semantics {
    role = Paragraph
}
