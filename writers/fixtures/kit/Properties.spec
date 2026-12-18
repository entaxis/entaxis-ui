spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# A list of named values; each child is one Property. The names line up in a column, and a value goes below its name where the list is narrow.
kitProperties : Component {
    symbol = "Properties"
    parameters = [kitProperties_p_id]
    slots = [kitProperties_s_children]
    body = kitProperties_n0
}

kitProperties_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitProperties_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitProperties_n0 : Body {
    form = Element
    element = kitProperties_n0_el
}

kitProperties_n0_el : Element {
    id = "n0"
    kind = DescriptionList
    anchor = kitProperties_n0_id
    appearance = kitProperties_n0_app
    children = [kitProperties_n1]
}

kitProperties_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitProperties_n0_app : Appearance {
    variant = kitProperties_n0_variant
}

kitProperties_n0_variant : TextRuns {
    runs = [kitProperties_n0_variant_r0]
}

kitProperties_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-properties"
}

kitProperties_n1 : Body {
    form = SlotRef
    slot = kitProperties_n1_slot
}

kitProperties_n1_slot : SlotRef {
    name = "children"
}
