spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Rows and the Filter components that choose which of them show, with a FilterCount that says how many do. A row is an item of the list, or a row of the table, it holds. It shows while it holds every value chosen, each as a Badge of that facet. Without scripts every row shows and the filters are gone.
kitFiltered : Component {
    symbol = "Filtered"
    parameters = [kitFiltered_p_id]
    slots = [kitFiltered_s_children]
    body = kitFiltered_n0
}

kitFiltered_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitFiltered_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitFiltered_n0 : Body {
    form = Element
    element = kitFiltered_n0_el
}

kitFiltered_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitFiltered_n0_id
    appearance = kitFiltered_n0_app
    semantics = kitFiltered_n0_sem
    children = [kitFiltered_n1]
}

kitFiltered_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitFiltered_n0_app : Appearance {
    variant = kitFiltered_n0_variant
}

kitFiltered_n0_variant : TextRuns {
    runs = [kitFiltered_n0_variant_r0]
}

kitFiltered_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-filtered"
}

kitFiltered_n0_sem : Semantics {
    role = Group
    control = Filtered
}

kitFiltered_n1 : Body {
    form = SlotRef
    slot = kitFiltered_n1_slot
}

kitFiltered_n1_slot : SlotRef {
    name = "children"
}
