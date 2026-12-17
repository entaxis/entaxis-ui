spec 0.1

# Test fixture, written by hand: the kit components of kit/*.jsx as units of
# the entaxis-ui IR, lowered as records/ir-mapping.md (IR-8, the kit through
# the reader) maps them: the `id` parameter is the root element's anchor
# beside the local ID "root", `children` a SlotDecl shown by a SlotRef, a
# Text's body a Run of form SlotRef, `label` Semantics.label, `name`
# Element.field, `required` Element.required and `value` Element.value. It
# stands in for the reader's kit units until the reader reads kit/; the
# writer ui-web takes it like any other unit and holds nothing of the kit.

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

kitAccessNotice : Component {
    symbol = "AccessNotice"
    parameters = [kitAccessNotice_p_id]
    slots = [kitAccessNotice_s_children]
    body = kitAccessNotice_n0
}

kitAccessNotice_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitAccessNotice_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitAccessNotice_n0 : Body {
    form = Element
    element = kitAccessNotice_n0_el
}

kitAccessNotice_n0_el : Element {
    id = "root"
    kind = Text
    anchor = kitAccessNotice_n0_anchor
    text = kitAccessNotice_n0_text
    appearance = kitAccessNotice_n0_app
    semantics = kitAccessNotice_n0_sem
}

kitAccessNotice_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitAccessNotice_n0_text : TextRuns {
    runs = [kitAccessNotice_n0_text_r0]
}

kitAccessNotice_n0_text_r0 : Run {
    form = SlotRef
    slot = kitAccessNotice_n0_text_r0_slot
}

kitAccessNotice_n0_text_r0_slot : SlotRef {
    name = "children"
}

kitAccessNotice_n0_app : Appearance {
    variant = kitAccessNotice_n0_variant
}

kitAccessNotice_n0_variant : TextRuns {
    runs = [kitAccessNotice_n0_variant_r0]
}

kitAccessNotice_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-notice"
}

kitAccessNotice_n0_sem : Semantics {
    role = Status
    control = AccessNotice
}

kitBadge : Component {
    symbol = "Badge"
    parameters = [kitBadge_p_id]
    slots = [kitBadge_s_children]
    body = kitBadge_n0
}

kitBadge_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitBadge_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitBadge_n0 : Body {
    form = Element
    element = kitBadge_n0_el
}

kitBadge_n0_el : Element {
    id = "root"
    kind = Text
    anchor = kitBadge_n0_anchor
    text = kitBadge_n0_text
    appearance = kitBadge_n0_app
    semantics = kitBadge_n0_sem
}

kitBadge_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitBadge_n0_text : TextRuns {
    runs = [kitBadge_n0_text_r0]
}

kitBadge_n0_text_r0 : Run {
    form = SlotRef
    slot = kitBadge_n0_text_r0_slot
}

kitBadge_n0_text_r0_slot : SlotRef {
    name = "children"
}

kitBadge_n0_app : Appearance {
    variant = kitBadge_n0_variant
}

kitBadge_n0_variant : TextRuns {
    runs = [kitBadge_n0_variant_r0]
}

kitBadge_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-badge"
}

kitBadge_n0_sem : Semantics {
    role = Paragraph
}

kitCard : Component {
    symbol = "Card"
    parameters = [kitCard_p_id]
    slots = [kitCard_s_children]
    body = kitCard_n0
}

kitCard_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitCard_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitCard_n0 : Body {
    form = Element
    element = kitCard_n0_el
}

kitCard_n0_el : Element {
    id = "root"
    kind = Column
    anchor = kitCard_n0_anchor
    appearance = kitCard_n0_app
    semantics = kitCard_n0_sem
    children = [kitCard_n1]
}

kitCard_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitCard_n0_app : Appearance {
    variant = kitCard_n0_variant
}

kitCard_n0_variant : TextRuns {
    runs = [kitCard_n0_variant_r0]
}

kitCard_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-card"
}

kitCard_n0_sem : Semantics {
    role = Group
}

