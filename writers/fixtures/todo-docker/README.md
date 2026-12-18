# todo-docker

`todo.spec` and `routes.spec` are copies of `examples/e2e/todo-docker/todo.spec` and
`examples/e2e/todo-docker/routes.spec` of the spec repository (github.com/entaxis/spec) at commit
`d458bb2807b9978eddd04ad6225e12c20006d7e0`, spec main and the spec pin of `writers/Cargo.toml`. They are
unchanged: `todo.spec` is the service model whose `todoApi : Api {}` serves the type `TodoTask`, the
same as at the earlier pins `b09f2d9`, `5618d6e`, `d0572a4` and `0078078`, and `routes.spec`, the same as at `b09f2d9`, is the default route table of
its build `todo`, the five routes of `TodoTask` under `/api/todotasks`.

`build.spec` declares that build, `todo`, whose sources are `todo.spec` and `renamed.spec`, and the
profile `moved`, which moves the five paths of the table to `/api/todos` by the binding alone, the
model untouched. `renamed.spec` declares the profile `renamed`, which gives `TodoTask` the collection
`todos` in the model too, since the Go service serves the default table of the model's collections
until spec builds it from a table (spec `docs/routes.md` §8.2, S-16): with both profiles, spec
holds the moved table to what the Go service serves and builds it; with `moved` alone it refuses
(`table-not-served`).

A console's Build names `todo` in `routesOf` and calls the table of the active profiles
(records/console-design.md D160). The writer's test holds the console of the default table to
`writers/ui-web/tests/golden/todo-docker/` (`index.html`, `routes.json`). `task writers:service`,
part of `task check:studio`, builds the project with the spec command line `task spec-cli` builds
from the same pin: the console with `spec build --target ui-web` for the default table, byte for
byte the golden files, for the profile `moved`, and for the profiles `moved` and `renamed`, byte for
byte the console of `moved`, and the Go service of `todo` with both profiles
(`spec build --entry service`). It runs the browser test's two-actor case against that service, the
collection renamed in the profile, with the moved console in front of it; and the same case on the
binding moved alone, the collection unchanged, as an expected failure that names S-16, whose test
builds the Go service with the profile `moved` alone (records/console-design.md D68, D71, D160,
D163).
