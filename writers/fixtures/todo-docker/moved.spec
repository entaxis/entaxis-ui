spec 0.1

# The profile `moved` of build.spec: the Go service serves TodoTask under
# /api/todos, the collection the moved table's paths take.

moved {
    todoApi {
        collections = [["TodoTask", "todos"]]
    }
}
