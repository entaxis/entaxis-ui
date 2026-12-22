spec 0.1

# The transport of the synthetic screen Runs.jsx (records/console-design.md
# D188): GET api/workbench/scenarios, the scenarios, and POST
# api/workbench/scenarios/{scenario}/run, which a button of its row sends and
# which answers the scenario with the status of the run. As
# console/console.spec, it is library source in spec 0.1 and checks with
# `.model/` alone: no JSX form writes a route or a use.

use ui::{Action, HttpRoutePlan, HttpUse, Parameter}

type RunScenario {
    name : Text
    status : Text
    steps : Natural

    check identity(name)
}

runListRoute : HttpRoutePlan {
    name = "scenarios"
    method = "GET"
    path = "api/workbench/scenarios"
}

runList : HttpUse {
    name = "scenarios"
    query = true
    fields = []
    opening = false
    route = runListRoute
    answer = "List<RunScenario>"
    refresh = 2s
    after = [runScenarioUse]
}

runScenarioRoute : HttpRoutePlan {
    name = "run"
    method = "POST"
    path = "api/workbench/scenarios/{scenario}/run"
}

runScenarioUse : HttpUse {
    name = "run"
    query = false
    fields = ["scenario"]
    opening = false
    route = runScenarioRoute
    answer = "RunScenario"
    timeout = 10s
}

runScenario : Action {
    name = "runScenario"
    parameters = [runScenario_scenario]
    transport = runScenarioUse
}

runScenario_scenario : Parameter {
    name = "scenario"
    valueType = "Text"
}
