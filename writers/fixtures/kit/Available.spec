spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A short note that an action is available, such as the state an event leaves; a Disclosure that holds one is available, as one given available is, and the first available one in an ActionRow is its primary action.
kitAvailable : Component {
    symbol = "Available"
    parameters = [kitAvailable_p_id]
    slots = [kitAvailable_s_children]
    body = kitAvailable_n0
}

kitAvailable_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitAvailable_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitAvailable_n0 : Body {
    form = Element
    element = kitAvailable_n0_el
}

kitAvailable_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitAvailable_n0_id
    text = kitAvailable_n0_runs
    appearance = kitAvailable_n0_app
    semantics = kitAvailable_n0_sem
}

kitAvailable_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitAvailable_n0_runs : TextRuns {
    runs = [kitAvailable_n0_r0]
}

kitAvailable_n0_r0 : Run {
    form = SlotRef
    slot = kitAvailable_n0_r0_slot
}

kitAvailable_n0_r0_slot : SlotRef {
    name = "children"
}

kitAvailable_n0_app : Appearance {
    variant = kitAvailable_n0_variant
}

kitAvailable_n0_variant : TextRuns {
    runs = [kitAvailable_n0_variant_r0]
}

kitAvailable_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-available"
}

kitAvailable_n0_sem : Semantics {
    role = Paragraph
}
