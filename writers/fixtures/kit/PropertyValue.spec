spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, SlotDecl, SlotRef}

# The value of a Property; it holds text, or kit elements such as a badge, a link or a list.
kitPropertyValue : Component {
    symbol = "PropertyValue"
    parameters = [kitPropertyValue_p_id]
    slots = [kitPropertyValue_s_children]
    body = kitPropertyValue_n0
}

kitPropertyValue_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPropertyValue_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPropertyValue_n0 : Body {
    form = Element
    element = kitPropertyValue_n0_el
}

kitPropertyValue_n0_el : Element {
    id = "n0"
    kind = DescriptionDetails
    anchor = kitPropertyValue_n0_id
    children = [kitPropertyValue_n1]
}

kitPropertyValue_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPropertyValue_n1 : Body {
    form = SlotRef
    slot = kitPropertyValue_n1_slot
}

kitPropertyValue_n1_slot : SlotRef {
    name = "children"
}
