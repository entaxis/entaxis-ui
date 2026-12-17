spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The label selects a single panel. The first panel starts selected.
kitTab : Component {
    symbol = "Tab"
    parameters = [kitTab_p_id, kitTab_p_label]
    slots = [kitTab_s_children]
    body = kitTab_n0
}

kitTab_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTab_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitTab_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitTab_n0 : Body {
    form = Element
    element = kitTab_n0_el
}

kitTab_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitTab_n0_id
    appearance = kitTab_n0_app
    semantics = kitTab_n0_sem
    children = [kitTab_n1]
}

kitTab_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTab_n0_app : Appearance {
    variant = kitTab_n0_variant
}

kitTab_n0_variant : TextRuns {
    runs = [kitTab_n0_variant_r0]
}

kitTab_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-tab"
}

kitTab_n0_sem : Semantics {
    role = Group
    control = Tab
    label = kitTab_n0_label
}

kitTab_n0_label : TextRuns {
    runs = [kitTab_n0_label_r0]
}

kitTab_n0_label_r0 : Run {
    form = Binding
    binding = kitTab_n0_label_r0_v
}

kitTab_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitTab_n1 : Body {
    form = SlotRef
    slot = kitTab_n1_slot
}

kitTab_n1_slot : SlotRef {
    name = "children"
}
