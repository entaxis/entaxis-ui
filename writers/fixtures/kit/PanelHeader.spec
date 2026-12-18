spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The head of a Panel or a card, its title first and the rest, such as a status or actions, at the end of the row.
kitPanelHeader : Component {
    symbol = "PanelHeader"
    parameters = [kitPanelHeader_p_id]
    slots = [kitPanelHeader_s_children]
    body = kitPanelHeader_n0
}

kitPanelHeader_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPanelHeader_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPanelHeader_n0 : Body {
    form = Element
    element = kitPanelHeader_n0_el
}

kitPanelHeader_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitPanelHeader_n0_id
    appearance = kitPanelHeader_n0_app
    semantics = kitPanelHeader_n0_sem
    children = [kitPanelHeader_n1]
}

kitPanelHeader_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPanelHeader_n0_app : Appearance {
    variant = kitPanelHeader_n0_variant
}

kitPanelHeader_n0_variant : TextRuns {
    runs = [kitPanelHeader_n0_variant_r0]
}

kitPanelHeader_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-panel-header"
}

kitPanelHeader_n0_sem : Semantics {
    role = Group
}

kitPanelHeader_n1 : Body {
    form = SlotRef
    slot = kitPanelHeader_n1_slot
}

kitPanelHeader_n1_slot : SlotRef {
    name = "children"
}