kitCard_n1 : Body {
    form = SlotRef
    slot = kitCard_n1_slot
}

kitCard_n1_slot : SlotRef {
    name = "children"
}

kitCheckbox : Component {
    symbol = "Checkbox"
    parameters = [kitCheckbox_p_id, kitCheckbox_p_name]
    slots = [kitCheckbox_s_children]
    body = kitCheckbox_n0
}

kitCheckbox_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitCheckbox_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitCheckbox_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitCheckbox_n0 : Body {
    form = Element
    element = kitCheckbox_n0_el
}

kitCheckbox_n0_el : Element {
    id = "root"
    kind = Text
    anchor = kitCheckbox_n0_anchor
    text = kitCheckbox_n0_text
    field = kitCheckbox_n0_field
    appearance = kitCheckbox_n0_app
    semantics = kitCheckbox_n0_sem
}

kitCheckbox_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitCheckbox_n0_text : TextRuns {
    runs = [kitCheckbox_n0_text_r0]
}

kitCheckbox_n0_text_r0 : Run {
    form = SlotRef
    slot = kitCheckbox_n0_text_r0_slot
}

kitCheckbox_n0_text_r0_slot : SlotRef {
    name = "children"
}

kitCheckbox_n0_field : TextRuns {
    runs = [kitCheckbox_n0_field_r0]
}

kitCheckbox_n0_field_r0 : Run {
    form = Binding
    binding = kitCheckbox_n0_field_r0_v
}

kitCheckbox_n0_field_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitCheckbox_n0_app : Appearance {
    variant = kitCheckbox_n0_variant
}

kitCheckbox_n0_variant : TextRuns {
    runs = [kitCheckbox_n0_variant_r0]
}

kitCheckbox_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-checkbox"
}

kitCheckbox_n0_sem : Semantics {
    role = Checkbox
    control = Checkbox
}

kitChoice : Component {
    symbol = "Choice"
    parameters = [kitChoice_p_id, kitChoice_p_name, kitChoice_p_label]
    slots = [kitChoice_s_children]
    body = kitChoice_n0
}

kitChoice_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitChoice_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitChoice_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitChoice_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitChoice_n0 : Body {
    form = Element
    element = kitChoice_n0_el
}

kitChoice_n0_el : Element {
    id = "root"
    kind = Column
    anchor = kitChoice_n0_anchor
    field = kitChoice_n0_field
    appearance = kitChoice_n0_app
    semantics = kitChoice_n0_sem
    children = [kitChoice_n1]
}

kitChoice_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitChoice_n0_field : TextRuns {
    runs = [kitChoice_n0_field_r0]
}

kitChoice_n0_field_r0 : Run {
    form = Binding
    binding = kitChoice_n0_field_r0_v
}

kitChoice_n0_field_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitChoice_n0_app : Appearance {
    variant = kitChoice_n0_variant
}

kitChoice_n0_variant : TextRuns {
    runs = [kitChoice_n0_variant_r0]
}

kitChoice_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-choice"
}

kitChoice_n0_sem : Semantics {
    role = Choice
    control = Choice
    label = kitChoice_n0_label
}

kitChoice_n0_label : TextRuns {
    runs = [kitChoice_n0_label_r0]
}

kitChoice_n0_label_r0 : Run {
    form = Binding
    binding = kitChoice_n0_label_r0_v
}

kitChoice_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitChoice_n1 : Body {
    form = SlotRef
    slot = kitChoice_n1_slot
}

kitChoice_n1_slot : SlotRef {
    name = "children"
}

kitCollection : Component {
    symbol = "Collection"
    parameters = [kitCollection_p_id, kitCollection_p_label]
    slots = [kitCollection_s_children]
    body = kitCollection_n0
}

kitCollection_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitCollection_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitCollection_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitCollection_n0 : Body {
    form = Element
    element = kitCollection_n0_el
}

