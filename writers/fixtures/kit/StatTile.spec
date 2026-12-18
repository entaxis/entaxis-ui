spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# One fact of a Toolbar or a Panel, its Label above its value.
kitStatTile : Component {
    symbol = "StatTile"
    parameters = [kitStatTile_p_id]
    slots = [kitStatTile_s_children]
    body = kitStatTile_n0
}

kitStatTile_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitStatTile_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitStatTile_n0 : Body {
    form = Element
    element = kitStatTile_n0_el
}

kitStatTile_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitStatTile_n0_id
    appearance = kitStatTile_n0_app
    semantics = kitStatTile_n0_sem
    children = [kitStatTile_n1]
}

kitStatTile_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitStatTile_n0_app : Appearance {
    variant = kitStatTile_n0_variant
}

kitStatTile_n0_variant : TextRuns {
    runs = [kitStatTile_n0_variant_r0]
}

kitStatTile_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-stat"
}

kitStatTile_n0_sem : Semantics {
    role = Group
}

kitStatTile_n1 : Body {
    form = SlotRef
    slot = kitStatTile_n1_slot
}

kitStatTile_n1_slot : SlotRef {
    name = "children"
}
