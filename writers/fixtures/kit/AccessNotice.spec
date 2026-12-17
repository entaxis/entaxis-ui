spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Announce the public status of an action or an access decision.
kitAccessNotice : Component {
    symbol = "AccessNotice"
    parameters = [kitAccessNotice_p_id]
    slots = [kitAccessNotice_s_children]
    body = kitAccessNotice_n0
}

kitAccessNotice_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitAccessNotice_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitAccessNotice_n0 : Body {
    form = Element
    element = kitAccessNotice_n0_el
}

kitAccessNotice_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitAccessNotice_n0_id
    text = kitAccessNotice_n0_runs
    appearance = kitAccessNotice_n0_app
    semantics = kitAccessNotice_n0_sem
}

kitAccessNotice_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitAccessNotice_n0_runs : TextRuns {
    runs = [kitAccessNotice_n0_r0]
}

kitAccessNotice_n0_r0 : Run {
    form = SlotRef
    slot = kitAccessNotice_n0_r0_slot
}

kitAccessNotice_n0_r0_slot : SlotRef {
    name = "children"
}

kitAccessNotice_n0_app : Appearance {
    variant = kitAccessNotice_n0_variant
}

kitAccessNotice_n0_variant : TextRuns {
    runs = [kitAccessNotice_n0_variant_r0]
}

kitAccessNotice_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-notice"
}

kitAccessNotice_n0_sem : Semantics {
    role = Status
    control = AccessNotice
}
