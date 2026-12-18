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
    content = Inline
}

kitPropertyNote_n0 : Body {
    form = Element
    element = kitPropertyNote_n0_el
}

kitPropertyNote_n0_el : Element {
    id = "n0"
    kind = DescriptionDetails
    anchor = kitPropertyNote_n0_id
    text = kitPropertyNote_n0_runs
    appearance = kitPropertyNote_n0_app
}

kitPropertyNote_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPropertyNote_n0_runs : TextRuns {
    runs = [kitPropertyNote_n0_r0]
}

kitPropertyNote_n0_r0 : Run {
    form = SlotRef
    slot = kitPropertyNote_n0_r0_slot
}

kitPropertyNote_n0_r0_slot : SlotRef {
    name = "children"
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
