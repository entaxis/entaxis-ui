spec 0.1

# The records and the icon the synthetic screen Dependents.jsx shows
# (records/console-design.md D182, D183): five parts of a machine, each with
# the parts it needs.

package bench

type Part {
    id : Text
    name : Text
    needs : List<Part> = []

    check id != ""
    check identity(id)
}

cog : Resource {
    path = "marks/cog.svg"
    media = "image/svg+xml"
}

engine : Part {
    id = "engine"
    name = "Engine"
    needs = [frame, tank]
}

frame : Part {
    id = "frame"
    name = "Frame"
}

tank : Part {
    id = "tank"
    name = "Tank"
    needs = [frame]
}

wheel : Part {
    id = "wheel"
    name = "Wheel"
}

cart : Part {
    id = "cart"
    name = "Cart"
    needs = [engine, frame, wheel]
}
