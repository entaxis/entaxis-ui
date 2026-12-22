spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A choice of one value of a facet of the rows of the Filtered it stands in; its children are FilterOption components, the first one chosen until the person chooses.
kitFilter : Component {
    symbol = "Filter"
    parameters = [kitFilter_p_id, kitFilter_p_label, kitFilter_p_facet]
    slots = [kitFilter_s_children]
    body = kitFilter_n0
}

kitFilter_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitFilter_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitFilter_p_facet : Parameter {
    name = "facet"
    valueType = "Text"
}

kitFilter_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitFilter_n0 : Body {
    form = Element
    element = kitFilter_n0_el
}

kitFilter_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitFilter_n0_id
    facet = kitFilter_n0_facet
    appearance = kitFilter_n0_app
    semantics = kitFilter_n0_sem
    children = [kitFilter_n1]
}

kitFilter_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitFilter_n0_facet : TextRuns {
    runs = [kitFilter_n0_facet_r0]
}

kitFilter_n0_facet_r0 : Run {
    form = Binding
    binding = kitFilter_n0_facet_r0_v
}

kitFilter_n0_facet_r0_v : Binding {
    expression = "facet"
    dependencies = ["facet"]
}

kitFilter_n0_app : Appearance {
    variant = kitFilter_n0_variant
}

kitFilter_n0_variant : TextRuns {
    runs = [kitFilter_n0_variant_r0]
}

kitFilter_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-filter"
}

kitFilter_n0_sem : Semantics {
    role = Group
    control = Filter
    label = kitFilter_n0_label
}

kitFilter_n0_label : TextRuns {
    runs = [kitFilter_n0_label_r0]
}

kitFilter_n0_label_r0 : Run {
    form = Binding
    binding = kitFilter_n0_label_r0_v
}

kitFilter_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitFilter_n1 : Body {
    form = SlotRef
    slot = kitFilter_n1_slot
}

kitFilter_n1_slot : SlotRef {
    name = "children"
}
