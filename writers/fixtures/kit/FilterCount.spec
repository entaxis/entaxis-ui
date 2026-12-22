spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# How many of the rows of a Filtered show, by shownMessage, which names both numbers; its text is what the page says while no script runs, when every row shows.
kitFilterCount : Component {
    symbol = "FilterCount"
    parameters = [kitFilterCount_p_id, kitFilterCount_p_shownMessage]
    slots = [kitFilterCount_s_children]
    body = kitFilterCount_n0
}

kitFilterCount_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitFilterCount_p_shownMessage : Parameter {
    name = "shownMessage"
    valueType = "Text"
    default = "{shown} of {total}"
}

kitFilterCount_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitFilterCount_n0 : Body {
    form = Element
    element = kitFilterCount_n0_el
}

kitFilterCount_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitFilterCount_n0_id
    text = kitFilterCount_n0_runs
    appearance = kitFilterCount_n0_app
    semantics = kitFilterCount_n0_sem
}

kitFilterCount_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitFilterCount_n0_runs : TextRuns {
    runs = [kitFilterCount_n0_r0]
}

kitFilterCount_n0_r0 : Run {
    form = SlotRef
    slot = kitFilterCount_n0_r0_slot
}

kitFilterCount_n0_r0_slot : SlotRef {
    name = "children"
}

kitFilterCount_n0_app : Appearance {
    variant = kitFilterCount_n0_variant
}

kitFilterCount_n0_variant : TextRuns {
    runs = [kitFilterCount_n0_variant_r0]
}

kitFilterCount_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-filter-count"
}

kitFilterCount_n0_sem : Semantics {
    role = Status
    control = FilterCount
    messages = [kitFilterCount_n0_shownMessage]
}

kitFilterCount_n0_shownMessage : MessageText {
    code = "shown"
    text = kitFilterCount_n0_shownMessage_text
}

kitFilterCount_n0_shownMessage_text : TextRuns {
    runs = [kitFilterCount_n0_shownMessage_text_r0]
}

kitFilterCount_n0_shownMessage_text_r0 : Run {
    form = Binding
    binding = kitFilterCount_n0_shownMessage_text_r0_v
}

kitFilterCount_n0_shownMessage_text_r0_v : Binding {
    expression = "shownMessage"
    dependencies = ["shownMessage"]
}
