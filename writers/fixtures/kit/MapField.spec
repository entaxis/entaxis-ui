spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A map of distinct keys to values the person adds and removes, empty at first; each entry is the controls in the body, named key and value, and the draft holds the list of the entries, each its key and value, in their order under the form key. Put the controls of one entry in the body.
kitMapField : Component {
    symbol = "MapField"
    parameters = [kitMapField_p_id, kitMapField_p_name, kitMapField_p_label]
    slots = [kitMapField_s_children]
    body = kitMapField_n0
}

kitMapField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitMapField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitMapField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitMapField_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitMapField_n0 : Body {
    form = Element
    element = kitMapField_n0_el
}

kitMapField_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitMapField_n0_id
    field = kitMapField_n0_name
    appearance = kitMapField_n0_app
    semantics = kitMapField_n0_sem
    children = [kitMapField_n1]
}

kitMapField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitMapField_n0_name : TextRuns {
    runs = [kitMapField_n0_name_r0]
}

kitMapField_n0_name_r0 : Run {
    form = Binding
    binding = kitMapField_n0_name_r0_v
}

kitMapField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitMapField_n0_app : Appearance {
    variant = kitMapField_n0_variant
}

kitMapField_n0_variant : TextRuns {
    runs = [kitMapField_n0_variant_r0]
}

kitMapField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-map"
}

kitMapField_n0_sem : Semantics {
    role = Group
    control = MapField
    label = kitMapField_n0_label
}

kitMapField_n0_label : TextRuns {
    runs = [kitMapField_n0_label_r0]
}

kitMapField_n0_label_r0 : Run {
    form = Binding
    binding = kitMapField_n0_label_r0_v
}

kitMapField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitMapField_n1 : Body {
    form = SlotRef
    slot = kitMapField_n1_slot
}

kitMapField_n1_slot : SlotRef {
    name = "children"
}
