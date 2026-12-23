spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# The steps a thing goes through, side by side in their order; each child is a Step. The steps of tracks one below the other stand in the same columns.
kitStepTrack : Component {
    symbol = "StepTrack"
    parameters = [kitStepTrack_p_id]
    slots = [kitStepTrack_s_children]
    body = kitStepTrack_n0
}

kitStepTrack_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitStepTrack_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitStepTrack_n0 : Body {
    form = Element
    element = kitStepTrack_n0_el
}

kitStepTrack_n0_el : Element {
    id = "n0"
    kind = OrderedList
    anchor = kitStepTrack_n0_id
    appearance = kitStepTrack_n0_app
    children = [kitStepTrack_n1]
}

kitStepTrack_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitStepTrack_n0_app : Appearance {
    variant = kitStepTrack_n0_variant
}

kitStepTrack_n0_variant : TextRuns {
    runs = [kitStepTrack_n0_variant_r0]
}

kitStepTrack_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-step-track"
}

kitStepTrack_n1 : Body {
    form = SlotRef
    slot = kitStepTrack_n1_slot
}

kitStepTrack_n1_slot : SlotRef {
    name = "children"
}