kitCollection_n0_el : Element {
    id = "root"
    kind = Column
    anchor = kitCollection_n0_anchor
    appearance = kitCollection_n0_app
    semantics = kitCollection_n0_sem
    children = [kitCollection_n1]
}

kitCollection_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitCollection_n0_app : Appearance {
    variant = kitCollection_n0_variant
}

kitCollection_n0_variant : TextRuns {
    runs = [kitCollection_n0_variant_r0]
}

kitCollection_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-collection"
}

kitCollection_n0_sem : Semantics {
    role = Collection
    control = Collection
    label = kitCollection_n0_label
}

kitCollection_n0_label : TextRuns {
    runs = [kitCollection_n0_label_r0]
}

kitCollection_n0_label_r0 : Run {
    form = Binding
    binding = kitCollection_n0_label_r0_v
}

kitCollection_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitCollection_n1 : Body {
    form = SlotRef
    slot = kitCollection_n1_slot
}

kitCollection_n1_slot : SlotRef {
    name = "children"
}

kitHeading : Component {
    symbol = "Heading"
    parameters = [kitHeading_p_id]
    slots = [kitHeading_s_children]
    body = kitHeading_n0
}

kitHeading_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitHeading_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitHeading_n0 : Body {
    form = Element
    element = kitHeading_n0_el
}

kitHeading_n0_el : Element {
    id = "root"
    kind = Text
    anchor = kitHeading_n0_anchor
    text = kitHeading_n0_text
    appearance = kitHeading_n0_app
    semantics = kitHeading_n0_sem
}

kitHeading_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitHeading_n0_text : TextRuns {
    runs = [kitHeading_n0_text_r0]
}

kitHeading_n0_text_r0 : Run {
    form = SlotRef
    slot = kitHeading_n0_text_r0_slot
}

kitHeading_n0_text_r0_slot : SlotRef {
    name = "children"
}

kitHeading_n0_app : Appearance {
    variant = kitHeading_n0_variant
}

kitHeading_n0_variant : TextRuns {
    runs = [kitHeading_n0_variant_r0]
}

kitHeading_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-heading"
}

kitHeading_n0_sem : Semantics {
    role = Heading
}

kitInline : Component {
    symbol = "Inline"
    parameters = [kitInline_p_id]
    slots = [kitInline_s_children]
    body = kitInline_n0
}

kitInline_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitInline_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitInline_n0 : Body {
    form = Element
    element = kitInline_n0_el
}

kitInline_n0_el : Element {
    id = "root"
    kind = Row
    anchor = kitInline_n0_anchor
    appearance = kitInline_n0_app
    semantics = kitInline_n0_sem
    children = [kitInline_n1]
}

kitInline_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitInline_n0_app : Appearance {
    variant = kitInline_n0_variant
}

kitInline_n0_variant : TextRuns {
    runs = [kitInline_n0_variant_r0]
}

kitInline_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-inline"
}

kitInline_n0_sem : Semantics {
    role = Group
}

kitInline_n1 : Body {
    form = SlotRef
    slot = kitInline_n1_slot
}

kitInline_n1_slot : SlotRef {
    name = "children"
}

kitNaturalField : Component {
    symbol = "NaturalField"
    parameters = [kitNaturalField_p_id, kitNaturalField_p_name, kitNaturalField_p_label]
    slots = [kitNaturalField_s_children]
    body = kitNaturalField_n0
}

kitNaturalField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitNaturalField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitNaturalField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitNaturalField_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitNaturalField_n0 : Body {
    form = Element
    element = kitNaturalField_n0_el
}

kitNaturalField_n0_el : Element {
    id = "root"
    kind = Text
    anchor = kitNaturalField_n0_anchor
    text = kitNaturalField_n0_text
    field = kitNaturalField_n0_field
    appearance = kitNaturalField_n0_app
    semantics = kitNaturalField_n0_sem
}

kitNaturalField_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitNaturalField_n0_text : TextRuns {
    runs = [kitNaturalField_n0_text_r0]
}

