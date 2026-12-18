spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# The value of a Property.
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
    content = Inline
}

kitPropertyValue_n0 : Body {
    form = Element
    element = kitPropertyValue_n0_el
}

kitPropertyValue_n0_el : Element {
    id = "n0"
    kind = DescriptionDetails
    anchor = kitPropertyValue_n0_id
    text = kitPropertyValue_n0_runs
}

kitPropertyValue_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPropertyValue_n0_runs : TextRuns {
    runs = [kitPropertyValue_n0_r0]
}

kitPropertyValue_n0_r0 : Run {
    form = SlotRef
    slot = kitPropertyValue_n0_r0_slot
}

kitPropertyValue_n0_r0_slot : SlotRef {
    name = "children"
}
