spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A set of links of the site, named by its label.
kitPageNav : Component {
    symbol = "PageNav"
    parameters = [kitPageNav_p_id, kitPageNav_p_label]
    slots = [kitPageNav_s_children]
    body = kitPageNav_n0
}

kitPageNav_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPageNav_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitPageNav_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPageNav_n0 : Body {
    form = Element
    element = kitPageNav_n0_el
}

kitPageNav_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitPageNav_n0_id
    semantics = kitPageNav_n0_sem
    children = [kitPageNav_n1]
}

kitPageNav_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPageNav_n0_sem : Semantics {
    role = Navigation
    label = kitPageNav_n0_label
}

kitPageNav_n0_label : TextRuns {
    runs = [kitPageNav_n0_label_r0]
}

kitPageNav_n0_label_r0 : Run {
    form = Binding
    binding = kitPageNav_n0_label_r0_v
}

kitPageNav_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitPageNav_n1 : Body {
    form = SlotRef
    slot = kitPageNav_n1_slot
}

kitPageNav_n1_slot : SlotRef {
    name = "children"
}
