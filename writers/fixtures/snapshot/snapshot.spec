spec 0.1

# The recorded answers of a snapshot of the todo console
# (records/console-design.md §4.5, D171): answers.json beside this unit, a
# document of the format recorded-answers/1 as a recorder writes it from a
# run of spec's example todo-docker, made up for this fixture. It records
# the list of the tasks (milk open, eggs done), milk alone as its route
# `show` answers it, which the console does not call, milk's `complete`
# moved, eggs' `reopen` refused as Stale and milk's `delete` failed with
# 503; any other request is not recorded. The writer's option `snapshot`
# names the resource `snapshot::answers`.

package snapshot

answers : Resource {
    path = "answers.json"
    media = "application/json"
}
