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
    content = Block
}

kitPropertyChip_n0 : Body {
    form = Element
    element = kitPropertyChip_n0_el
}

kitPropertyChip_n0_el : Element {
    id = "n0"
    kind = DescriptionDetails
    anchor = kitPropertyChip_n0_id
    appearance = kitPropertyChip_n0_app
    children = [kitPropertyChip_n1]
}

kitPropertyChip_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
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

kitPropertyChip_n1 : Body {
    form = SlotRef
    slot = kitPropertyChip_n1_slot
}

kitPropertyChip_n1_slot : SlotRef {
    name = "children"
}
