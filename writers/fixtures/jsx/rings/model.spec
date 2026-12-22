spec 0.1

# The records the synthetic screen Rings.jsx reads (records/console-design.md
# D181): four parts of a machine, three of them built, one planned and none
# retired, and the type of the visits of a day with one result.

package shop

type Status = Planned | Built | Retired

type Part {
    id : Text
    status : Status = Built

    check id != ""
    check identity(id)
}

type Visits {
    result : Text
    visits : Natural

    check result != ""
    check identity(result)
}

frame : Part {
    id = "frame"
}

wheel : Part {
    id = "wheel"
}

seat : Part {
    id = "seat"
}

engine : Part {
    id = "engine"
    status = Planned
}
