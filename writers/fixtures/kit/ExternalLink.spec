spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Destination, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A link to an address outside the site, an absolute http or https URL; its text is its name.
kitExternalLink : Component {
    symbol = "ExternalLink"
    parameters = [kitExternalLink_p_id, kitExternalLink_p_address]
    slots = [kitExternalLink_s_children]
    body = kitExternalLink_n0
}

kitExternalLink_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitExternalLink_p_address : Parameter {
    name = "address"
    valueType = "Text"
}

kitExternalLink_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitExternalLink_n0 : Body {
    form = Element
    element = kitExternalLink_n0_el
}

kitExternalLink_n0_el : Element {
    id = "n0"
    kind = Link
    anchor = kitExternalLink_n0_id
    text = kitExternalLink_n0_runs
    destination = kitExternalLink_n0_destination
    appearance = kitExternalLink_n0_app
    semantics = kitExternalLink_n0_sem
}

kitExternalLink_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitExternalLink_n0_runs : TextRuns {
    runs = [kitExternalLink_n0_r0]
}

kitExternalLink_n0_r0 : Run {
    form = SlotRef
    slot = kitExternalLink_n0_r0_slot
}

kitExternalLink_n0_r0_slot : SlotRef {
    name = "children"
}

kitExternalLink_n0_destination : Destination {
    external = kitExternalLink_n0_external
}

kitExternalLink_n0_external : TextRuns {
    runs = [kitExternalLink_n0_external_r0]
}

kitExternalLink_n0_external_r0 : Run {
    form = Binding
    binding = kitExternalLink_n0_external_r0_v
}

kitExternalLink_n0_external_r0_v : Binding {
    expression = "address"
    dependencies = ["address"]
}

kitExternalLink_n0_app : Appearance {
    variant = kitExternalLink_n0_variant
}

kitExternalLink_n0_variant : TextRuns {
    runs = [kitExternalLink_n0_variant_r0]
}

kitExternalLink_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-text-link"
}

kitExternalLink_n0_sem : Semantics {
    role = Link
}
