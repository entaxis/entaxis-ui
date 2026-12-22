spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The foot of a Panel, ruled off, its first part at the start of the row and the last at its end.
kitPanelFooter : Component {
    symbol = "PanelFooter"
    parameters = [kitPanelFooter_p_id]
    slots = [kitPanelFooter_s_children]
    body = kitPanelFooter_n0
}

kitPanelFooter_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPanelFooter_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPanelFooter_n0 : Body {
    form = Element
    element = kitPanelFooter_n0_el
}

kitPanelFooter_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitPanelFooter_n0_id
    appearance = kitPanelFooter_n0_app
    semantics = kitPanelFooter_n0_sem
    children = [kitPanelFooter_n1]
}

kitPanelFooter_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPanelFooter_n0_app : Appearance {
    variant = kitPanelFooter_n0_variant
}

kitPanelFooter_n0_variant : TextRuns {
    runs = [kitPanelFooter_n0_variant_r0]
}

kitPanelFooter_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-panel-footer"
}

kitPanelFooter_n0_sem : Semantics {
    role = Group
}

kitPanelFooter_n1 : Body {
    form = SlotRef
    slot = kitPanelFooter_n1_slot
}

kitPanelFooter_n1_slot : SlotRef {
    name = "children"
}
