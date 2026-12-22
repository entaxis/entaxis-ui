spec 0.1

# The records the synthetic screen Tally.jsx reads (records/console-design.md
# D178, D179): four parts of a machine, each with the parts it needs, and the
# type of a part in stock. No field says which parts need a part: the screen
# counts the part among the needs of each other one.

package atlas

type Status = Planned | Built

type Part {
    id : Text
    name : Text
    status : Status = Planned
    needs : List<Part> = []

    check id != ""
    check identity(id)
}

type StockPart {
    name : Text
    status : Status

    check name != ""
    check identity(name)
}

frame : Part {
    id = "frame"
    name = "Frame"
    status = Built
}

engine : Part {
    id = "engine"
    name = "Engine"
    needs = [frame]
}

wheel : Part {
    id = "wheel"
    name = "Wheel"
    status = Built
}

cart : Part {
    id = "cart"
    name = "Cart"
    needs = [frame, engine, wheel]
}
