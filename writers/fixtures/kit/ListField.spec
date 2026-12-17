spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A list of values the person adds and removes, empty at first; each item is the control in the body, named item, and the draft holds the list of their values in their order under the form key. Put the control of one item in the body.
kitListField : Component {
    symbol = "ListField"
    parameters = [kitListField_p_id, kitListField_p_name, kitListField_p_label]
    slots = [kitListField_s_children]
    body = kitListField_n0
}

kitListField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitListField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitListField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitListField_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitListField_n0 : Body {
    form = Element
    element = kitListField_n0_el
}

kitListField_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitListField_n0_id
    field = kitListField_n0_name
    appearance = kitListField_n0_app
    semantics = kitListField_n0_sem
    children = [kitListField_n1]
}

kitListField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitListField_n0_name : TextRuns {
    runs = [kitListField_n0_name_r0]
}

kitListField_n0_name_r0 : Run {
    form = Binding
    binding = kitListField_n0_name_r0_v
}

kitListField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitListField_n0_app : Appearance {
    variant = kitListField_n0_variant
}

kitListField_n0_variant : TextRuns {
    runs = [kitListField_n0_variant_r0]
}

kitListField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-list"
}

kitListField_n0_sem : Semantics {
    role = Group
    control = ListField
    label = kitListField_n0_label
}

kitListField_n0_label : TextRuns {
    runs = [kitListField_n0_label_r0]
}

kitListField_n0_label_r0 : Run {
    form = Binding
    binding = kitListField_n0_label_r0_v
}

kitListField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitListField_n1 : Body {
    form = SlotRef
    slot = kitListField_n1_slot
}

kitListField_n1_slot : SlotRef {
    name = "children"
}
