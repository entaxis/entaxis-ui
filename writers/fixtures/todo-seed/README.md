# Seed of the todo demo

The requests `serve.mjs --seed` sends to the Go service of `writers/fixtures/todo-docker` once it
listens (`task demo:todo`, records/console-design.md D115): the events `add` of `milk` and `bread`,
and `add` then `complete` of `eggs`, through the service's own POST API, so the console opens on
two open tasks with titles, one done and one absent (`carolNotes`). The fixture of spec stays as it
is.
