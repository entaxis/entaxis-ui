spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The brand of a page in its PageHeader, its name beside its mark and the page's heading of level 1; a branding overlay's brand fills it with its own name and logo.
kitBrand : Component {
    symbol = "Brand"
    parameters = [kitBrand_p_id]
    slots = [kitBrand_s_children]
    body = kitBrand_n0
}

kitBrand_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitBrand_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitBrand_n0 : Body {
    form = Element
    element = kitBrand_n0_el
}

kitBrand_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitBrand_n0_id
    text = kitBrand_n0_runs
    appearance = kitBrand_n0_app
    semantics = kitBrand_n0_sem
}

kitBrand_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitBrand_n0_runs : TextRuns {
    runs = [kitBrand_n0_r0]
}

kitBrand_n0_r0 : Run {
    form = SlotRef
    slot = kitBrand_n0_r0_slot
}

kitBrand_n0_r0_slot : SlotRef {
    name = "children"
}

kitBrand_n0_app : Appearance {
    variant = kitBrand_n0_variant
}

kitBrand_n0_variant : TextRuns {
    runs = [kitBrand_n0_variant_r0]
}

kitBrand_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-brand"
}

kitBrand_n0_sem : Semantics {
    role = Brand
}
