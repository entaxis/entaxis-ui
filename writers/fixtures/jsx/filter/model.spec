spec 0.1

# The records the synthetic screen Bookshelf.jsx shows as rows with two
# filters (records/console-design.md D187): four books of a library, each on
# one floor and of one or more subjects.

package library

type Floor = Lower | Upper

type Subject = Maps | Music | Rivers

type Book {
    id : Text
    title : Text
    floor : Floor
    subjects : List<Subject>

    check id != ""
    check identity(id)
}

atlas : Book {
    id = "atlas"
    title = "An atlas of rivers"
    floor = Lower
    subjects = [Maps, Rivers]
}

ferries : Book {
    id = "ferries"
    title = "Ferries and their pilots"
    floor = Upper
    subjects = [Rivers]
}

songs : Book {
    id = "songs"
    title = "Songs for two voices"
    floor = Upper
    subjects = [Music]
}

streets : Book {
    id = "streets"
    title = "Streets of the old town"
    floor = Upper
    subjects = [Maps]
}
