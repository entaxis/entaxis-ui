spec 0.1

# A todo on a list shared by several users: created with a title, edited,
# marked done or not done, deleted; only the list's users may change it.

# Why a call is refused.
type TodoRefusal = NotMember | EmptyTitle

# One todo; members are the users who share the list.
type Todo {
    scope members : List<Text> = []

    create : (actor : Text, title : Text) -> () refuses TodoRefusal
    edit : (actor : Text, title : Text) -> () refuses TodoRefusal
    complete : (actor : Text, done : Bool) -> () refuses TodoRefusal
    delete : (actor : Text) -> () refuses TodoRefusal

    title : Text = ""
    done : Bool = false
    changes : Natural = 0

    state : Absent | Active | Deleted = Absent

    Absent -> Active on create when contains(members, create.in.actor) and create.in.title != "" set title = create.in.title
    Absent -> Absent on create refused NotMember when not contains(members, create.in.actor)
    Absent -> Absent on create refused EmptyTitle when contains(members, create.in.actor) and create.in.title == ""
    Active -> Active on edit when contains(members, edit.in.actor) and edit.in.title != "" set title = edit.in.title, changes = changes + 1
    Active -> Active on edit refused NotMember when not contains(members, edit.in.actor)
    Active -> Active on edit refused EmptyTitle when contains(members, edit.in.actor) and edit.in.title == ""
    Active -> Active on complete when contains(members, complete.in.actor) set done = complete.in.done, changes = changes + 1
    Active -> Active on complete refused NotMember when not contains(members, complete.in.actor)
    Active -> Deleted on delete when contains(members, delete.in.actor)
    Active -> Active on delete refused NotMember when not contains(members, delete.in.actor)

    require state == Absent implies changes == 0
    require state == Active implies title != ""
}

milk : Todo {
    members = ["ann", "ben"]
}

bread : Todo {
    members = ["ann", "ben"]
}
