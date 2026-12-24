spec 0.1

# The page of the synthetic screen Recorded.jsx, which the reader writes as the
# component `recorded` of the package `recorded`, and the answers a build of it
# with the option `recorded` shows (records/console-design.md D211). The
# parcels are invented. The note of the second parcel is not recorded.

package recorded

use ui::{Page, RecordedAnswer, Recording}

recordedPage : Page {
    file = "recorded.html"
    title = "Parcels"
    language = "en"
    entry = recorded
}

parcelAnswers : Recording {
    reads = [parcelsRead, firstNoteRead]
    commands = [dayClosed]
}

parcelsRead : RecordedAnswer {
    path = "api/parcels"
    body = "[{\"id\": \"P 1\", \"to\": \"the north quay\"}, {\"id\": \"P 2\", \"to\": \"the lighthouse\"}]"
}

firstNoteRead : RecordedAnswer {
    path = "api/parcels/P%201/note"
    body = "{\"text\": \"Keep </script> dry\"}"
}

dayClosed : RecordedAnswer {
    path = "api/parcels/close"
    status = 409
    body = "{\"code\": \"open-parcel\", \"error\": \"a parcel is still on its way\"}"
}
