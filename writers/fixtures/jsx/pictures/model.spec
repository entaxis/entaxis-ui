spec 0.1

# The resources and the records the synthetic screen Sketches.jsx names
# (records/console-design.md D177): two SVG files beside this unit, drawn in
# the ink of their place (`currentColor`), and two shapes. A screen names a
# resource by its instance, since a resource's path is relative to the unit
# that declares it (spec docs/resources.md §1) and a screen's unit is written
# by the reader.

package gallery

type Shape {
    id : Text
    name : Text

    check id != ""
    check identity(id)
}

mark : Resource {
    path = "marks/ring.svg"
    media = "image/svg+xml"
}

tile : Resource {
    path = "marks/tile.svg"
    media = "image/svg+xml"
}

round : Shape {
    id = "round"
    name = "Round"
}

square : Shape {
    id = "square"
    name = "Square"
}
