spec 0.1

# The build of the snapshot of the todo console (records/console-design.md
# D171): the console's units from this checkout, the IR, the kit and the
# console's page and transport, over spec's example todo-docker and the
# recorded answers of snapshot.spec, on the route table of the served build
# `todo` of ../todo-docker/build.spec and ../todo-docker/routes.spec, which
# `spec build` takes beside this unit. The writer ui-web of this checkout's
# build writes the page as a single file that holds the recorded answers
# (options output and snapshot); `task writers:service` builds it and holds
# it to tests/golden/snapshot/index.html.

snapshotConsole : Build {
    sources = ["../../../.model", "../kit", "../console", "../../../console/console.spec", "../../../console/page.spec", "../todo-docker/todo.spec", "snapshot.spec"]
    out = "../../../build/writers/snapshot-site"
    routesOf = todo
}

uiWeb : Plugin {
    name = "ui-web"
    version = "0.1.0"
    protocol = 3
    contributes = [Writer]
    program = "../../../build/writers/release/spec-ui"
    options = [["output", "single-file"], ["snapshot", "snapshot::answers"]]
}
