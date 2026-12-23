systems 2

/// What the service of the shelf may use on `entaxis-host-run`: one listener of the loopback on a
/// free port, and no peer.
package shelf-bindings;

/// The bindings (`entaxis-bindings/2`) without the digest of the module, which only its build
/// knows.
fn door_bindings() -> Any {
    let runner = {provider: "runner", scope: {}};
    {
        format: "entaxis-bindings/2",
        name: "door",
        digest: "",
        role: "run",
        args: [],
        listen: "loopback",
        runner: {health: "127.0.0.1:0"},
        capabilities: {
            stdio: {provider: "process"},
            process: runner,
            service: runner,
            clock: {provider: "system", scope: {}},
            records: {
                provider: "memory",
                scope: {collections: ["instances"], mode: "ReadWrite"},
            },
            streamIn: {
                provider: "local",
                scope: {listeners: ["shelf"], secure: []},
                settings: {listeners: {shelf: {address: "127.0.0.1:0"}}, secret: false},
            },
            streamOut: {
                provider: "local",
                scope: {peers: []},
                settings: {secret: false},
            },
        },
    }
}

/// The file of the bindings.
system Bindings {
    state {
        files: Map<String, String> = {};
    }

    operation render() {
        update { files: {"bindings.json": to_json(door_bindings())} };
    }

    scenario render {
        step render();
        expect {
            parse_json_result(state.files["bindings.json"]).value == door_bindings();
        }
    }
}
