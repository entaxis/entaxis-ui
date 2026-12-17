spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# One labelled choice group. Its direct children are Tab components.
kitTabs : Component {
    symbol = "Tabs"
    parameters = [kitTabs_p_id, kitTabs_p_label]
    slots = [kitTabs_s_children]
    body = kitTabs_n0
}

kitTabs_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTabs_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitTabs_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitTabs_n0 : Body {
    form = Element
    element = kitTabs_n0_el
}

kitTabs_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitTabs_n0_id
    appearance = kitTabs_n0_app
    semantics = kitTabs_n0_sem
    children = [kitTabs_n1]
}

kitTabs_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTabs_n0_app : Appearance {
    variant = kitTabs_n0_variant
}

kitTabs_n0_variant : TextRuns {
    runs = [kitTabs_n0_variant_r0]
}

kitTabs_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-tabs"
}

kitTabs_n0_sem : Semantics {
    role = Group
    control = Tabs
    label = kitTabs_n0_label
}

kitTabs_n0_label : TextRuns {
    runs = [kitTabs_n0_label_r0]
}

kitTabs_n0_label_r0 : Run {
    form = Binding
    binding = kitTabs_n0_label_r0_v
}

kitTabs_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitTabs_n1 : Body {
    form = SlotRef
    slot = kitTabs_n1_slot
}

kitTabs_n1_slot : SlotRef {
    name = "children"
}
