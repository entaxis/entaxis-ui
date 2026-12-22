spec 0.1

# The records and the icons the synthetic screen Front.jsx shows
# (records/console-design.md D184): three shelves of a library.

package shelf

type Floor = Lower | Upper

type Shelf {
    id : Text
    holds : Text
    floor : Floor

    check id != ""
    check identity(id)
}

lock : Resource {
    path = "marks/lock.svg"
    media = "image/svg+xml"
}

books : Resource {
    path = "marks/books.svg"
    media = "image/svg+xml"
}

atlases : Shelf {
    id = "Atlases"
    holds = "Maps of the world and of its parts"
    floor = Lower
}

novels : Shelf {
    id = "Novels"
    holds = "Stories by the name of their author"
    floor = Upper
}

scores : Shelf {
    id = "Scores"
    holds = "Music for one instrument and for many"
    floor = Upper
}
