spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# A passage quoted from elsewhere, set apart from the text around it.
kitQuotation : Component {
    symbol = "Quotation"
    parameters = [kitQuotation_p_id]
    slots = [kitQuotation_s_children]
    body = kitQuotation_n0
}

kitQuotation_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitQuotation_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitQuotation_n0 : Body {
    form = Element
    element = kitQuotation_n0_el
}

kitQuotation_n0_el : Element {
    id = "n0"
    kind = Quote
    anchor = kitQuotation_n0_id
    text = kitQuotation_n0_runs
}

kitQuotation_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitQuotation_n0_runs : TextRuns {
    runs = [kitQuotation_n0_r0]
}

kitQuotation_n0_r0 : Run {
    form = SlotRef
    slot = kitQuotation_n0_r0_slot
}

kitQuotation_n0_r0_slot : SlotRef {
    name = "children"
}
