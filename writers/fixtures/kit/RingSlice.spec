spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# One part of a RingChart; the body is its label and value its value, shown at the end of its row; its tone, neutral, ok, info, warn or error, colors its arc and its dot; with tones, tone is a value of any kind that tones maps to its tone by its text, the entry * giving the tone of any other value.
kitRingSlice : Component {
    symbol = "RingSlice"
    parameters = [kitRingSlice_p_id, kitRingSlice_p_value, kitRingSlice_p_tone, kitRingSlice_p_tones]
    slots = [kitRingSlice_s_children]
    body = kitRingSlice_n0
}

kitRingSlice_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitRingSlice_p_value : Parameter {
    name = "value"
    valueType = "Natural"
}

kitRingSlice_p_tone : Parameter {
    name = "tone"
    valueType = "Value"
    default = "neutral"
}

kitRingSlice_p_tones : Parameter {
    name = "tones"
    valueType = "Text"
    default = "neutral=neutral, ok=ok, info=info, warn=warn, error=error, *=neutral"
}

kitRingSlice_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitRingSlice_n0 : Body {
    form = Element
    element = kitRingSlice_n0_el
}

kitRingSlice_n0_el : Element {
    id = "n0"
    kind = RingPart
    anchor = kitRingSlice_n0_id
    text = kitRingSlice_n0_runs
    value = kitRingSlice_n0_value
    appearance = kitRingSlice_n0_app
}

kitRingSlice_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitRingSlice_n0_runs : TextRuns {
    runs = [kitRingSlice_n0_r0]
}

kitRingSlice_n0_r0 : Run {
    form = SlotRef
    slot = kitRingSlice_n0_r0_slot
}

kitRingSlice_n0_r0_slot : SlotRef {
    name = "children"
}

kitRingSlice_n0_value : TextRuns {
    runs = [kitRingSlice_n0_value_r0]
}

kitRingSlice_n0_value_r0 : Run {
    form = Binding
    binding = kitRingSlice_n0_value_r0_v
}

kitRingSlice_n0_value_r0_v : Binding {
    expression = "value"
    dependencies = ["value"]
}

kitRingSlice_n0_app : Appearance {
    tone = kitRingSlice_n0_tone
    tones = kitRingSlice_n0_tones
}

kitRingSlice_n0_tone : TextRuns {
    runs = [kitRingSlice_n0_tone_r0]
}

kitRingSlice_n0_tone_r0 : Run {
    form = Binding
    binding = kitRingSlice_n0_tone_r0_v
}

kitRingSlice_n0_tone_r0_v : Binding {
    expression = "tone"
    dependencies = ["tone"]
}

kitRingSlice_n0_tones : TextRuns {
    runs = [kitRingSlice_n0_tones_r0]
}

kitRingSlice_n0_tones_r0 : Run {
    form = Binding
    binding = kitRingSlice_n0_tones_r0_v
}

kitRingSlice_n0_tones_r0_v : Binding {
    expression = "tones"
    dependencies = ["tones"]
}
