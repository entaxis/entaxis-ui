spec 0.1

# The shared todo list (design §5, examples/todo) as `spec run` should
# formalize the request "a shared todo list running on local docker"
# (docs/e2e.md): the target its draft is compared with. The shapes are those
# of examples/todo (a task's title, version and done; edits by list members
# only; a stale edit refused), made executable: each task is an instance
# whose calls are the members' edits, and the deployed service answers them
# (docs/e2e.md §4, `POST /api/todotasks/{id}/{event}`).

# Why an edit is refused. NotMember: the actor is not a member of the list;
# Stale: the edit names another version than the task's (examples/todo
# `RejectStaleTask`); EmptyTitle: a task's title is empty.
type EditRefusal = NotMember | Stale | EmptyTitle

# One task of a shared list. Scope: `members`, who may edit it. Each edit
# names the actor; every edit but `add` names the version it was made
# against, and each performed edit but `delete` counts the version up.
# `add` creates the task; `rename`, `complete` and `delete` act on an open
# task, `reopen` and `delete` on a done one; an edit in any other state is
# refused without a reason. A refused edit changes nothing.
type TodoTask {
    scope members : List<Text> = []

    add : (actor : Text, title : Text) -> () refuses EditRefusal
    rename : (actor : Text, expectedVersion : Natural, title : Text) -> () refuses EditRefusal
    complete : (actor : Text, expectedVersion : Natural) -> () refuses EditRefusal
    reopen : (actor : Text, expectedVersion : Natural) -> () refuses EditRefusal
    delete : (actor : Text, expectedVersion : Natural) -> () refuses EditRefusal

    title : Text = ""
    version : Natural = 0
    derived done : Bool = state == Done

    state : Absent | Open | Done | Deleted = Absent

    Absent -> Open on add when contains(members, add.in.actor) and add.in.title != "" set title = add.in.title, version = 1
    Absent -> Absent on add refused NotMember when not contains(members, add.in.actor)
    Absent -> Absent on add refused EmptyTitle when contains(members, add.in.actor) and add.in.title == ""
    Open -> Open on rename when contains(members, rename.in.actor) and rename.in.expectedVersion == version and rename.in.title != "" set title = rename.in.title, version = version + 1
    Open -> Open on rename refused NotMember when not contains(members, rename.in.actor)
    Open -> Open on rename refused Stale when contains(members, rename.in.actor) and rename.in.expectedVersion != version
    Open -> Open on rename refused EmptyTitle when contains(members, rename.in.actor) and rename.in.expectedVersion == version and rename.in.title == ""
    Open -> Done on complete when contains(members, complete.in.actor) and complete.in.expectedVersion == version set version = version + 1
    Open -> Open on complete refused NotMember when not contains(members, complete.in.actor)
    Open -> Open on complete refused Stale when contains(members, complete.in.actor) and complete.in.expectedVersion != version
    Done -> Open on reopen when contains(members, reopen.in.actor) and reopen.in.expectedVersion == version set version = version + 1
    Done -> Done on reopen refused NotMember when not contains(members, reopen.in.actor)
    Done -> Done on reopen refused Stale when contains(members, reopen.in.actor) and reopen.in.expectedVersion != version
    Open -> Deleted on delete when contains(members, delete.in.actor) and delete.in.expectedVersion == version
    Open -> Open on delete refused NotMember when not contains(members, delete.in.actor)
    Open -> Open on delete refused Stale when contains(members, delete.in.actor) and delete.in.expectedVersion != version
    Done -> Deleted on delete when contains(members, delete.in.actor) and delete.in.expectedVersion == version
    Done -> Done on delete refused NotMember when not contains(members, delete.in.actor)
    Done -> Done on delete refused Stale when contains(members, delete.in.actor) and delete.in.expectedVersion != version

    require state == Absent or title != ""
    require state == Absent implies version == 0
    require state != Absent implies version >= 1
}

# Alice and Bob share one list; Carol keeps her own (design §8, T9). The
# scenarios use separate tasks, so each runs against a fresh deployment or
# after the other.
milk : TodoTask {
    members = ["alice", "bob"]
}

bread : TodoTask {
    members = ["alice", "bob"]
}

eggs : TodoTask {
    members = ["alice", "bob"]
}

carolNotes : TodoTask {
    members = ["carol"]
}

# The HTTP API (docs/e2e.md §4): each task under /api/todotasks/<name>.
todoApi : Api {}
