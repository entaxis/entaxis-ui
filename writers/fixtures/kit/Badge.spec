spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A short, visible label in small capitals; its tone, neutral, ok, info, warn or error, colors it; with tones, tone is a value of any kind, such as the Boolean of a comparison, that tones maps to its tone by its text, the entry * giving the tone of any other value; with facet, its text is the value its row has for the Filter of that facet.
kitBadge : Component {
    symbol = "Badge"
    parameters = [kitBadge_p_id, kitBadge_p_tone, kitBadge_p_tones, kitBadge_p_facet]
    slots = [kitBadge_s_children]
    body = kitBadge_n0
}

kitBadge_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitBadge_p_tone : Parameter {
    name = "tone"
    valueType = "Value"
    default = "neutral"
}

kitBadge_p_tones : Parameter {
    name = "tones"
    valueType = "Text"
    default = "neutral=neutral, ok=ok, info=info, warn=warn, error=error, *=neutral"
}

kitBadge_p_facet : Parameter {
    name = "facet"
    valueType = "Option<Text>"
}

kitBadge_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitBadge_n0 : Body {
    form = Element
    element = kitBadge_n0_el
}

kitBadge_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitBadge_n0_id
    text = kitBadge_n0_runs
    facet = kitBadge_n0_facet
    appearance = kitBadge_n0_app
    semantics = kitBadge_n0_sem
}

kitBadge_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitBadge_n0_runs : TextRuns {
    runs = [kitBadge_n0_r0]
}

kitBadge_n0_r0 : Run {
    form = SlotRef
    slot = kitBadge_n0_r0_slot
}

kitBadge_n0_r0_slot : SlotRef {
    name = "children"
}

kitBadge_n0_facet : TextRuns {
    runs = [kitBadge_n0_facet_r0]
}

kitBadge_n0_facet_r0 : Run {
    form = Binding
    binding = kitBadge_n0_facet_r0_v
}

kitBadge_n0_facet_r0_v : Binding {
    expression = "facet"
    dependencies = ["facet"]
}

kitBadge_n0_app : Appearance {
    variant = kitBadge_n0_variant
    tone = kitBadge_n0_tone
    tones = kitBadge_n0_tones
}

kitBadge_n0_variant : TextRuns {
    runs = [kitBadge_n0_variant_r0]
}

kitBadge_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-badge"
}

kitBadge_n0_tone : TextRuns {
    runs = [kitBadge_n0_tone_r0]
}

kitBadge_n0_tone_r0 : Run {
    form = Binding
    binding = kitBadge_n0_tone_r0_v
}

kitBadge_n0_tone_r0_v : Binding {
    expression = "tone"
    dependencies = ["tone"]
}

kitBadge_n0_tones : TextRuns {
    runs = [kitBadge_n0_tones_r0]
}

kitBadge_n0_tones_r0 : Run {
    form = Binding
    binding = kitBadge_n0_tones_r0_v
}

kitBadge_n0_tones_r0_v : Binding {
    expression = "tones"
    dependencies = ["tones"]
}

kitBadge_n0_sem : Semantics {
    role = Paragraph
}
