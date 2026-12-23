spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# A muted note in place of the value of a Property, such as the word a page shows for an empty text.
kitPropertyNote : Component {
    symbol = "PropertyNote"
    parameters = [kitPropertyNote_p_id]
    slots = [kitPropertyNote_s_children]
    body = kitPropertyNote_n0
}

kitPropertyNote_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPropertyNote_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPropertyNote_n0 : Body {
    form = Element
    element = kitPropertyNote_n0_el
}

kitPropertyNote_n0_el : Element {
    id = "n0"
    kind = DescriptionDetails
    anchor = kitPropertyNote_n0_id
    appearance = kitPropertyNote_n0_app
    children = [kitPropertyNote_n1]
}

kitPropertyNote_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPropertyNote_n0_app : Appearance {
    variant = kitPropertyNote_n0_variant
}

kitPropertyNote_n0_variant : TextRuns {
    runs = [kitPropertyNote_n0_variant_r0]
}

kitPropertyNote_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-property-note"
}

kitPropertyNote_n1 : Body {
    form = SlotRef
    slot = kitPropertyNote_n1_slot
}

kitPropertyNote_n1_slot : SlotRef {
    name = "children"
}
