spec 0.1

# The profile `renamed` of build.spec: the model gives TodoTask the
# collection `todos`, so the Go service, which serves the default table of
# the model's collections until it is built from a table (S-16, spec
# docs/routes.md §8.2), serves the paths the profile `moved` binds. With
# `moved` alone the model is untouched and spec refuses to build the Go
# service (`table-not-served`): records/console-design.md D110, D113.

renamed {
    todoApi {
        collections = [["TodoTask", "todos"]]
    }
}
