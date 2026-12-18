spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# One item of the value of a Property shown as a chip, such as an item of a list or a flag; several follow its PropertyName in reading order.
kitPropertyChip : Component {
    symbol = "PropertyChip"
    parameters = [kitPropertyChip_p_id]
    slots = [kitPropertyChip_s_children]
    body = kitPropertyChip_n0
}

kitPropertyChip_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPropertyChip_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitPropertyChip_n0 : Body {
    form = Element
    element = kitPropertyChip_n0_el
}

kitPropertyChip_n0_el : Element {
    id = "n0"
    kind = DescriptionDetails
    anchor = kitPropertyChip_n0_id
    text = kitPropertyChip_n0_runs
    appearance = kitPropertyChip_n0_app
}

kitPropertyChip_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPropertyChip_n0_runs : TextRuns {
    runs = [kitPropertyChip_n0_r0]
}

kitPropertyChip_n0_r0 : Run {
    form = SlotRef
    slot = kitPropertyChip_n0_r0_slot
}

kitPropertyChip_n0_r0_slot : SlotRef {
    name = "children"
}

kitPropertyChip_n0_app : Appearance {
    variant = kitPropertyChip_n0_variant
}

kitPropertyChip_n0_variant : TextRuns {
    runs = [kitPropertyChip_n0_variant_r0]
}

kitPropertyChip_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-property-chip"
}
