spec 0.1

# The transport of the synthetic screen Recorded.jsx (records/console-design.md
# D211): two reads and a command of a service that a page with recorded answers
# never calls.

use ui::{Action, HttpRoutePlan, HttpUse}

type Parcel {
    id : Text
    to : Text

    # Open: the ID identifies a parcel among the parcels of a list. Needs a
    # rule over each list that holds the records.
    check identity(id)
}

type ParcelNote {
    text : Text
}

parcelListRoute : HttpRoutePlan {
    name = "parcels"
    method = "GET"
    path = "api/parcels"
}

parcelList : HttpUse {
    name = "parcels"
    query = true
    opening = false
    route = parcelListRoute
    answer = "List<Parcel>"
    after = [parcelCloseUse]
}

parcelNoteRoute : HttpRoutePlan {
    name = "note"
    method = "GET"
    path = "api/parcels/{id}/note"
}

parcelNote : HttpUse {
    name = "note"
    query = true
    fields = ["id"]
    opening = false
    route = parcelNoteRoute
    answer = "ParcelNote"
}

parcelCloseRoute : HttpRoutePlan {
    name = "close"
    method = "POST"
    path = "api/parcels/close"
}

parcelCloseUse : HttpUse {
    name = "close"
    query = false
    opening = false
    route = parcelCloseRoute
    answer = "Parcel"
}

parcelClose : Action {
    name = "parcelClose"
    transport = parcelCloseUse
}
