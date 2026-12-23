spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, TextRuns}

# A cell of a TableRow with a number of its column, at the end of the cell with its thousands apart, so numbers below one another compare; digits is how many stand after its point, as many as it has without it. A number the data does not have shows unknownMessage, never 0.
kitFigureCell : Component {
    symbol = "FigureCell"
    parameters = [kitFigureCell_p_id, kitFigureCell_p_number, kitFigureCell_p_unit, kitFigureCell_p_digits, kitFigureCell_p_unknownMessage]
    body = kitFigureCell_n0
}

kitFigureCell_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitFigureCell_p_number : Parameter {
    name = "number"
    valueType = "Option<Value>"
}

kitFigureCell_p_unit : Parameter {
    name = "unit"
    valueType = "Option<Text>"
}

kitFigureCell_p_digits : Parameter {
    name = "digits"
    valueType = "Option<Natural>"
}

kitFigureCell_p_unknownMessage : Parameter {
    name = "unknownMessage"
    valueType = "Text"
    default = "unknown"
}

kitFigureCell_n0 : Body {
    form = Element
    element = kitFigureCell_n0_el
}

kitFigureCell_n0_el : Element {
    id = "n0"
    kind = Cell
    anchor = kitFigureCell_n0_id
    unit = kitFigureCell_n0_unit
    number = kitFigureCell_n0_number
    digits = kitFigureCell_n0_digits
    semantics = kitFigureCell_n0_sem
}

kitFigureCell_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitFigureCell_n0_unit : TextRuns {
    runs = [kitFigureCell_n0_unit_r0]
}

kitFigureCell_n0_unit_r0 : Run {
    form = Binding
    binding = kitFigureCell_n0_unit_r0_v
}

kitFigureCell_n0_unit_r0_v : Binding {
    expression = "unit"
    dependencies = ["unit"]
}

kitFigureCell_n0_number : Binding {
    expression = "number"
    dependencies = ["number"]
}

kitFigureCell_n0_digits : Binding {
    expression = "digits"
    dependencies = ["digits"]
}

kitFigureCell_n0_sem : Semantics {
    messages = [kitFigureCell_n0_unknownMessage]
}

kitFigureCell_n0_unknownMessage : MessageText {
    code = "unknown"
    text = kitFigureCell_n0_unknownMessage_text
}

kitFigureCell_n0_unknownMessage_text : TextRuns {
    runs = [kitFigureCell_n0_unknownMessage_text_r0]
}

kitFigureCell_n0_unknownMessage_text_r0 : Run {
    form = Binding
    binding = kitFigureCell_n0_unknownMessage_text_r0_v
}

kitFigureCell_n0_unknownMessage_text_r0_v : Binding {
    expression = "unknownMessage"
    dependencies = ["unknownMessage"]
}
