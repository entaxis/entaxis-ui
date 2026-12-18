spec 0.1

# The transport of the synthetic screen Workbench.jsx, a workbench as
# entaxis-studio shows one (records/console-design.md D140): GET
# api/workbench/diagnostics, the diagnostics of the model, and GET
# api/workbench/scenarios, its scenarios, each every 2 s and after an undo
# or a redo, POST api/workbench/undo and api/workbench/redo (D142), the
# scenarios after a run too, POST api/workbench/scenarios/{scenario}/run
# (D143). As console/console.spec, it is library source in spec 0.1 and
# checks with `.model/` alone: no JSX form writes a route or a use.

use ui::{Action, HttpRoutePlan, HttpUse, Parameter}

# The diagnostics of a model: its errors and warnings, each a message, and
# its open obligations by name, each with the unit that holds it.
type WorkbenchDiagnostics {
    errors : List<Text>
    warnings : List<Text>
    obligations : Map<Text, Text>
}

# A scenario of the model: its name, the status of its last run and the
# number of its steps.
type WorkbenchScenario {
    name : Text
    status : Text
    steps : Natural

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
    opening = false
    route = workbenchDiagnosticsRoute
    answer = "WorkbenchDiagnostics"
    refresh = 2s
    after = [workbenchUndoUse, workbenchRedoUse]
}

workbenchScenarios : HttpUse {
    name = "scenarios"
    query = true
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
