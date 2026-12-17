spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A themed surface for any combination of checked elements.
kitCard : Component {
    symbol = "Card"
    parameters = [kitCard_p_id]
    slots = [kitCard_s_children]
    body = kitCard_n0
}

kitCard_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitCard_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitCard_n0 : Body {
    form = Element
    element = kitCard_n0_el
}

kitCard_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitCard_n0_id
    appearance = kitCard_n0_app
    semantics = kitCard_n0_sem
    children = [kitCard_n1]
}

kitCard_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitCard_n0_app : Appearance {
    variant = kitCard_n0_variant
}

kitCard_n0_variant : TextRuns {
    runs = [kitCard_n0_variant_r0]
}

kitCard_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-card"
}

kitCard_n0_sem : Semantics {
    role = Group
}

kitCard_n1 : Body {
    form = SlotRef
    slot = kitCard_n1_slot
}

kitCard_n1_slot : SlotRef {
    name = "children"
}
