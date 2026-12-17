spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A required, single-line field for a natural number, written as digits; the draft holds them under its form key. Put the instructions in the body; aboveMessage names a number above the largest natural, by its label and the entry.
kitNaturalField : Component {
    symbol = "NaturalField"
    parameters = [kitNaturalField_p_id, kitNaturalField_p_name, kitNaturalField_p_label, kitNaturalField_p_aboveMessage]
    slots = [kitNaturalField_s_children]
    body = kitNaturalField_n0
}

kitNaturalField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitNaturalField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitNaturalField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitNaturalField_p_aboveMessage : Parameter {
    name = "aboveMessage"
    valueType = "Text"
    default = "{label} holds {entry}, which is above {limit}"
}

kitNaturalField_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitNaturalField_n0 : Body {
    form = Element
    element = kitNaturalField_n0_el
}

kitNaturalField_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitNaturalField_n0_id
    text = kitNaturalField_n0_runs
    field = kitNaturalField_n0_name
    appearance = kitNaturalField_n0_app
    semantics = kitNaturalField_n0_sem
}

kitNaturalField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitNaturalField_n0_runs : TextRuns {
    runs = [kitNaturalField_n0_r0]
}

kitNaturalField_n0_r0 : Run {
    form = SlotRef
    slot = kitNaturalField_n0_r0_slot
}

kitNaturalField_n0_r0_slot : SlotRef {
    name = "children"
}

kitNaturalField_n0_name : TextRuns {
    runs = [kitNaturalField_n0_name_r0]
}

kitNaturalField_n0_name_r0 : Run {
    form = Binding
    binding = kitNaturalField_n0_name_r0_v
}

kitNaturalField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitNaturalField_n0_app : Appearance {
    variant = kitNaturalField_n0_variant
}

kitNaturalField_n0_variant : TextRuns {
    runs = [kitNaturalField_n0_variant_r0]
}

kitNaturalField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-field"
}

kitNaturalField_n0_sem : Semantics {
    role = Field
    control = NaturalField
    label = kitNaturalField_n0_label
    messages = [kitNaturalField_n0_aboveMessage]
}

kitNaturalField_n0_aboveMessage : MessageText {
    code = "above"
    text = kitNaturalField_n0_aboveMessage_text
}

kitNaturalField_n0_aboveMessage_text : TextRuns {
    runs = [kitNaturalField_n0_aboveMessage_text_r0]
}

kitNaturalField_n0_aboveMessage_text_r0 : Run {
    form = Binding
    binding = kitNaturalField_n0_aboveMessage_text_r0_v
}

kitNaturalField_n0_aboveMessage_text_r0_v : Binding {
    expression = "aboveMessage"
    dependencies = ["aboveMessage"]
}

kitNaturalField_n0_label : TextRuns {
    runs = [kitNaturalField_n0_label_r0]
}

kitNaturalField_n0_label_r0 : Run {
    form = Binding
    binding = kitNaturalField_n0_label_r0_v
}

kitNaturalField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
