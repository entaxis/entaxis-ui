spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Panels in as many columns of at least the card measure as the width holds, sharing it equally, one column on a narrow screen.
kitPanelGrid : Component {
    symbol = "PanelGrid"
    parameters = [kitPanelGrid_p_id]
    slots = [kitPanelGrid_s_children]
    body = kitPanelGrid_n0
}

kitPanelGrid_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPanelGrid_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPanelGrid_n0 : Body {
    form = Element
    element = kitPanelGrid_n0_el
}

kitPanelGrid_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitPanelGrid_n0_id
    appearance = kitPanelGrid_n0_app
    semantics = kitPanelGrid_n0_sem
    children = [kitPanelGrid_n1]
}

kitPanelGrid_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPanelGrid_n0_app : Appearance {
    variant = kitPanelGrid_n0_variant
}

kitPanelGrid_n0_variant : TextRuns {
    runs = [kitPanelGrid_n0_variant_r0]
}

kitPanelGrid_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-grid"
}

kitPanelGrid_n0_sem : Semantics {
    role = Group
}

kitPanelGrid_n1 : Body {
    form = SlotRef
    slot = kitPanelGrid_n1_slot
}

kitPanelGrid_n1_slot : SlotRef {
    name = "children"
}
