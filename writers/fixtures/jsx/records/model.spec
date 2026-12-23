spec 0.1

# The model the synthetic screens Board.jsx and Reviews.jsx read their
# values from (records/page-values-design.md §2.2; part 1 of its §3): the teams, the
# gaps they own, the milestones that need gaps, and one board. A page reads
# the fields an instance or its type's default gives a value: `id`, `title`,
# `status`, `note`, a milestone's `tasks`, `window`, `share` and `fixed` (a
# number, a duration, a decimal and a Boolean), the references `owner`,
# `lead` and `first`, the reference `reviewer`, which a gap may leave
# absent, and the lists of references `needs`. The derived
# fields `ready` and `open` and the answer of the query `leader` have no
# value on a page: a request holds a system's evaluated state alone, and a page
# that reads one is refused (refused/Ready.jsx, refused/Answer.jsx).
# Hand-written spec 0.1, as a fixture's transport is; the reader resolves
# the screen's names against it (`--with`, records/console-design.md D62).

package gov

type Team {
    id : Text
    name : Text

    check id != ""
    # Open: the id identifies a team among the teams of a list. Needs a rule
    # over each list that holds the records; a rule over all instances of
    # the type is another rule.
    check identity(id)
}

type Gap {
    id : Text
    title : Text
    status : Open | Resolved = Open
    owner : Team
    reviewer : Option<Team> = absent
    note : Option<Text> = absent
    needs : List<Gap> = []
    derived ready : Bool = status == Open and (all n in needs : n.status == Resolved)

    check id != ""
    # Open: as Team's.
    check identity(id)
}

type Milestone {
    id : Text
    title : Text
    needs : List<Gap> = []
    tasks : Natural = 0
    window : Duration = 0ms
    share : Decimal = 0.0
    fixed : Bool = false
    derived open : Natural = count(needs.status, Open)

    check id != ""
    # Open: as Team's.
    check identity(id)
}

type Board {
    title : Text
    lead : Team
    first : Milestone
    query leader : () -> (name : Text)

    on leader answer name = lead.name
}

language : Team {
    id = "language"
    name = "Language"
}

writers : Team {
    id = "writers"
    name = "Writers"
}

collections : Gap {
    id = "collections"
    title = "Collections in a type"
    status = Resolved
    owner = language
}

loops : Gap {
    id = "loops"
    title = "Loops over a list"
    owner = language
    reviewer = writers
    note = "Waits for collections"
    needs = [collections]
}

tables : Gap {
    id = "tables"
    title = "A table of records"
    owner = writers
    needs = [collections, loops]
}

firstPage : Milestone {
    id = "first-page"
    title = "First page"
    needs = [collections, tables]
    tasks = 12
    window = 3600000ms
    share = 0.5
    fixed = true
}

ranking : Milestone {
    id = "ranking"
    title = "Ranked lists"
    needs = [loops]
}

later : Milestone {
    id = "later"
    title = "Later"
}

roadmap : Board {
    title = "Gaps and roadmap"
    lead = language
    first = firstPage
}