kitNaturalField_n0_text_r0 : Run {
    form = SlotRef
    slot = kitNaturalField_n0_text_r0_slot
}

kitNaturalField_n0_text_r0_slot : SlotRef {
    name = "children"
}

kitNaturalField_n0_field : TextRuns {
    runs = [kitNaturalField_n0_field_r0]
}

kitNaturalField_n0_field_r0 : Run {
    form = Binding
    binding = kitNaturalField_n0_field_r0_v
}

kitNaturalField_n0_field_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitNaturalField_n0_app : Appearance {
    variant = kitNaturalField_n0_variant
}

kitNaturalField_n0_variant : TextRuns {
    runs = [kitNaturalField_n0_variant_r0]
}

kitNaturalField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-field"
}

kitNaturalField_n0_sem : Semantics {
    role = Field
    control = NaturalField
    label = kitNaturalField_n0_label
}

kitNaturalField_n0_label : TextRuns {
    runs = [kitNaturalField_n0_label_r0]
}

kitNaturalField_n0_label_r0 : Run {
    form = Binding
    binding = kitNaturalField_n0_label_r0_v
}

kitNaturalField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitOption : Component {
    symbol = "Option"
    parameters = [kitOption_p_id, kitOption_p_value]
    slots = [kitOption_s_children]
    body = kitOption_n0
}

kitOption_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitOption_p_value : Parameter {
    name = "value"
    valueType = "Text"
}

kitOption_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitOption_n0 : Body {
    form = Element
    element = kitOption_n0_el
}

kitOption_n0_el : Element {
    id = "root"
    kind = Text
    anchor = kitOption_n0_anchor
    text = kitOption_n0_text
    value = kitOption_n0_value
    semantics = kitOption_n0_sem
}

kitOption_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitOption_n0_text : TextRuns {
    runs = [kitOption_n0_text_r0]
}

kitOption_n0_text_r0 : Run {
    form = SlotRef
    slot = kitOption_n0_text_r0_slot
}

kitOption_n0_text_r0_slot : SlotRef {
    name = "children"
}

kitOption_n0_value : TextRuns {
    runs = [kitOption_n0_value_r0]
}

kitOption_n0_value_r0 : Run {
    form = Binding
    binding = kitOption_n0_value_r0_v
}

kitOption_n0_value_r0_v : Binding {
    expression = "value"
    dependencies = ["value"]
}

kitOption_n0_sem : Semantics {
    role = Option
    control = Option
}

kitParagraph : Component {
    symbol = "Paragraph"
    parameters = [kitParagraph_p_id]
    slots = [kitParagraph_s_children]
    body = kitParagraph_n0
}

kitParagraph_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitParagraph_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitParagraph_n0 : Body {
    form = Element
    element = kitParagraph_n0_el
}

kitParagraph_n0_el : Element {
    id = "root"
    kind = Text
    anchor = kitParagraph_n0_anchor
    text = kitParagraph_n0_text
    appearance = kitParagraph_n0_app
    semantics = kitParagraph_n0_sem
}

kitParagraph_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitParagraph_n0_text : TextRuns {
    runs = [kitParagraph_n0_text_r0]
}

kitParagraph_n0_text_r0 : Run {
    form = SlotRef
    slot = kitParagraph_n0_text_r0_slot
}

kitParagraph_n0_text_r0_slot : SlotRef {
    name = "children"
}

kitParagraph_n0_app : Appearance {
    variant = kitParagraph_n0_variant
}

kitParagraph_n0_variant : TextRuns {
    runs = [kitParagraph_n0_variant_r0]
}

kitParagraph_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-paragraph"
}

kitParagraph_n0_sem : Semantics {
    role = Paragraph
}

kitStack : Component {
    symbol = "Stack"
    parameters = [kitStack_p_id]
    slots = [kitStack_s_children]
    body = kitStack_n0
}

kitStack_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitStack_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitStack_n0 : Body {
    form = Element
    element = kitStack_n0_el
}

