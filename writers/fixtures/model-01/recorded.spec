spec 0.1

# A page that calls no service (records/console-design.md D211): the answers
# recorded with a build, which its pages show in place of their origin's.
package ui

# One recorded answer: what the page's origin answered to a request for
# `path`, its `status` and the text of its `body`. The path is the request's as
# the page sends it, relative to the site's root: each value of a placeholder
# percent-encoded, and the query of a GET behind it.
type RecordedAnswer {
    path : Text
    status : Natural = 200
    body : Text = ""

    check path != "" and not startsWith(path, "/")
    check status >= 200 and status < 600
}

# The recorded answers of a build, which the writer's option `recorded`
# names: those of its queries (GET), `reads`, and those of its commands
# (POST), `commands`, one for each path. A page of the build sends no request.
# A request with a recorded answer gets it, each time it is made; any other
# fails as one that no service took. The answers are public with the page: a
# recording holds nothing that a reader of the page may not see.
type Recording {
    reads : List<RecordedAnswer> = []
    commands : List<RecordedAnswer> = []

    check unique(reads.path)
    check unique(commands.path)
}
