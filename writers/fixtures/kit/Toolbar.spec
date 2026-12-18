spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A framed bar of the facts and controls of a page or a section, which wraps on a narrow screen.
kitToolbar : Component {
    symbol = "Toolbar"
    parameters = [kitToolbar_p_id]
    slots = [kitToolbar_s_children]
    body = kitToolbar_n0
}

kitToolbar_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitToolbar_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitToolbar_n0 : Body {
    form = Element
    element = kitToolbar_n0_el
}

kitToolbar_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitToolbar_n0_id
    appearance = kitToolbar_n0_app
    semantics = kitToolbar_n0_sem
    children = [kitToolbar_n1]
}

kitToolbar_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitToolbar_n0_app : Appearance {
    variant = kitToolbar_n0_variant
}

kitToolbar_n0_variant : TextRuns {
    runs = [kitToolbar_n0_variant_r0]
}

kitToolbar_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-toolbar"
}

kitToolbar_n0_sem : Semantics {
    role = Group
}

kitToolbar_n1 : Body {
    form = SlotRef
    slot = kitToolbar_n1_slot
}

kitToolbar_n1_slot : SlotRef {
    name = "children"
}
