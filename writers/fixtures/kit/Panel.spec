spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A titled panel on the surface, its PanelHeader first and its content below.
kitPanel : Component {
    symbol = "Panel"
    parameters = [kitPanel_p_id]
    slots = [kitPanel_s_children]
    body = kitPanel_n0
}

kitPanel_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPanel_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPanel_n0 : Body {
    form = Element
    element = kitPanel_n0_el
}

kitPanel_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitPanel_n0_id
    appearance = kitPanel_n0_app
    semantics = kitPanel_n0_sem
    children = [kitPanel_n1]
}

kitPanel_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPanel_n0_app : Appearance {
    variant = kitPanel_n0_variant
}

kitPanel_n0_variant : TextRuns {
    runs = [kitPanel_n0_variant_r0]
}

kitPanel_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-panel"
}

kitPanel_n0_sem : Semantics {
    role = Group
}

kitPanel_n1 : Body {
    form = SlotRef
    slot = kitPanel_n1_slot
}

kitPanel_n1_slot : SlotRef {
    name = "children"
}
