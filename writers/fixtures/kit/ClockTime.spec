spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, TextRuns}

# When something happened, by the clock of its reader, with the date unless it was today; at is milliseconds since 1970 in UTC. Without an at it is empty.
kitClockTime : Component {
    symbol = "ClockTime"
    parameters = [kitClockTime_p_id, kitClockTime_p_at]
    body = kitClockTime_n0
}

kitClockTime_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitClockTime_p_at : Parameter {
    name = "at"
    valueType = "Option<Natural>"
}

kitClockTime_n0 : Body {
    form = Element
    element = kitClockTime_n0_el
}

kitClockTime_n0_el : Element {
    id = "n0"
    kind = Time
    anchor = kitClockTime_n0_id
    at = kitClockTime_n0_at
    appearance = kitClockTime_n0_app
}

kitClockTime_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitClockTime_n0_at : Binding {
    expression = "at"
    dependencies = ["at"]
}

kitClockTime_n0_app : Appearance {
    variant = kitClockTime_n0_variant
}

kitClockTime_n0_variant : TextRuns {
    runs = [kitClockTime_n0_variant_r0]
}

kitClockTime_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-clock-time"
}