kitStack_n0_el : Element {
    id = "root"
    kind = Column
    anchor = kitStack_n0_anchor
    appearance = kitStack_n0_app
    semantics = kitStack_n0_sem
    children = [kitStack_n1]
}

kitStack_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitStack_n0_app : Appearance {
    variant = kitStack_n0_variant
}

kitStack_n0_variant : TextRuns {
    runs = [kitStack_n0_variant_r0]
}

kitStack_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-stack"
}

kitStack_n0_sem : Semantics {
    role = Group
}

kitStack_n1 : Body {
    form = SlotRef
    slot = kitStack_n1_slot
}

kitStack_n1_slot : SlotRef {
    name = "children"
}

kitSubheading : Component {
    symbol = "Subheading"
    parameters = [kitSubheading_p_id]
    slots = [kitSubheading_s_children]
    body = kitSubheading_n0
}

kitSubheading_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitSubheading_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitSubheading_n0 : Body {
    form = Element
    element = kitSubheading_n0_el
}

kitSubheading_n0_el : Element {
    id = "root"
    kind = Text
    anchor = kitSubheading_n0_anchor
    text = kitSubheading_n0_text
    appearance = kitSubheading_n0_app
    semantics = kitSubheading_n0_sem
}

kitSubheading_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitSubheading_n0_text : TextRuns {
    runs = [kitSubheading_n0_text_r0]
}

kitSubheading_n0_text_r0 : Run {
    form = SlotRef
    slot = kitSubheading_n0_text_r0_slot
}

kitSubheading_n0_text_r0_slot : SlotRef {
    name = "children"
}

kitSubheading_n0_app : Appearance {
    variant = kitSubheading_n0_variant
}

kitSubheading_n0_variant : TextRuns {
    runs = [kitSubheading_n0_variant_r0]
}

kitSubheading_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-subheading"
}

kitSubheading_n0_sem : Semantics {
    role = Subheading
}

kitSubmitButton : Component {
    symbol = "SubmitButton"
    parameters = [kitSubmitButton_p_id]
    slots = [kitSubmitButton_s_children]
    body = kitSubmitButton_n0
}

kitSubmitButton_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitSubmitButton_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitSubmitButton_n0 : Body {
    form = Element
    element = kitSubmitButton_n0_el
}

kitSubmitButton_n0_el : Element {
    id = "root"
    kind = Text
    anchor = kitSubmitButton_n0_anchor
    text = kitSubmitButton_n0_text
    appearance = kitSubmitButton_n0_app
    semantics = kitSubmitButton_n0_sem
}

kitSubmitButton_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitSubmitButton_n0_text : TextRuns {
    runs = [kitSubmitButton_n0_text_r0]
}

kitSubmitButton_n0_text_r0 : Run {
    form = SlotRef
    slot = kitSubmitButton_n0_text_r0_slot
}

kitSubmitButton_n0_text_r0_slot : SlotRef {
    name = "children"
}

kitSubmitButton_n0_app : Appearance {
    variant = kitSubmitButton_n0_variant
}

kitSubmitButton_n0_variant : TextRuns {
    runs = [kitSubmitButton_n0_variant_r0]
}

kitSubmitButton_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-submit"
}

kitSubmitButton_n0_sem : Semantics {
    role = Button
    control = SubmitButton
}

kitTab : Component {
    symbol = "Tab"
    parameters = [kitTab_p_id, kitTab_p_label]
    slots = [kitTab_s_children]
    body = kitTab_n0
}

kitTab_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTab_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitTab_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitTab_n0 : Body {
    form = Element
    element = kitTab_n0_el
}

kitTab_n0_el : Element {
    id = "root"
    kind = Column
    anchor = kitTab_n0_anchor
    appearance = kitTab_n0_app
    semantics = kitTab_n0_sem
    children = [kitTab_n1]
}

kitTab_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTab_n0_app : Appearance {
    variant = kitTab_n0_variant
}

kitTab_n0_variant : TextRuns {
    runs = [kitTab_n0_variant_r0]
}

