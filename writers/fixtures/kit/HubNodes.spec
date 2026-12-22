spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The labelled collection of one side of a Hub; its children are HubNode components, each joined to the center by a line.
kitHubNodes : Component {
    symbol = "HubNodes"
    parameters = [kitHubNodes_p_id, kitHubNodes_p_label]
    slots = [kitHubNodes_s_children]
    body = kitHubNodes_n0
}

kitHubNodes_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitHubNodes_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitHubNodes_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitHubNodes_n0 : Body {
    form = Element
    element = kitHubNodes_n0_el
}

kitHubNodes_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitHubNodes_n0_id
    appearance = kitHubNodes_n0_app
    semantics = kitHubNodes_n0_sem
    children = [kitHubNodes_n1]
}

kitHubNodes_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitHubNodes_n0_app : Appearance {
    variant = kitHubNodes_n0_variant
}

kitHubNodes_n0_variant : TextRuns {
    runs = [kitHubNodes_n0_variant_r0]
}

kitHubNodes_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-hub-nodes"
}

kitHubNodes_n0_sem : Semantics {
    role = Collection
    control = Collection
    label = kitHubNodes_n0_label
}

kitHubNodes_n0_label : TextRuns {
    runs = [kitHubNodes_n0_label_r0]
}

kitHubNodes_n0_label_r0 : Run {
    form = Binding
    binding = kitHubNodes_n0_label_r0_v
}

kitHubNodes_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitHubNodes_n1 : Body {
    form = SlotRef
    slot = kitHubNodes_n1_slot
}

kitHubNodes_n1_slot : SlotRef {
    name = "children"
}
