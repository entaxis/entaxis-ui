spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A short, visible label in small capitals; its tone, neutral, ok, warn or error, colors it.
kitBadge : Component {
    symbol = "Badge"
    parameters = [kitBadge_p_id, kitBadge_p_tone]
    slots = [kitBadge_s_children]
    body = kitBadge_n0
}

kitBadge_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitBadge_p_tone : Parameter {
    name = "tone"
    valueType = "Text"
    default = "neutral"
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

kitBadge_n0_app : Appearance {
    variant = kitBadge_n0_variant
    tone = kitBadge_n0_tone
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

kitBadge_n0_sem : Semantics {
    role = Paragraph
}
