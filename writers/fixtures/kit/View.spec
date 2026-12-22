spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# One view of a Views; a link to its anchor shows it in place of the others.
kitView : Component {
    symbol = "View"
    parameters = [kitView_p_id]
    slots = [kitView_s_children]
    body = kitView_n0
}

kitView_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitView_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitView_n0 : Body {
    form = Element
    element = kitView_n0_el
}

kitView_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitView_n0_id
    appearance = kitView_n0_app
    semantics = kitView_n0_sem
    children = [kitView_n1]
}

kitView_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitView_n0_app : Appearance {
    variant = kitView_n0_variant
}

kitView_n0_variant : TextRuns {
    runs = [kitView_n0_variant_r0]
}

kitView_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-view"
}

kitView_n0_sem : Semantics {
    role = Group
}

kitView_n1 : Body {
    form = SlotRef
    slot = kitView_n1_slot
}

kitView_n1_slot : SlotRef {
    name = "children"
}
