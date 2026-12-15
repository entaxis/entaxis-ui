/// Return the requested file map through a real publisher, including data unsuitable for a file.
package publication;

/// Installed publication checks.
domain files;

/// A normal page and one extra file, each independently controlled by the test.
#[domain(files)]
system Site {
    params {
        path: String = "extra.txt";
        content: json = "site";
    }

    state {
        files: Map<String, json> = {};
    }

    operation stage() {
        update {
            files: put({"index.html": params.content}, params.path, "extra"),
        }
    }

    scenario publish {
        step stage();
        expect {
            state.files["index.html"] == params.content;
        }
    }
}
