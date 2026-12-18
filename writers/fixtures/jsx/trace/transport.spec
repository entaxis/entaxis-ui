spec 0.1

# The transport of the synthetic trace screen Trace.jsx: GET api/_trace, the
# service's trace below the paths /api/_ it holds (spec docs/build.md §5.1
# at w16-lower-v2: api/trace would be the route of a collection `trace`),
# with the query parameters `limit`, the field the screen's Query gives,
# and `initial`, a constant of the use (records/console-design.md D48),
# each a tagged value of spec-model/2: the trace is spec-service/4's, which
# the API of spec-model/1 does not have (build.md §5.1, Reads). As
# console/console.spec, it is library source in spec 0.1 and checks with
# `.model/` alone: no JSX form writes a route or a use.

use ui::{Argument, Binding, HttpRoutePlan, HttpUse, Parameter}

traceLinesRoute : HttpRoutePlan {
    name = "lines"
    method = "GET"
    path = "api/_trace"
    queryParameters = [traceLinesRoute_limit, traceLinesRoute_initial]
}

traceLinesRoute_limit : Parameter {
    name = "limit"
    valueType = "Natural"
}

traceLinesRoute_initial : Parameter {
    name = "initial"
    valueType = "Bool"
}

traceLines : HttpUse {
    name = "lines"
    query = true
    fields = ["limit"]
    opening = false
    route = traceLinesRoute
    answer = "List<ui::TraceLine4>"
    refresh = 2s
    queryArguments = [traceLines_limit, traceLines_initial]
    values = SpecModel2
}

traceLines_limit : Argument {
    parameter = "limit"
    form = Binding
    value = traceLines_limit_v
}

traceLines_limit_v : Binding {
    expression = "limit"
    dependencies = ["limit"]
}

traceLines_initial : Argument {
    parameter = "initial"
    form = Binding
    value = traceLines_initial_v
}

traceLines_initial_v : Binding {
    expression = "true"
}
