spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The banner of a page, before its PageMain, which holds what every page of the site begins with, its first part, such as its Brand or title, at the start of the row and the rest at its end; a page with a PageHeader has a PageMain.
kitPageHeader : Component {
    symbol = "PageHeader"
    parameters = [kitPageHeader_p_id]
    slots = [kitPageHeader_s_children]
    body = kitPageHeader_n0
}

kitPageHeader_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPageHeader_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPageHeader_n0 : Body {
    form = Element
    element = kitPageHeader_n0_el
}

kitPageHeader_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitPageHeader_n0_id
    appearance = kitPageHeader_n0_app
    semantics = kitPageHeader_n0_sem
    children = [kitPageHeader_n1]
}

kitPageHeader_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPageHeader_n0_app : Appearance {
    variant = kitPageHeader_n0_variant
}

kitPageHeader_n0_variant : TextRuns {
    runs = [kitPageHeader_n0_variant_r0]
}

kitPageHeader_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-header"
}

kitPageHeader_n0_sem : Semantics {
    role = Header
}

kitPageHeader_n1 : Body {
    form = SlotRef
    slot = kitPageHeader_n1_slot
}

kitPageHeader_n1_slot : SlotRef {
    name = "children"
}
