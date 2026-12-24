spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, TextRuns}

# A cell of one of the last rows of a DataTable with the largest of the numbers or durations of its column in the rows that show, for what does not add up, such as a level. largestMessage stands below it, so that nobody reads it as a sum, and missingMessage, filled with how many of them are unknown; without a known one it shows unknownMessage.
kitLargestCell : Component {
    symbol = "LargestCell"
    parameters = [kitLargestCell_p_id, kitLargestCell_p_unit, kitLargestCell_p_digits, kitLargestCell_p_unknownMessage, kitLargestCell_p_missingMessage, kitLargestCell_p_largestMessage]
    body = kitLargestCell_n0
}

kitLargestCell_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitLargestCell_p_unit : Parameter {
    name = "unit"
    valueType = "Option<Text>"
}

kitLargestCell_p_digits : Parameter {
    name = "digits"
    valueType = "Option<Natural>"
}

kitLargestCell_p_unknownMessage : Parameter {
    name = "unknownMessage"
    valueType = "Text"
    default = "unknown"
}

kitLargestCell_p_missingMessage : Parameter {
    name = "missingMessage"
    valueType = "Text"
    default = "{missing} unknown"
}

kitLargestCell_p_largestMessage : Parameter {
    name = "largestMessage"
    valueType = "Text"
    default = "largest"
}

kitLargestCell_n0 : Body {
    form = Element
    element = kitLargestCell_n0_el
}

kitLargestCell_n0_el : Element {
    id = "n0"
    kind = Cell
    anchor = kitLargestCell_n0_id
    unit = kitLargestCell_n0_unit
    total = Largest
    digits = kitLargestCell_n0_digits
    semantics = kitLargestCell_n0_sem
}

kitLargestCell_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitLargestCell_n0_unit : TextRuns {
    runs = [kitLargestCell_n0_unit_r0]
}

kitLargestCell_n0_unit_r0 : Run {
    form = Binding
    binding = kitLargestCell_n0_unit_r0_v
}

kitLargestCell_n0_unit_r0_v : Binding {
    expression = "unit"
    dependencies = ["unit"]
}

kitLargestCell_n0_digits : Binding {
    expression = "digits"
    dependencies = ["digits"]
}

kitLargestCell_n0_sem : Semantics {
    messages = [kitLargestCell_n0_unknownMessage, kitLargestCell_n0_missingMessage, kitLargestCell_n0_largestMessage]
}

kitLargestCell_n0_unknownMessage : MessageText {
    code = "unknown"
    text = kitLargestCell_n0_unknownMessage_text
}

kitLargestCell_n0_unknownMessage_text : TextRuns {
    runs = [kitLargestCell_n0_unknownMessage_text_r0]
}

kitLargestCell_n0_unknownMessage_text_r0 : Run {
    form = Binding
    binding = kitLargestCell_n0_unknownMessage_text_r0_v
}

kitLargestCell_n0_unknownMessage_text_r0_v : Binding {
    expression = "unknownMessage"
    dependencies = ["unknownMessage"]
}

kitLargestCell_n0_missingMessage : MessageText {
    code = "missing"
    text = kitLargestCell_n0_missingMessage_text
}

kitLargestCell_n0_missingMessage_text : TextRuns {
    runs = [kitLargestCell_n0_missingMessage_text_r0]
}

kitLargestCell_n0_missingMessage_text_r0 : Run {
    form = Binding
    binding = kitLargestCell_n0_missingMessage_text_r0_v
}

kitLargestCell_n0_missingMessage_text_r0_v : Binding {
    expression = "missingMessage"
    dependencies = ["missingMessage"]
}

kitLargestCell_n0_largestMessage : MessageText {
    code = "largest"
    text = kitLargestCell_n0_largestMessage_text
}

kitLargestCell_n0_largestMessage_text : TextRuns {
    runs = [kitLargestCell_n0_largestMessage_text_r0]
}

kitLargestCell_n0_largestMessage_text_r0 : Run {
    form = Binding
    binding = kitLargestCell_n0_largestMessage_text_r0_v
}

kitLargestCell_n0_largestMessage_text_r0_v : Binding {
    expression = "largestMessage"
    dependencies = ["largestMessage"]
}
