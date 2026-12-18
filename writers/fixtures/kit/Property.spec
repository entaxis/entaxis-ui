spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, SlotDecl, SlotRef}

# One named value of Properties, its PropertyName then its PropertyValue.
kitProperty : Component {
    symbol = "Property"
    parameters = [kitProperty_p_id]
    slots = [kitProperty_s_children]
    body = kitProperty_n0
}

kitProperty_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitProperty_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitProperty_n0 : Body {
    form = Element
    element = kitProperty_n0_el
}

kitProperty_n0_el : Element {
    id = "n0"
    kind = DescriptionGroup
    anchor = kitProperty_n0_id
    children = [kitProperty_n1]
}

kitProperty_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitProperty_n1 : Body {
    form = SlotRef
    slot = kitProperty_n1_slot
}

kitProperty_n1_slot : SlotRef {
    name = "children"
}
