spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Two parts side by side, the first twice as wide as the second, below one another on a narrow page.
kitSplit : Component {
    symbol = "Split"
    parameters = [kitSplit_p_id]
    slots = [kitSplit_s_children]
    body = kitSplit_n0
}

kitSplit_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitSplit_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitSplit_n0 : Body {
    form = Element
    element = kitSplit_n0_el
}

kitSplit_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitSplit_n0_id
    appearance = kitSplit_n0_app
    semantics = kitSplit_n0_sem
    children = [kitSplit_n1]
}

kitSplit_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitSplit_n0_app : Appearance {
    variant = kitSplit_n0_variant
}

kitSplit_n0_variant : TextRuns {
    runs = [kitSplit_n0_variant_r0]
}

kitSplit_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-split"
}

kitSplit_n0_sem : Semantics {
    role = Group
}

kitSplit_n1 : Body {
    form = SlotRef
    slot = kitSplit_n1_slot
}

kitSplit_n1_slot : SlotRef {
    name = "children"
}
