spec 0.1

# The transport of the synthetic screen Workbench.jsx, a workbench as
# entaxis-studio shows one (records/console-design.md D140): GET
# api/workbench/diagnostics, the diagnostics of the model, and GET
# api/workbench/scenarios, its scenarios, each every 2 s. As
# console/console.spec, it is library source in spec 0.1 and checks with
# `.model/` alone: no JSX form writes a route or a use.

use ui::{HttpRoutePlan, HttpUse}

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
}

workbenchScenarios : HttpUse {
    name = "scenarios"
    query = true
    opening = false
    route = workbenchScenariosRoute
    answer = "List<WorkbenchScenario>"
    refresh = 2s
}
