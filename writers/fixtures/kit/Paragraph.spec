spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Body text.
kitParagraph : Component {
    symbol = "Paragraph"
    parameters = [kitParagraph_p_id]
    slots = [kitParagraph_s_children]
    body = kitParagraph_n0
}

kitParagraph_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitParagraph_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitParagraph_n0 : Body {
    form = Element
    element = kitParagraph_n0_el
}

kitParagraph_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitParagraph_n0_id
    text = kitParagraph_n0_runs
    appearance = kitParagraph_n0_app
    semantics = kitParagraph_n0_sem
}

kitParagraph_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitParagraph_n0_runs : TextRuns {
    runs = [kitParagraph_n0_r0]
}

kitParagraph_n0_r0 : Run {
    form = SlotRef
    slot = kitParagraph_n0_r0_slot
}

kitParagraph_n0_r0_slot : SlotRef {
    name = "children"
}

kitParagraph_n0_app : Appearance {
    variant = kitParagraph_n0_variant
}

kitParagraph_n0_variant : TextRuns {
    runs = [kitParagraph_n0_variant_r0]
}

kitParagraph_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-paragraph"
}

kitParagraph_n0_sem : Semantics {
    role = Paragraph
}
