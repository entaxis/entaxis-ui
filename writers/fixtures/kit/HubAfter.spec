spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# What stands after the center of a Hub, a Label above its HubNodes; a side whose HubNodes has no item shows nothing.
kitHubAfter : Component {
    symbol = "HubAfter"
    parameters = [kitHubAfter_p_id]
    slots = [kitHubAfter_s_children]
    body = kitHubAfter_n0
}

kitHubAfter_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitHubAfter_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitHubAfter_n0 : Body {
    form = Element
    element = kitHubAfter_n0_el
}

kitHubAfter_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitHubAfter_n0_id
    appearance = kitHubAfter_n0_app
    semantics = kitHubAfter_n0_sem
    children = [kitHubAfter_n1]
}

kitHubAfter_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitHubAfter_n0_app : Appearance {
    variant = kitHubAfter_n0_variant
}

kitHubAfter_n0_variant : TextRuns {
    runs = [kitHubAfter_n0_variant_r0]
}

kitHubAfter_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-hub-after"
}

kitHubAfter_n0_sem : Semantics {
    role = Group
}

kitHubAfter_n1 : Body {
    form = SlotRef
    slot = kitHubAfter_n1_slot
}

kitHubAfter_n1_slot : SlotRef {
    name = "children"
}
