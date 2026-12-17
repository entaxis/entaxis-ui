spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# One member of a Choice; its value is what the Choice gives the draft, its visible text can change independently.
kitOption : Component {
    symbol = "Option"
    parameters = [kitOption_p_id, kitOption_p_value]
    slots = [kitOption_s_children]
    body = kitOption_n0
}

kitOption_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitOption_p_value : Parameter {
    name = "value"
    valueType = "Text"
}

kitOption_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitOption_n0 : Body {
    form = Element
    element = kitOption_n0_el
}

kitOption_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitOption_n0_id
    text = kitOption_n0_runs
    value = kitOption_n0_value
    semantics = kitOption_n0_sem
}

kitOption_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitOption_n0_runs : TextRuns {
    runs = [kitOption_n0_r0]
}

kitOption_n0_r0 : Run {
    form = SlotRef
    slot = kitOption_n0_r0_slot
}

kitOption_n0_r0_slot : SlotRef {
    name = "children"
}

kitOption_n0_value : TextRuns {
    runs = [kitOption_n0_value_r0]
}

kitOption_n0_value_r0 : Run {
    form = Binding
    binding = kitOption_n0_value_r0_v
}

kitOption_n0_value_r0_v : Binding {
    expression = "value"
    dependencies = ["value"]
}

kitOption_n0_sem : Semantics {
    role = Option
    control = Option
}
