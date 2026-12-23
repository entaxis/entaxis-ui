spec 0.1

package ui::kit

use ui::{Appearance, Argument, Binding, Body, Call, Component, Element, Parameter, Run, SlotFill, TextRuns}

# One step of a StepTrack, its name above the word of its state. Each tone has a mark of its own shape before the word, so a state shows without its color; tones maps the words of the page to their tones by their text, as it does for a Badge.
kitStep : Component {
    symbol = "Step"
    parameters = [kitStep_p_id, kitStep_p_name, kitStep_p_state, kitStep_p_tones]
    body = kitStep_n0
}

kitStep_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitStep_p_name : Parameter {
    name = "name"
    valueType = "Value"
}

kitStep_p_state : Parameter {
    name = "state"
    valueType = "Value"
}

kitStep_p_tones : Parameter {
    name = "tones"
    valueType = "Text"
    default = "Open=neutral, Running=info, Done=ok, Failed=error, Stopped=warn, *=neutral"
}

kitStep_n0 : Body {
    form = Element
    element = kitStep_n0_el
}

kitStep_n0_el : Element {
    id = "n0"
    kind = ListItem
    anchor = kitStep_n0_id
    appearance = kitStep_n0_app
    children = [kitStep_n1, kitStep_n2]
}

kitStep_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitStep_n0_app : Appearance {
    variant = kitStep_n0_variant
}

kitStep_n0_variant : TextRuns {
    runs = [kitStep_n0_variant_r0]
}

kitStep_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-step"
}

kitStep_n1 : Body {
    form = Call
    call = kitStep_n1_call
}

kitStep_n1_call : Call {
    component = kitLabel
    arguments = [kitStep_n1_a_id]
    slots = [kitStep_n1_children]
}

kitStep_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

kitStep_n1_children : SlotFill {
    slot = "children"
    content = [kitStep_n1_text]
}

kitStep_n1_text : Body {
    form = TextRuns
    runs = kitStep_n1_runs
}

kitStep_n1_runs : TextRuns {
    runs = [kitStep_n1_r0]
}

kitStep_n1_r0 : Run {
    form = Binding
    binding = kitStep_n1_r0_v
}

kitStep_n1_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitStep_n2 : Body {
    form = Call
    call = kitStep_n2_call
}

kitStep_n2_call : Call {
    component = kitBadge
    arguments = [kitStep_n2_a_id, kitStep_n2_a_tone, kitStep_n2_a_tones]
    slots = [kitStep_n2_children]
}

kitStep_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

kitStep_n2_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = kitStep_n2_a_tone_v
}

kitStep_n2_a_tone_v : Binding {
    expression = "state"
    dependencies = ["state"]
}

kitStep_n2_a_tones : Argument {
    parameter = "tones"
    form = Binding
    value = kitStep_n2_a_tones_v
}

kitStep_n2_a_tones_v : Binding {
    expression = "tones"
    dependencies = ["tones"]
}

kitStep_n2_children : SlotFill {
    slot = "children"
    content = [kitStep_n2_text]
}

kitStep_n2_text : Body {
    form = TextRuns
    runs = kitStep_n2_runs
}

kitStep_n2_runs : TextRuns {
    runs = [kitStep_n2_r0]
}

kitStep_n2_r0 : Run {
    form = Binding
    binding = kitStep_n2_r0_v
}

kitStep_n2_r0_v : Binding {
    expression = "state"
    dependencies = ["state"]
}
