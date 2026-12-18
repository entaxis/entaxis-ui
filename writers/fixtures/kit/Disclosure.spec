spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A section closed at first, which the person opens and closes by its label; its children show while it is open.
kitDisclosure : Component {
    symbol = "Disclosure"
    parameters = [kitDisclosure_p_id, kitDisclosure_p_label]
    slots = [kitDisclosure_s_children]
    body = kitDisclosure_n0
}

kitDisclosure_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitDisclosure_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitDisclosure_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitDisclosure_n0 : Body {
    form = Element
    element = kitDisclosure_n0_el
}

kitDisclosure_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitDisclosure_n0_id
    appearance = kitDisclosure_n0_app
    semantics = kitDisclosure_n0_sem
    children = [kitDisclosure_n1]
}

kitDisclosure_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitDisclosure_n0_app : Appearance {
    variant = kitDisclosure_n0_variant
}

kitDisclosure_n0_variant : TextRuns {
    runs = [kitDisclosure_n0_variant_r0]
}

kitDisclosure_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-disclosure"
}

kitDisclosure_n0_sem : Semantics {
    role = Group
    control = Disclosure
    label = kitDisclosure_n0_label
}

kitDisclosure_n0_label : TextRuns {
    runs = [kitDisclosure_n0_label_r0]
}

kitDisclosure_n0_label_r0 : Run {
    form = Binding
    binding = kitDisclosure_n0_label_r0_v
}

kitDisclosure_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitDisclosure_n1 : Body {
    form = SlotRef
    slot = kitDisclosure_n1_slot
}

kitDisclosure_n1_slot : SlotRef {
    name = "children"
}
