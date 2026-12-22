spec 0.1

# The transport of the synthetic screen Workbench.jsx, a workbench as
# entaxis-studio shows one (records/console-design.md D140): GET
# api/workbench/diagnostics, the diagnostics of the model, and GET
# api/workbench/scenarios, its scenarios, each every 2 s and after an undo
# or a redo, POST api/workbench/undo and api/workbench/redo (D142), the
# scenarios after a run too, POST api/workbench/scenarios/{scenario}/run
# (D143), the seed of the model's simulation, POST api/workbench/seed,
# whose values are spec-model/2's (D145), and a plan, POST
# api/workbench/plan, whose members of spec-model/2 name their closed set
# (D150), and a generic fire form, the parameters of GET
# api/workbench/params, each a Choice whose closed set the data names, and
# POST api/workbench/fire (D151). As console/console.spec, it is
# library source in spec 0.1 and checks with `.model/` alone: no JSX form
# writes a route or a use.

use ui::{Action, HttpRoutePlan, HttpUse, Parameter}

# The diagnostics of a model: its errors and warnings, each a message, its
# open obligations by name, each with the unit that holds it, and the share
# of its obligations the checker decided, a decimal as the service answers
# one: a Value, since an answer's plain JSON holds no decimal but a tagged
# one (D148).
type WorkbenchDiagnostics {
    errors : List<Text>
    warnings : List<Text>
    obligations : Map<Text, Text>
    decided : Value
}

# A scenario of the model: its name, the status of its last run, the
# number of its steps and the time its last run took, a duration as the
# service answers one, tagged in a Value (D148).
type WorkbenchScenario {
    name : Text
    status : Text
    steps : Natural
    took : Value

    check name != ""
    # Open: the name identifies a scenario among the scenarios of a list.
    # Needs a rule over each list that holds the records; a rule over all
    # instances of the type is another rule.
    check identity(name)
}

workbenchDiagnosticsRoute : HttpRoutePlan {
    name = "diagnostics"
    method = "GET"
    path = "api/workbench/diagnostics"
}

workbenchScenariosRoute : HttpRoutePlan {
    name = "scenarios"
    method = "GET"
    path = "api/workbench/scenarios"
}

workbenchDiagnostics : HttpUse {
    name = "diagnostics"
    query = true
    fields = []
    opening = false
    route = workbenchDiagnosticsRoute
    answer = "WorkbenchDiagnostics"
    refresh = 2s
    after = [workbenchUndoUse, workbenchRedoUse]
}

workbenchScenarios : HttpUse {
    name = "scenarios"
    query = true
    fields = []
    opening = false
    route = workbenchScenariosRoute
    answer = "List<WorkbenchScenario>"
    refresh = 2s
    after = [workbenchUndoUse, workbenchRedoUse, workbenchRunUse]
}

# The steps of the model's history left to undo and to redo, as POST
# api/workbench/undo and api/workbench/redo answer (D142).
type WorkbenchHistory {
    undo : Natural
    redo : Natural
}

workbenchUndoRoute : HttpRoutePlan {
    name = "undo"
    method = "POST"
    path = "api/workbench/undo"
}

workbenchRedoRoute : HttpRoutePlan {
    name = "redo"
    method = "POST"
    path = "api/workbench/redo"
}

workbenchUndoUse : HttpUse {
    name = "undo"
    query = false
    fields = []
    opening = false
    route = workbenchUndoRoute
    answer = "WorkbenchHistory"
    timeout = 10s
}

workbenchRedoUse : HttpUse {
    name = "redo"
    query = false
    fields = []
    opening = false
    route = workbenchRedoRoute
    answer = "WorkbenchHistory"
    timeout = 10s
}

workbenchUndo : Action {
    name = "workbenchUndo"
    transport = workbenchUndoUse
}

workbenchRedo : Action {
    name = "workbenchRedo"
    transport = workbenchRedoUse
}

# A run of one scenario, POST api/workbench/scenarios/{scenario}/run, which
# answers the scenario with the status of the run; the scenarios reload
# after it (D143).
workbenchRunRoute : HttpRoutePlan {
    name = "run"
    method = "POST"
    path = "api/workbench/scenarios/{scenario}/run"
}

