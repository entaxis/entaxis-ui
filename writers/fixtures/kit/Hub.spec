spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# One thing in the middle and what stands before and after it, joined to it by lines. Its children are a HubBefore, the HubCenter and a HubAfter; on a narrow page the center stands above the two sides and the lines are gone.
kitHub : Component {
    symbol = "Hub"
    parameters = [kitHub_p_id]
    slots = [kitHub_s_children]
    body = kitHub_n0
}

kitHub_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitHub_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitHub_n0 : Body {
    form = Element
    element = kitHub_n0_el
}

kitHub_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitHub_n0_id
    appearance = kitHub_n0_app
    semantics = kitHub_n0_sem
    children = [kitHub_n1]
}

kitHub_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitHub_n0_app : Appearance {
    variant = kitHub_n0_variant
}

kitHub_n0_variant : TextRuns {
    runs = [kitHub_n0_variant_r0]
}

kitHub_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-hub"
}

kitHub_n0_sem : Semantics {
    role = Group
}

kitHub_n1 : Body {
    form = SlotRef
    slot = kitHub_n1_slot
}

kitHub_n1_slot : SlotRef {
    name = "children"
}