kitTab_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-tab"
}

kitTab_n0_sem : Semantics {
    role = Group
    control = Tab
    label = kitTab_n0_label
}

kitTab_n0_label : TextRuns {
    runs = [kitTab_n0_label_r0]
}

kitTab_n0_label_r0 : Run {
    form = Binding
    binding = kitTab_n0_label_r0_v
}

kitTab_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitTab_n1 : Body {
    form = SlotRef
    slot = kitTab_n1_slot
}

kitTab_n1_slot : SlotRef {
    name = "children"
}

kitTabs : Component {
    symbol = "Tabs"
    parameters = [kitTabs_p_id, kitTabs_p_label]
    slots = [kitTabs_s_children]
    body = kitTabs_n0
}

kitTabs_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTabs_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitTabs_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitTabs_n0 : Body {
    form = Element
    element = kitTabs_n0_el
}

kitTabs_n0_el : Element {
    id = "root"
    kind = Column
    anchor = kitTabs_n0_anchor
    appearance = kitTabs_n0_app
    semantics = kitTabs_n0_sem
    children = [kitTabs_n1]
}

kitTabs_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTabs_n0_app : Appearance {
    variant = kitTabs_n0_variant
}

kitTabs_n0_variant : TextRuns {
    runs = [kitTabs_n0_variant_r0]
}

kitTabs_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-tabs"
}

kitTabs_n0_sem : Semantics {
    role = Group
    control = Tabs
    label = kitTabs_n0_label
}

kitTabs_n0_label : TextRuns {
    runs = [kitTabs_n0_label_r0]
}

kitTabs_n0_label_r0 : Run {
    form = Binding
    binding = kitTabs_n0_label_r0_v
}

kitTabs_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitTabs_n1 : Body {
    form = SlotRef
    slot = kitTabs_n1_slot
}

kitTabs_n1_slot : SlotRef {
    name = "children"
}

kitTextField : Component {
    symbol = "TextField"
    parameters = [kitTextField_p_id, kitTextField_p_name, kitTextField_p_label, kitTextField_p_required]
    slots = [kitTextField_s_children]
    body = kitTextField_n0
}

kitTextField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTextField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitTextField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitTextField_p_required : Parameter {
    name = "required"
    valueType = "Bool"
}

kitTextField_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitTextField_n0 : Body {
    form = Element
    element = kitTextField_n0_el
}

kitTextField_n0_el : Element {
    id = "root"
    kind = Text
    anchor = kitTextField_n0_anchor
    text = kitTextField_n0_text
    field = kitTextField_n0_field
    required = kitTextField_n0_required
    appearance = kitTextField_n0_app
    semantics = kitTextField_n0_sem
}

kitTextField_n0_anchor : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTextField_n0_text : TextRuns {
    runs = [kitTextField_n0_text_r0]
}

kitTextField_n0_text_r0 : Run {
    form = SlotRef
    slot = kitTextField_n0_text_r0_slot
}

kitTextField_n0_text_r0_slot : SlotRef {
    name = "children"
}

kitTextField_n0_field : TextRuns {
    runs = [kitTextField_n0_field_r0]
}

kitTextField_n0_field_r0 : Run {
    form = Binding
    binding = kitTextField_n0_field_r0_v
}

kitTextField_n0_field_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitTextField_n0_required : Binding {
    expression = "required"
    dependencies = ["required"]
}

kitTextField_n0_app : Appearance {
    variant = kitTextField_n0_variant
}

kitTextField_n0_variant : TextRuns {
    runs = [kitTextField_n0_variant_r0]
}

kitTextField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-field"
}

kitTextField_n0_sem : Semantics {
    role = Field
    control = TextField
    label = kitTextField_n0_label
}

kitTextField_n0_label : TextRuns {
    runs = [kitTextField_n0_label_r0]
}

kitTextField_n0_label_r0 : Run {
    form = Binding
    binding = kitTextField_n0_label_r0_v
}

kitTextField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
