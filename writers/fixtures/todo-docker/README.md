# todo-docker

`todo.spec` is a copy of `examples/e2e/todo-docker/todo.spec` of the spec repository
(github.com/entaxis/spec) at commit `b09f2d9f7f083e69abf9274e28eb80394af63ff2`, the spec pin of
`writers/Cargo.toml`, where it is the same as at the earlier pins `5618d6e`, `d0572a4` and `0078078`. It is unchanged: the
service model whose `todoApi : Api {}` gives the type
`TodoTask` the collection `todotasks`, served under `/api/todotasks`.

The writer's test holds its console to `writers/ui-web/tests/golden/todo-docker/index.html`, and
`task writers:service`, part of `task check:studio`, builds its Go service with `spec build --entry service`
of the command line `task spec-cli` builds from the same pin, and runs the browser
test's two-actor case against it (records/console-design.md D68, D71).
