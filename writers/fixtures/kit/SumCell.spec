spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, TextRuns}

# A cell of one of the last rows of a DataTable with the sum of the numbers or durations of its column in the rows that show. missingMessage stands beside it, filled with how many of them are unknown; without a known one it shows unknownMessage. The row hides while the table shows no other row.
kitSumCell : Component {
    symbol = "SumCell"
    parameters = [kitSumCell_p_id, kitSumCell_p_unit, kitSumCell_p_digits, kitSumCell_p_unknownMessage, kitSumCell_p_missingMessage]
    body = kitSumCell_n0
}

kitSumCell_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitSumCell_p_unit : Parameter {
    name = "unit"
    valueType = "Option<Text>"
}

kitSumCell_p_digits : Parameter {
    name = "digits"
    valueType = "Option<Natural>"
}

kitSumCell_p_unknownMessage : Parameter {
    name = "unknownMessage"
    valueType = "Text"
    default = "unknown"
}

kitSumCell_p_missingMessage : Parameter {
    name = "missingMessage"
    valueType = "Text"
    default = "{missing} unknown"
}

kitSumCell_n0 : Body {
    form = Element
    element = kitSumCell_n0_el
}

kitSumCell_n0_el : Element {
    id = "n0"
    kind = Cell
    anchor = kitSumCell_n0_id
    unit = kitSumCell_n0_unit
    total = Sum
    digits = kitSumCell_n0_digits
    semantics = kitSumCell_n0_sem
}

kitSumCell_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitSumCell_n0_unit : TextRuns {
    runs = [kitSumCell_n0_unit_r0]
}

kitSumCell_n0_unit_r0 : Run {
    form = Binding
    binding = kitSumCell_n0_unit_r0_v
}

kitSumCell_n0_unit_r0_v : Binding {
    expression = "unit"
    dependencies = ["unit"]
}

kitSumCell_n0_digits : Binding {
    expression = "digits"
    dependencies = ["digits"]
}

kitSumCell_n0_sem : Semantics {
    messages = [kitSumCell_n0_unknownMessage, kitSumCell_n0_missingMessage]
}

kitSumCell_n0_unknownMessage : MessageText {
    code = "unknown"
    text = kitSumCell_n0_unknownMessage_text
}

kitSumCell_n0_unknownMessage_text : TextRuns {
    runs = [kitSumCell_n0_unknownMessage_text_r0]
}

kitSumCell_n0_unknownMessage_text_r0 : Run {
    form = Binding
    binding = kitSumCell_n0_unknownMessage_text_r0_v
}

kitSumCell_n0_unknownMessage_text_r0_v : Binding {
    expression = "unknownMessage"
    dependencies = ["unknownMessage"]
}

kitSumCell_n0_missingMessage : MessageText {
    code = "missing"
    text = kitSumCell_n0_missingMessage_text
}

kitSumCell_n0_missingMessage_text : TextRuns {
    runs = [kitSumCell_n0_missingMessage_text_r0]
}

kitSumCell_n0_missingMessage_text_r0 : Run {
    form = Binding
    binding = kitSumCell_n0_missingMessage_text_r0_v
}

kitSumCell_n0_missingMessage_text_r0_v : Binding {
    expression = "missingMessage"
    dependencies = ["missingMessage"]
}
