spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# One labelled choice of panels shown as a segmented control; its direct children are Tab components.
kitSegmentedTabs : Component {
    symbol = "SegmentedTabs"
    parameters = [kitSegmentedTabs_p_id, kitSegmentedTabs_p_label]
    slots = [kitSegmentedTabs_s_children]
    body = kitSegmentedTabs_n0
}

kitSegmentedTabs_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitSegmentedTabs_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitSegmentedTabs_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitSegmentedTabs_n0 : Body {
    form = Element
    element = kitSegmentedTabs_n0_el
}

kitSegmentedTabs_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitSegmentedTabs_n0_id
    appearance = kitSegmentedTabs_n0_app
    semantics = kitSegmentedTabs_n0_sem
    children = [kitSegmentedTabs_n1]
}

kitSegmentedTabs_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitSegmentedTabs_n0_app : Appearance {
    variant = kitSegmentedTabs_n0_variant
}

kitSegmentedTabs_n0_variant : TextRuns {
    runs = [kitSegmentedTabs_n0_variant_r0]
}

kitSegmentedTabs_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-segmented"
}

kitSegmentedTabs_n0_sem : Semantics {
    role = Group
    control = Tabs
    label = kitSegmentedTabs_n0_label
}

kitSegmentedTabs_n0_label : TextRuns {
    runs = [kitSegmentedTabs_n0_label_r0]
}

kitSegmentedTabs_n0_label_r0 : Run {
    form = Binding
    binding = kitSegmentedTabs_n0_label_r0_v
}

kitSegmentedTabs_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitSegmentedTabs_n1 : Body {
    form = SlotRef
    slot = kitSegmentedTabs_n1_slot
}

kitSegmentedTabs_n1_slot : SlotRef {
    name = "children"
}
