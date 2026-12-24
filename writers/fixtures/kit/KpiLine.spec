spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, TextRuns}

# The past of a Kpi as a quiet line behind its number, drawn of points in time with a number each; a point without a value is a gap. Its text for a reader without the line is pastMessage, filled with the first, last, lowest and highest value; without a value there is no line and no text.
kitKpiLine : Component {
    symbol = "KpiLine"
    parameters = [kitKpiLine_p_id, kitKpiLine_p_points, kitKpiLine_p_pastMessage]
    body = kitKpiLine_n0
}

kitKpiLine_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitKpiLine_p_points : Parameter {
    name = "points"
    valueType = "List<ui::Point>"
}

kitKpiLine_p_pastMessage : Parameter {
    name = "pastMessage"
    valueType = "Text"
    default = "First {first}, last {last}, lowest {lowest}, highest {highest}"
}

kitKpiLine_n0 : Body {
    form = Element
    element = kitKpiLine_n0_el
}

kitKpiLine_n0_el : Element {
    id = "n0"
    kind = Line
    anchor = kitKpiLine_n0_id
    points = kitKpiLine_n0_points
    appearance = kitKpiLine_n0_app
    semantics = kitKpiLine_n0_sem
}

kitKpiLine_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitKpiLine_n0_points : Binding {
    expression = "points"
    dependencies = ["points"]
}

kitKpiLine_n0_app : Appearance {
    variant = kitKpiLine_n0_variant
}

kitKpiLine_n0_variant : TextRuns {
    runs = [kitKpiLine_n0_variant_r0]
}

kitKpiLine_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-kpi-line"
}

kitKpiLine_n0_sem : Semantics {
    messages = [kitKpiLine_n0_pastMessage]
}

kitKpiLine_n0_pastMessage : MessageText {
    code = "past"
    text = kitKpiLine_n0_pastMessage_text
}

kitKpiLine_n0_pastMessage_text : TextRuns {
    runs = [kitKpiLine_n0_pastMessage_text_r0]
}

kitKpiLine_n0_pastMessage_text_r0 : Run {
    form = Binding
    binding = kitKpiLine_n0_pastMessage_text_r0_v
}

kitKpiLine_n0_pastMessage_text_r0_v : Binding {
    expression = "pastMessage"
    dependencies = ["pastMessage"]
}
