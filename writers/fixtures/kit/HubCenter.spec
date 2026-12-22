spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The center of a Hub, an icon and a name on the accent color.
kitHubCenter : Component {
    symbol = "HubCenter"
    parameters = [kitHubCenter_p_id]
    slots = [kitHubCenter_s_children]
    body = kitHubCenter_n0
}

kitHubCenter_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitHubCenter_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitHubCenter_n0 : Body {
    form = Element
    element = kitHubCenter_n0_el
}

kitHubCenter_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitHubCenter_n0_id
    appearance = kitHubCenter_n0_app
    semantics = kitHubCenter_n0_sem
    children = [kitHubCenter_n1]
}

kitHubCenter_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitHubCenter_n0_app : Appearance {
    variant = kitHubCenter_n0_variant
}

kitHubCenter_n0_variant : TextRuns {
    runs = [kitHubCenter_n0_variant_r0]
}

kitHubCenter_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-hub-center"
}

kitHubCenter_n0_sem : Semantics {
    role = Group
}

kitHubCenter_n1 : Body {
    form = SlotRef
    slot = kitHubCenter_n1_slot
}

kitHubCenter_n1_slot : SlotRef {
    name = "children"
}
