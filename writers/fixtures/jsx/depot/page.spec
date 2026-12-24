spec 0.1

# The page of the synthetic screen Depot.jsx, which the reader writes as the
# component `depot` of the package `depot`; it takes every parcel, every scan
# and every trip of the model beside it, and shows the mode its reader prefers (D86), so a
# browser test sees both.

package depot

use ui::{Argument, Page}

depotPage : Page {
    file = "depot.html"
    title = "Depot"
    language = "en"
    entry = depot
    mode = System
    arguments = [depotPage_parcels, depotPage_scans, depotPage_trips]
}

depotPage_scans : Argument {
    parameter = "scans"
    form = Instances
}

depotPage_parcels : Argument {
    parameter = "parcels"
    form = Instances
}

depotPage_trips : Argument {
    parameter = "trips"
    form = Instances
}
