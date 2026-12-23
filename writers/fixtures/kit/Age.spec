spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, TextRuns}

# How long something took, from since to until; without an until how long it has run, which counts on every second while the page is open. Each time is milliseconds since 1970 in UTC. asOf is the time of the answer that holds since, by the clock of its service; without it the clock of the page counts. Without a since it is empty.
kitAge : Component {
    symbol = "Age"
    parameters = [kitAge_p_id, kitAge_p_since, kitAge_p_until, kitAge_p_asOf]
    body = kitAge_n0
}

kitAge_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitAge_p_since : Parameter {
    name = "since"
    valueType = "Option<Natural>"
}

kitAge_p_until : Parameter {
    name = "until"
    valueType = "Option<Natural>"
}

kitAge_p_asOf : Parameter {
    name = "asOf"
    valueType = "Option<Natural>"
}

kitAge_n0 : Body {
    form = Element
    element = kitAge_n0_el
}

kitAge_n0_el : Element {
    id = "n0"
    kind = Time
    anchor = kitAge_n0_id
    since = kitAge_n0_since
    until = kitAge_n0_until
    asOf = kitAge_n0_asOf
    appearance = kitAge_n0_app
}

kitAge_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitAge_n0_since : Binding {
    expression = "since"
    dependencies = ["since"]
}

kitAge_n0_until : Binding {
    expression = "until"
    dependencies = ["until"]
}

kitAge_n0_asOf : Binding {
    expression = "asOf"
    dependencies = ["asOf"]
}

kitAge_n0_app : Appearance {
    variant = kitAge_n0_variant
}

kitAge_n0_variant : TextRuns {
    runs = [kitAge_n0_variant_r0]
}

kitAge_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-age"
}
