spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A block of code in its language, its text kept as written; the language names it for a reader or a highlighter. A line wider than the block scrolls in it, by the arrow keys too; label, which may be left out, is its accessible name.
kitCode : Component {
    symbol = "Code"
    parameters = [kitCode_p_id, kitCode_p_label, kitCode_p_language]
    slots = [kitCode_s_children]
    body = kitCode_n0
}

kitCode_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitCode_p_label : Parameter {
    name = "label"
    valueType = "Option<Text>"
}

kitCode_p_language : Parameter {
    name = "language"
    valueType = "Text"
}

kitCode_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitCode_n0 : Body {
    form = Element
    element = kitCode_n0_el
}

kitCode_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitCode_n0_id
    text = kitCode_n0_runs
    language = kitCode_n0_language
    semantics = kitCode_n0_sem
}

kitCode_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitCode_n0_runs : TextRuns {
    runs = [kitCode_n0_r0]
}

kitCode_n0_r0 : Run {
    form = SlotRef
    slot = kitCode_n0_r0_slot
}

kitCode_n0_r0_slot : SlotRef {
    name = "children"
}

kitCode_n0_language : TextRuns {
    runs = [kitCode_n0_language_r0]
}

kitCode_n0_language_r0 : Run {
    form = Binding
    binding = kitCode_n0_language_r0_v
}

kitCode_n0_language_r0_v : Binding {
    expression = "language"
    dependencies = ["language"]
}

kitCode_n0_sem : Semantics {
    role = Code
    label = kitCode_n0_label
}

kitCode_n0_label : TextRuns {
    runs = [kitCode_n0_label_r0]
}

kitCode_n0_label_r0 : Run {
    form = Binding
    binding = kitCode_n0_label_r0_v
}

kitCode_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
