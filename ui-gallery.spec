/// Check the gallery after the command plan has staged the displayed examples in a fresh directory.
package ui-gallery;
layer world;
use tooling;

/// Each example is an independent application with its own home and temporary files.
domain gallery;

/// The gate receives paths and project names. Source stays in each application directory.
struct Gallery {
    root: String,
    catalog: String,
    names: List<String>,
}

/// Empty computed checks fail in Core. Never let a duplicate replace a previous example or let a
/// name supply a path. Run the same launcher from the checkout for each isolated application.
fn gallery_checks(g: Gallery) -> List<List<String>> {
    if len(set(g.names)) != len(g.names) || any(
        g.names,
        |name| !matches_regex(name, "^[a-zA-Z][a-zA-Z0-9_]*$"),
    ) {
        []
    } else {
        map(
            g.names,
            |name| [
                "--no-stdlib",
                "-w",
                "ui-gallery.spec",
                "-w",
                g.catalog,
                "--closure",
                "ui-gallery",
                "observe",
                "ui-gallery/Project",
                "-p",
                "root=" + g.root,
                "-p",
                "name=" + name,
                "--out",
                g.root + "/" + name + "/render.json",
            ],
        )
    }
}

examples gallery_checks {
    case({root: "demo", catalog: "specs", names: []}) => [];
    case({root: "demo", catalog: "specs", names: ["Card", "Card"]}) => [];
    case({root: "demo", catalog: "specs", names: ["../Card"]}) => [];
}

/// A failed render fails its named gate step. Keep the receipt next to the app it describes.
#[domain(gallery)]
system Project {
    params {
        root: String;
        name: String;
    }

    state {
        digest: String;
    }

    observe {
        run: ["build/entaxis-ui", "render", "${params.root}/${params.name}/app"];
        env: {
            HOME: "${params.root}/${params.name}",
            ENTAXIS_RUN_HOME: "${params.root}/${params.name}",
            TMPDIR: "${params.root}/${params.name}",
            PATH: "",
        };
        outputs: {digest: "sha256(result.stdout)"};
    }
}

/// A distinct result for each name, including any component that fails to compile.
#[extends(tooling::Gate), domain(gallery)]
system Examples {
    params {
        checks: List<List<String>> = gallery_checks(examples());
    }
}

data-input examples {
    file: "build/commands/gallery.json";
    type: "Gallery";
}
