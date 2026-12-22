spec 0.1

# The service of the synthetic machine page Machines.jsx
# (records/console-design.md D121 to D123). It serves articles under
# api/articles: an article's machine has five states, a transition that
# stays in its state (comment), two transitions between the same two states
# in opposite directions (submit and revise) and two transitions of one pair
# of states (archive and retire), which its graph joins in one edge with
# two labels. It is a file of its own: a unit of Spec 0.3 that declares an
# `Api` serves systems alone, and transport.spec beside it holds a record.

# An article its authors submit, revise, comment on, approve, publish,
# archive and retire.
type Article {
    submit : () -> ()
    revise : () -> ()
    comment : () -> ()
    approve : () -> ()
    publish : () -> ()
    archive : () -> ()
    retire : () -> ()

    state : Draft | Review | Approved | Published | Archived = Draft

    Draft -> Review on submit
    Review -> Draft on revise
    Review -> Review on comment
    Review -> Approved on approve
    Approved -> Published on publish
    Published -> Archived on archive
    Published -> Archived on retire
}

# The service API (docs/e2e.md §4): Article under /api/articles.
machineApi : Api {
    collections = [["Article", "articles"]]
}
