spec 0.1

# The profile `renamed` of build.spec: the model gives TodoTask the
# collection `todos` too, beside the paths the profile `moved` binds. The
# console reads the binding and nothing of the collection, so its build of
# both profiles is byte for byte the build of `moved`
# (records/console-design.md D160, D163).

renamed {
    todoApi {
        collections = [["TodoTask", "todos"]]
    }
}
