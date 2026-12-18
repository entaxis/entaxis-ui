# todo-docker

`todo.spec` and `routes.spec` are copies of `examples/e2e/todo-docker/todo.spec` and
`examples/e2e/todo-docker/routes.spec` of the spec repository (github.com/entaxis/spec) at commit
`b09f2d9f7f083e69abf9274e28eb80394af63ff2`, the spec pin of `writers/Cargo.toml`. They are
unchanged: `todo.spec` is the service model whose `todoApi : Api {}` serves the type `TodoTask`, the
same as at the earlier pins `5618d6e`, `d0572a4` and `0078078`, and `routes.spec` is the default route table of
its build `todo`, the five routes of `TodoTask` under `/api/todotasks`.

`build.spec` declares that build, `todo`, whose sources are `todo.spec` and `moved.spec`, and the
profile `moved`, which moves the five paths of the table to `/api/todos`. `moved.spec` gives
`TodoTask` the collection `todos` in that profile, since the Go service serves the default table of
the model's collections until spec builds it from a table (spec `docs/routes.md` §8.2): with the
profile, spec holds the moved table to what the Go service serves and builds it.

A console's Build names `todo` in `routesOf` and calls the table of the active profile
(records/console-design.md D160). The writer's test holds the console of the default table to
`writers/ui-web/tests/golden/todo-docker/` (`index.html`, `routes.json`). `task writers:service`,
part of `task check:studio`, builds the project with the spec command line `task spec-cli` builds
from the same pin: the console with `spec build --target ui-web` for the default table, byte for
byte the golden files, and for the profile `moved`, and the Go service of `todo` with the profile
`moved` (`spec build --entry service`). It runs the browser test's two-actor case against that
service, with the moved console in front of it (records/console-design.md D68, D71, D160).
