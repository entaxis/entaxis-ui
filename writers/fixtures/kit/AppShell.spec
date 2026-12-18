spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The frame of an application page, its Header first and its content below, as wide as the page.
kitAppShell : Component {
    symbol = "AppShell"
    parameters = [kitAppShell_p_id]
    slots = [kitAppShell_s_children]
    body = kitAppShell_n0
}

kitAppShell_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitAppShell_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitAppShell_n0 : Body {
    form = Element
    element = kitAppShell_n0_el
}

kitAppShell_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitAppShell_n0_id
    appearance = kitAppShell_n0_app
    semantics = kitAppShell_n0_sem
    children = [kitAppShell_n1]
}

kitAppShell_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitAppShell_n0_app : Appearance {
    variant = kitAppShell_n0_variant
}

kitAppShell_n0_variant : TextRuns {
    runs = [kitAppShell_n0_variant_r0]
}

kitAppShell_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-app"
}

kitAppShell_n0_sem : Semantics {
    role = Group
}

kitAppShell_n1 : Body {
    form = SlotRef
    slot = kitAppShell_n1_slot
}

kitAppShell_n1_slot : SlotRef {
    name = "children"
}
