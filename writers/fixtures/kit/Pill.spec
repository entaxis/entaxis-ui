spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A short note in an outlined pill, an icon and a text.
kitPill : Component {
    symbol = "Pill"
    parameters = [kitPill_p_id]
    slots = [kitPill_s_children]
    body = kitPill_n0
}

kitPill_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPill_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPill_n0 : Body {
    form = Element
    element = kitPill_n0_el
}

kitPill_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitPill_n0_id
    appearance = kitPill_n0_app
    semantics = kitPill_n0_sem
    children = [kitPill_n1]
}

kitPill_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPill_n0_app : Appearance {
    variant = kitPill_n0_variant
}

kitPill_n0_variant : TextRuns {
    runs = [kitPill_n0_variant_r0]
}

kitPill_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-pill"
}

kitPill_n0_sem : Semantics {
    role = Group
}

kitPill_n1 : Body {
    form = SlotRef
    slot = kitPill_n1_slot
}

kitPill_n1_slot : SlotRef {
    name = "children"
}
