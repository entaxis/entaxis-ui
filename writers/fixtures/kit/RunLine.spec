spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# One line a run in the page wrote, as code; stream, the line's stream, tones it, standard error as an error and the host's channel as a warning.
kitRunLine : Component {
    symbol = "RunLine"
    parameters = [kitRunLine_p_id, kitRunLine_p_stream]
    slots = [kitRunLine_s_children]
    body = kitRunLine_n0
}

kitRunLine_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitRunLine_p_stream : Parameter {
    name = "stream"
    valueType = "Value"
    default = "Stdout"
}

kitRunLine_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitRunLine_n0 : Body {
    form = Element
    element = kitRunLine_n0_el
}

kitRunLine_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitRunLine_n0_id
    text = kitRunLine_n0_runs
    appearance = kitRunLine_n0_app
    semantics = kitRunLine_n0_sem
}

kitRunLine_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitRunLine_n0_runs : TextRuns {
    runs = [kitRunLine_n0_r0]
}

kitRunLine_n0_r0 : Run {
    form = SlotRef
    slot = kitRunLine_n0_r0_slot
}

kitRunLine_n0_r0_slot : SlotRef {
    name = "children"
}

kitRunLine_n0_app : Appearance {
    variant = kitRunLine_n0_variant
    tone = kitRunLine_n0_tone
    tones = kitRunLine_n0_tones
}

kitRunLine_n0_variant : TextRuns {
    runs = [kitRunLine_n0_variant_r0]
}

kitRunLine_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-run-line"
}

kitRunLine_n0_tone : TextRuns {
    runs = [kitRunLine_n0_tone_r0]
}

kitRunLine_n0_tone_r0 : Run {
    form = Binding
    binding = kitRunLine_n0_tone_r0_v
}

kitRunLine_n0_tone_r0_v : Binding {
    expression = "stream"
    dependencies = ["stream"]
}

kitRunLine_n0_tones : TextRuns {
    runs = [kitRunLine_n0_tones_r0]
}

kitRunLine_n0_tones_r0 : Run {
    form = Literal
    literal = "Stderr=error, Channel=warn, *=neutral"
}

kitRunLine_n0_sem : Semantics {
    role = Code
}
