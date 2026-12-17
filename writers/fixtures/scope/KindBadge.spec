spec 0.1

package scope

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Run, SlotFill, TextRuns}

# A badge while the kind its caller passes is a closed set.
kindBadge : Component {
    symbol = "KindBadge"
    parameters = [kindBadge_p_kind]
    body = kindBadge_n0
}

kindBadge_p_kind : Parameter {
    name = "kind"
    valueType = "ui::ValueKind"
}

kindBadge_n0 : Body {
    form = Call
    call = kindBadge_n0_call
}

kindBadge_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [kindBadge_n0_a_id]
    slots = [kindBadge_n0_children]
}

kindBadge_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "kind"
}

kindBadge_n0_children : SlotFill {
    slot = "children"
    content = [kindBadge_n1]
}

kindBadge_n1 : Body {
    form = Choose
    choose = kindBadge_n1_choose
}

kindBadge_n1_choose : Choose {
    predicate = kindBadge_n1_test
    thenBody = kindBadge_n2
}

kindBadge_n1_test : Binding {
    expression = "kind == Member"
    resultType = "Bool"
    dependencies = ["kind"]
}

kindBadge_n2 : Body {
    form = Call
    call = kindBadge_n2_call
}

kindBadge_n2_call : Call {
    component = ui::kit::kitBadge
    arguments = [kindBadge_n2_a_id]
    slots = [kindBadge_n2_children]
}

kindBadge_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "closed"
}

kindBadge_n2_children : SlotFill {
    slot = "children"
    content = [kindBadge_n2_text]
}

kindBadge_n2_text : Body {
    form = TextRuns
    runs = kindBadge_n2_runs
}

kindBadge_n2_runs : TextRuns {
    runs = [kindBadge_n2_r0]
}

kindBadge_n2_r0 : Run {
    form = Literal
    literal = "closed set"
}
