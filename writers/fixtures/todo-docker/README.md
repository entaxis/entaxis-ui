# todo-docker

`todo.spec` is a copy of `examples/e2e/todo-docker/todo.spec` of the spec repository
(github.com/entaxis/spec) at commit `0078078f18713d91602a3b54dc648b3b8facd0e9`, the spec pin of
`writers/Cargo.toml`. It is unchanged: the service model whose `todoApi : Api {}` gives the type
`TodoTask` the collection `todotasks`, served under `/api/todotasks`.

The writer's test holds its console to `writers/ui-web/tests/golden/todo-docker/index.html`, and
`task writers:service` builds its Go service with `spec build --entry service` and runs the browser
test's two-actor case against it (records/console-design.md D68).
