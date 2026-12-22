spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# What stands before the center of a Hub, a Label above its HubNodes; a side whose HubNodes has no item shows nothing.
kitHubBefore : Component {
    symbol = "HubBefore"
    parameters = [kitHubBefore_p_id]
    slots = [kitHubBefore_s_children]
    body = kitHubBefore_n0
}

kitHubBefore_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitHubBefore_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitHubBefore_n0 : Body {
    form = Element
    element = kitHubBefore_n0_el
}

kitHubBefore_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitHubBefore_n0_id
    appearance = kitHubBefore_n0_app
    semantics = kitHubBefore_n0_sem
    children = [kitHubBefore_n1]
}

kitHubBefore_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitHubBefore_n0_app : Appearance {
    variant = kitHubBefore_n0_variant
}

kitHubBefore_n0_variant : TextRuns {
    runs = [kitHubBefore_n0_variant_r0]
}

kitHubBefore_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-hub-before"
}

kitHubBefore_n0_sem : Semantics {
    role = Group
}

kitHubBefore_n1 : Body {
    form = SlotRef
    slot = kitHubBefore_n1_slot
}

kitHubBefore_n1_slot : SlotRef {
    name = "children"
}
