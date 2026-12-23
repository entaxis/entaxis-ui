spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, TextRuns}

# A cell of a TableRow with how long something took, at the end of the cell; duration is in milliseconds. One the data does not have shows unknownMessage, never 0.
kitDurationCell : Component {
    symbol = "DurationCell"
    parameters = [kitDurationCell_p_id, kitDurationCell_p_duration, kitDurationCell_p_unknownMessage]
    body = kitDurationCell_n0
}

kitDurationCell_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitDurationCell_p_duration : Parameter {
    name = "duration"
    valueType = "Option<Natural>"
}

kitDurationCell_p_unknownMessage : Parameter {
    name = "unknownMessage"
    valueType = "Text"
    default = "unknown"
}

kitDurationCell_n0 : Body {
    form = Element
    element = kitDurationCell_n0_el
}

kitDurationCell_n0_el : Element {
    id = "n0"
    kind = Cell
    anchor = kitDurationCell_n0_id
    duration = kitDurationCell_n0_duration
    semantics = kitDurationCell_n0_sem
}

kitDurationCell_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitDurationCell_n0_duration : Binding {
    expression = "duration"
    dependencies = ["duration"]
}

kitDurationCell_n0_sem : Semantics {
    messages = [kitDurationCell_n0_unknownMessage]
}

kitDurationCell_n0_unknownMessage : MessageText {
    code = "unknown"
    text = kitDurationCell_n0_unknownMessage_text
}

kitDurationCell_n0_unknownMessage_text : TextRuns {
    runs = [kitDurationCell_n0_unknownMessage_text_r0]
}

kitDurationCell_n0_unknownMessage_text_r0 : Run {
    form = Binding
    binding = kitDurationCell_n0_unknownMessage_text_r0_v
}

kitDurationCell_n0_unknownMessage_text_r0_v : Binding {
    expression = "unknownMessage"
    dependencies = ["unknownMessage"]
}
