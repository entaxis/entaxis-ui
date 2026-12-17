spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Related actions or labels wrap together on compact screens.
kitInline : Component {
    symbol = "Inline"
    parameters = [kitInline_p_id]
    slots = [kitInline_s_children]
    body = kitInline_n0
}

kitInline_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitInline_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitInline_n0 : Body {
    form = Element
    element = kitInline_n0_el
}

kitInline_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitInline_n0_id
    appearance = kitInline_n0_app
    semantics = kitInline_n0_sem
    children = [kitInline_n1]
}

kitInline_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitInline_n0_app : Appearance {
    variant = kitInline_n0_variant
}

kitInline_n0_variant : TextRuns {
    runs = [kitInline_n0_variant_r0]
}

kitInline_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-inline"
}

kitInline_n0_sem : Semantics {
    role = Group
}

kitInline_n1 : Body {
    form = SlotRef
    slot = kitInline_n1_slot
}

kitInline_n1_slot : SlotRef {
    name = "children"
}
