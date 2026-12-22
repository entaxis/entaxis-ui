spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# One value of a Filter, chosen by its text; its value is the text of the rows' badges it chooses, and one without a value chooses every row.
kitFilterOption : Component {
    symbol = "FilterOption"
    parameters = [kitFilterOption_p_id, kitFilterOption_p_value]
    slots = [kitFilterOption_s_children]
    body = kitFilterOption_n0
}

kitFilterOption_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitFilterOption_p_value : Parameter {
    name = "value"
    valueType = "Option<Text>"
}

kitFilterOption_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitFilterOption_n0 : Body {
    form = Element
    element = kitFilterOption_n0_el
}

kitFilterOption_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitFilterOption_n0_id
    text = kitFilterOption_n0_runs
    value = kitFilterOption_n0_value
    semantics = kitFilterOption_n0_sem
}

kitFilterOption_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitFilterOption_n0_runs : TextRuns {
    runs = [kitFilterOption_n0_r0]
}

kitFilterOption_n0_r0 : Run {
    form = SlotRef
    slot = kitFilterOption_n0_r0_slot
}

kitFilterOption_n0_r0_slot : SlotRef {
    name = "children"
}

kitFilterOption_n0_value : TextRuns {
    runs = [kitFilterOption_n0_value_r0]
}

kitFilterOption_n0_value_r0 : Run {
    form = Binding
    binding = kitFilterOption_n0_value_r0_v
}

kitFilterOption_n0_value_r0_v : Binding {
    expression = "value"
    dependencies = ["value"]
}

kitFilterOption_n0_sem : Semantics {
    role = Option
    control = Option
}
