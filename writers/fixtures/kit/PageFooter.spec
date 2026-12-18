spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The content information of a page, after its PageMain, such as when and from what it was made; a page with a PageFooter has a PageMain.
kitPageFooter : Component {
    symbol = "PageFooter"
    parameters = [kitPageFooter_p_id]
    slots = [kitPageFooter_s_children]
    body = kitPageFooter_n0
}

kitPageFooter_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPageFooter_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPageFooter_n0 : Body {
    form = Element
    element = kitPageFooter_n0_el
}

kitPageFooter_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitPageFooter_n0_id
    appearance = kitPageFooter_n0_app
    semantics = kitPageFooter_n0_sem
    children = [kitPageFooter_n1]
}

kitPageFooter_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPageFooter_n0_app : Appearance {
    variant = kitPageFooter_n0_variant
}

kitPageFooter_n0_variant : TextRuns {
    runs = [kitPageFooter_n0_variant_r0]
}

kitPageFooter_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-footer"
}

kitPageFooter_n0_sem : Semantics {
    role = Footer
}

kitPageFooter_n1 : Body {
    form = SlotRef
    slot = kitPageFooter_n1_slot
}

kitPageFooter_n1_slot : SlotRef {
    name = "children"
}
