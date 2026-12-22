spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# One entry of a HubNodes, an icon and a TextLink in a box; the whole box is the link.
kitHubNode : Component {
    symbol = "HubNode"
    parameters = [kitHubNode_p_id]
    slots = [kitHubNode_s_children]
    body = kitHubNode_n0
}

kitHubNode_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitHubNode_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitHubNode_n0 : Body {
    form = Element
    element = kitHubNode_n0_el
}

kitHubNode_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitHubNode_n0_id
    appearance = kitHubNode_n0_app
    semantics = kitHubNode_n0_sem
    children = [kitHubNode_n1]
}

kitHubNode_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitHubNode_n0_app : Appearance {
    variant = kitHubNode_n0_variant
}

kitHubNode_n0_variant : TextRuns {
    runs = [kitHubNode_n0_variant_r0]
}

kitHubNode_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-hub-node"
}

kitHubNode_n0_sem : Semantics {
    role = Group
}

kitHubNode_n1 : Body {
    form = SlotRef
    slot = kitHubNode_n1_slot
}

kitHubNode_n1_slot : SlotRef {
    name = "children"
}
