# todo-docker

`todo.spec` and `routes.spec` are copies of `examples/e2e/todo-docker/todo.spec` and
`examples/e2e/todo-docker/routes.spec` of the spec repository (github.com/entaxis/spec) at commit
`d458bb2807b9978eddd04ad6225e12c20006d7e0`, and the same at `6df4da8675afae93a6568dd04fc34dd431a66c76`,
the pin of `writers/Cargo.toml` on 2026-12-23. They are unchanged: `todo.spec` is the service model whose `todoApi : Api {}` serves the type `TodoTask`, the
same as at the earlier pins `b09f2d9`, `5618d6e`, `d0572a4` and `0078078`, and `routes.spec`, the same as at `b09f2d9`, is the default route table of
its build `todo`, the five routes of `TodoTask` under `/api/todotasks`.

`build.spec` declares that build, `todo`, whose sources are `todo.spec` and `renamed.spec`, and the
profile `moved`, which moves the five paths of the table to `/api/todos` by the binding alone, the
model untouched. `renamed.spec` declares the profile `renamed`, which gives `TodoTask` the collection
`todos` in the model too. The Go service serves the table it is built from (spec `docs/routes.md`
§8.2), with `moved` alone as with both profiles; until spec d458bb2 it served the default table of
the model's collections, and spec refused `moved` alone (`table-not-served`, S-16).

A console's Build names `todo` in `routesOf` and calls the table of the active profiles
(records/console-design.md D160). The writer's test holds the console of the default table to
`writers/ui-web/tests/golden/todo-docker/` (`index.html`, `routes.json`). `task writers:service`,
part of `task check`, builds the Spec CLI of the pinned revision into `build/spec`, or takes the one
that `SPEC=<path>` names. `task spec-cli` holds its clean revision to the one in `writers/Cargo.lock`.
It builds the console with `spec build --target ui-web` for the default table, byte for
byte the golden files, for the profile `moved`, and for the profiles `moved` and `renamed`, byte for
byte the console of `moved`, and the Go service of `todo` with both profiles
(`spec build --entry service`). It runs the browser test's two-actor case against that service, the
collection renamed in the profile, with the moved console in front of it; and the same case on the
binding moved alone, the collection unchanged, whose test builds the Go service with the profile
`moved` alone, an expected failure naming S-16 until spec d458bb2 closed it (records/console-design.md
D68, D71, D160, D163).

The units here stay `spec 0.1`, and so does the console of the demo, which uses the frozen package
`writers/fixtures/console-01`. A unit has one Spec version. To test the active package,
`task writers:console4` copies the units, rewrites the copy with `spec upgrade` and adds a `Page` of
its own (`tools/ui-build/fixtures/service.spec.in`).