workbenchRunUse : HttpUse {
    name = "run"
    query = false
    fields = ["scenario"]
    opening = false
    route = workbenchRunRoute
    answer = "WorkbenchScenario"
    timeout = 10s
}

workbenchRun : Action {
    name = "workbenchRun"
    parameters = [workbenchScenarioInput]
    transport = workbenchRunUse
}

workbenchScenarioInput : Parameter {
    name = "scenario"
    valueType = "Text"
}

# The seed of the model's simulation, a whole number of spec-model/2's Int,
# which POST api/workbench/seed takes from the form's draft and answers as
# it set it (records/console-design.md D145). Its use exchanges values of
# spec-model/2 (D144): the draft's int is sent as contracts §1 writes it,
# and the answer's Value read in that model.
type WorkbenchSeed {
    seed : Value
}

workbenchSeedRoute : HttpRoutePlan {
    name = "seed"
    method = "POST"
    path = "api/workbench/seed"
    body = ["args"]
    records = ["args"]
}

workbenchSeedUse : HttpUse {
    name = "seed"
    query = false
    fields = ["args"]
    opening = false
    route = workbenchSeedRoute
    answer = "WorkbenchSeed"
    timeout = 10s
    values = SpecModel2
}

workbenchSeed : Action {
    name = "workbenchSeed"
    parameters = [workbenchSeedArgs]
    transport = workbenchSeedUse
}

workbenchSeedArgs : Parameter {
    name = "args"
    valueType = "Map<Text, Value>"
}

# The priority of a step of a plan, a closed set of the model, whose
# member a body of spec-model/2 names with its type (D150).
type WorkbenchPriority = Low | High

# The plan the service took, as POST api/workbench/plan answers it: the
# priority of its first step, a member of spec-model/2 (D150).
type WorkbenchPlan {
    priority : Value
}

workbenchPlanRoute : HttpRoutePlan {
    name = "plan"
    method = "POST"
    path = "api/workbench/plan"
    body = ["args"]
    records = ["args"]
}

workbenchPlanUse : HttpUse {
    name = "plan"
    query = false
    fields = ["args"]
    opening = false
    route = workbenchPlanRoute
    answer = "WorkbenchPlan"
    timeout = 10s
    values = SpecModel2
}

workbenchPlan : Action {
    name = "workbenchPlan"
    parameters = [workbenchPlanArgs]
    transport = workbenchPlanUse
}

workbenchPlanArgs : Parameter {
    name = "args"
    valueType = "Map<Text, Value>"
}

# A parameter of an event, as a generic fire form receives it in the
# data: its name, the name of its enum, empty when the service names none,
# and the members of the enum (D151).
type WorkbenchParam {
    name : Text
    typeName : Text
    members : List<Text>

    check name != ""
    check unique(members)
    # Open: the name identifies a parameter among the parameters of a
    # list, as a scenario's name does.
    check identity(name)
}

# The event fired, as POST api/workbench/fire answers it: the number of
# its inputs, an int of spec-model/2 (D151).
type WorkbenchFired {
    inputs : Value
}

workbenchParamsRoute : HttpRoutePlan {
    name = "params"
    method = "GET"
    path = "api/workbench/params"
}

workbenchParams : HttpUse {
    name = "params"
    query = true
    fields = []
    opening = false
    route = workbenchParamsRoute
    answer = "List<WorkbenchParam>"
    refresh = 2s
}

workbenchFireRoute : HttpRoutePlan {
    name = "fire"
    method = "POST"
    path = "api/workbench/fire"
    body = ["args"]
    records = ["args"]
}

workbenchFireUse : HttpUse {
    name = "fire"
    query = false
    fields = ["args"]
    opening = false
    route = workbenchFireRoute
    answer = "WorkbenchFired"
    timeout = 10s
    values = SpecModel2
}

workbenchFire : Action {
    name = "workbenchFire"
    parameters = [workbenchFireArgs]
    transport = workbenchFireUse
}

workbenchFireArgs : Parameter {
    name = "args"
    valueType = "Map<Text, Value>"
}
