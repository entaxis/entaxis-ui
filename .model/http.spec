spec 0.1

# The direct HTTP client of an application's screens (0.6.x
# entaxis-ui-http): only routes the screens use. The host owns
# authentication, authorization, command execution and storage.

package ui

# The public part of an operation's request. Header fields are never client
# inputs.
type HttpRoutePlan {
    name : Text
    method : Text
    path : Text
    body : List<Text> = []

    check name != ""
    check unique(body)
    # A path is absolute and outside the reserved /.entaxis (http_path_ok).
    check startsWith(path, "/")
    check not startsWith(path, "/.entaxis")
    check not contains(split(path, "/"), ".") and not contains(split(path, "/"), "..")
    # Open: every segment is a literal ^[a-zA-Z0-9._~-]+$ other than . and
    # .., or a whole input placeholder {id}. Needs a built-in that matches a
    # text pattern, and quantifiers over the segments.
    check safePath(path)
}

# The service declaration of a binding, projected before any target code is
# emitted: whether it is a query, its fields, the required ones, those the
# gateway supplies as headers, and whether the client supports it.
type HttpBinding {
    route : HttpRoutePlan
    query : Bool
    fields : List<Text>
    required : List<Text>
    headers : List<Text>
    supported : Bool

    check unique(fields)
    check unique(headers)
    # Open: each field has one source (path, body or header) and every field
    # is mapped (http_use_problems). Needs quantifiers over list items.
    check fieldsMapped(route, fields, headers)
}

# One use of a binding by a screen. Opening is an explicitly selected
# input-free command.
type HttpUse {
    name : Text
    query : Bool
    fields : List<Text>
    opening : Bool

    check unique(fields)
    check opening implies not query and empty(fields)
    # Open: the use names one binding of its kind with method GET for a
    # query and POST for a command, no body on a GET, and the screen inputs
    # match the request (http_use_problems). Needs a rule over the bindings,
    # instances of another type.
    check matchesBinding(name, query, fields)
}

# A session identified by a constant GET and required string fields of its
# answer. The application names a logout link only when it has one.
type HttpSession {
    read : Text
    input : Map<Text, Text>
    identity : List<Text>
    logout : Text
    precondition : Option<Text>
    readback : Option<Text>

    check unique(identity)
    check read != "" implies nonempty(identity)
    check nonempty(identity) implies read != ""
    # Open: the read is a screen query with identical literal inputs and the
    # identity fields are required string fields of its answer; field names
    # are identifiers (http_session_problems, http_id). Needs a rule over
    # the screen's queries and a pattern built-in.
    check validSession(read, identity, precondition, readback)
}
