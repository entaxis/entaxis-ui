spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A button that opens a list of links over what stands below it; its children are TextLink components, and a link chosen closes it.
kitMenu : Component {
    symbol = "Menu"
    parameters = [kitMenu_p_id, kitMenu_p_label]
    slots = [kitMenu_s_children]
    body = kitMenu_n0
}

kitMenu_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitMenu_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitMenu_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitMenu_n0 : Body {
    form = Element
    element = kitMenu_n0_el
}

kitMenu_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitMenu_n0_id
    appearance = kitMenu_n0_app
    semantics = kitMenu_n0_sem
    children = [kitMenu_n1]
}

kitMenu_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitMenu_n0_app : Appearance {
    variant = kitMenu_n0_variant
}

kitMenu_n0_variant : TextRuns {
    runs = [kitMenu_n0_variant_r0]
}

kitMenu_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-menu"
}

kitMenu_n0_sem : Semantics {
    role = Group
    control = Disclosure
    label = kitMenu_n0_label
}

kitMenu_n0_label : TextRuns {
    runs = [kitMenu_n0_label_r0]
}

kitMenu_n0_label_r0 : Run {
    form = Binding
    binding = kitMenu_n0_label_r0_v
}

kitMenu_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitMenu_n1 : Body {
    form = SlotRef
    slot = kitMenu_n1_slot
}

kitMenu_n1_slot : SlotRef {
    name = "children"
}
