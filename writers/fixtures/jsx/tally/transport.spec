spec 0.1

# The transport of the synthetic screen Tally.jsx: GET api/stock, the parts
# in stock (records/console-design.md D178, D179).

use ui::{HttpRoutePlan, HttpUse}

stockRoute : HttpRoutePlan {
    name = "stock"
    method = "GET"
    path = "api/stock"
}

stockList : HttpUse {
    name = "stock"
    query = true
    fields = []
    opening = false
    route = stockRoute
    answer = "List<atlas::StockPart>"
}
