spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# The name of a Property.
kitPropertyName : Component {
    symbol = "PropertyName"
    parameters = [kitPropertyName_p_id]
    slots = [kitPropertyName_s_children]
    body = kitPropertyName_n0
}

kitPropertyName_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPropertyName_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitPropertyName_n0 : Body {
    form = Element
    element = kitPropertyName_n0_el
}

kitPropertyName_n0_el : Element {
    id = "n0"
    kind = DescriptionTerm
    anchor = kitPropertyName_n0_id
    text = kitPropertyName_n0_runs
}

kitPropertyName_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPropertyName_n0_runs : TextRuns {
    runs = [kitPropertyName_n0_r0]
}

kitPropertyName_n0_r0 : Run {
    form = SlotRef
    slot = kitPropertyName_n0_r0_slot
}

kitPropertyName_n0_r0_slot : SlotRef {
    name = "children"
}
