spec 0.1

# The transport of the synthetic report screen Report.jsx: GET
# api/report/jobs, the slowest jobs of the run, each its name and its
# seconds (records/console-design.md D107). As console/console.spec, it is
# library source in spec 0.1 and checks with `.model/` alone: no JSX form
# writes a route or a use.

use ui::{HttpRoutePlan, HttpUse}

# A job of the run, as GET api/report/jobs lists it.
type ReportJob {
    name : Text
    seconds : Natural

    check name != ""
    # Open: the name identifies a job among the jobs of a list. Needs a
    # rule over each list that holds the records; a rule over all instances
    # of the type is another rule.
    check identity(name)
}

reportJobsRoute : HttpRoutePlan {
    name = "jobs"
    method = "GET"
    path = "api/report/jobs"
}

reportJobs : HttpUse {
    name = "jobs"
    query = true
    fields = []
    opening = false
    route = reportJobsRoute
    answer = "List<ReportJob>"
}
