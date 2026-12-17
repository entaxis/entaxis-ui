spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A heading of the given level, 1 to 6; a document's title is 1, a section one deeper than the section that holds it.
kitSectionHeading : Component {
    symbol = "SectionHeading"
    parameters = [kitSectionHeading_p_id, kitSectionHeading_p_level]
    slots = [kitSectionHeading_s_children]
    body = kitSectionHeading_n0
}

kitSectionHeading_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitSectionHeading_p_level : Parameter {
    name = "level"
    valueType = "Natural"
}

kitSectionHeading_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitSectionHeading_n0 : Body {
    form = Element
    element = kitSectionHeading_n0_el
}

kitSectionHeading_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitSectionHeading_n0_id
    text = kitSectionHeading_n0_runs
    semantics = kitSectionHeading_n0_sem
}

kitSectionHeading_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitSectionHeading_n0_runs : TextRuns {
    runs = [kitSectionHeading_n0_r0]
}

kitSectionHeading_n0_r0 : Run {
    form = SlotRef
    slot = kitSectionHeading_n0_r0_slot
}

kitSectionHeading_n0_r0_slot : SlotRef {
    name = "children"
}

kitSectionHeading_n0_sem : Semantics {
    role = Heading
    level = kitSectionHeading_n0_level
}

kitSectionHeading_n0_level : Binding {
    expression = "level"
    dependencies = ["level"]
}
