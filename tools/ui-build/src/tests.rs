use super::*;
use std::ffi::OsStr;
use std::os::unix::fs::symlink;
use std::sync::OnceLock;
use std::sync::atomic::{AtomicUsize, Ordering};

struct Scratch(PathBuf);

impl Scratch {
    fn new() -> Self {
        static NEXT: AtomicUsize = AtomicUsize::new(0);
        static PARENT: OnceLock<PathBuf> = OnceLock::new();
        let dir = PARENT.get_or_init(|| {
            let repo = Path::new(env!("CARGO_MANIFEST_DIR"))
                .ancestors()
                .nth(2)
                .unwrap();
            output::directory(repo, Path::new("build/ui-build/tests")).unwrap()
        });
        let root = dir.join(format!(
            "project {}-{}",
            std::process::id(),
            NEXT.fetch_add(1, Ordering::Relaxed)
        ));
        fs::create_dir(&root).unwrap();
        Self(root)
    }

    fn ui(&self) -> Build {
        Build {
            root: self.0.clone(),
            spec: self.0.join("pinned tools/spec"),
        }
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        fs::remove_dir_all(&self.0).unwrap();
    }
}

#[test]
fn generated_directories_are_strict_children_of_build() {
    let tmp = Scratch::new();
    let ui = tmp.ui();
    for bad in [
        "",
        ".",
        "build",
        "build/..",
        "build/../build/reentered",
        "build/x/../y",
        "outside",
    ] {
        assert!(ui.fresh(Path::new(bad), &[]).is_err(), "{bad}");
    }
    assert!(
        ui.fresh(&ui.root.parent().unwrap().join("elsewhere"), &[])
            .is_err()
    );
    let dir = ui.fresh(Path::new("build/my console"), &["todo"]).unwrap();
    fs::create_dir(dir.join("todo")).unwrap();
    fs::write(dir.join("todo/index.html"), b"previous").unwrap();
    let unrelated = dir.join("unrelated");
    fs::write(&unrelated, b"preserve").unwrap();
    assert!(ui.fresh(&dir, &["todo"]).is_err());
    assert!(dir.join("todo/index.html").exists());
    fs::remove_file(unrelated).unwrap();
    assert_eq!(dir, ui.fresh(&dir, &["todo"]).unwrap());
    assert!(!dir.join("todo").exists());
}

#[test]
fn symlinks_in_an_ancestor_a_leaf_or_previous_output_are_refused() {
    let tmp = Scratch::new();
    let ui = tmp.ui();
    let target = ui.root.join("target");
    fs::create_dir(&target).unwrap();
    fs::write(target.join("protected"), b"preserve").unwrap();
    symlink(&target, ui.root.join("build")).unwrap();
    assert!(ui.fresh(Path::new("build/site"), &[]).is_err());
    assert!(!target.join("site").exists());
    fs::remove_file(ui.root.join("build")).unwrap();
    let dir = ui.fresh(Path::new("build/writers"), &[]).unwrap();
    symlink(&target, dir.join("site")).unwrap();
    assert!(ui.fresh(&dir.join("site"), &["protected"]).is_err());
    assert!(ui.fresh(&dir, &["site"]).is_err());
    assert_eq!(fs::read(target.join("protected")).unwrap(), b"preserve");
    assert!(compare(&dir.join("site/protected"), &target.join("protected")).is_err());
}

#[test]
fn never_clean_a_directory_containing_the_selected_executable() {
    let tmp = Scratch::new();
    let mut ui = tmp.ui();
    let dir = ui.fresh(Path::new("build/bin"), &[]).unwrap();
    ui.spec = dir.join("spec");
    assert!(ui.fresh(&dir, &["spec"]).is_err());
}

#[test]
fn refuse_a_link_in_the_install_or_browser_results_directory() {
    let tmp = Scratch::new();
    let mut ui = tmp.ui();
    let browser = ui.root.join("browser");
    fs::create_dir(&browser).unwrap();
    ui.browser_outputs(&browser).unwrap();
    let modules = browser.join("node_modules");
    symlink(&tmp.0, &modules).unwrap();
    assert!(ui.browser_outputs(&browser).is_err());
    fs::remove_file(&modules).unwrap();
    let results = ui.root.join("build/writers/ui-web/browser-service-results");
    symlink(&tmp.0, results.join("escape")).unwrap();
    assert!(ui.browser_outputs(&browser).is_err());
    fs::remove_file(results.join("escape")).unwrap();
    ui.spec = modules.join("spec");
    assert!(ui.browser_outputs(&browser).is_err());
}

#[test]
fn compare_requires_two_readable_files_with_identical_bytes() {
    let tmp = Scratch::new();
    let a = tmp.0.join("artifact");
    let b = tmp.0.join("golden");
    fs::write(&a, b"\xff\n").unwrap();
    assert!(compare(&a, &b).is_err());
    fs::write(&b, b"\xff").unwrap();
    assert!(compare(&a, &b).is_err());
    fs::write(&b, b"\xff\n").unwrap();
    compare(&a, &b).unwrap();
}

#[test]
fn a_known_refusal_needs_its_texts_and_ends_when_the_build_passes() {
    let tmp = Scratch::new();
    let file = tmp.0.join("of no record type");
    let mut cat = Command::new("cat");
    cat.arg(&file);
    let mut check = |texts: &[&str]| refused(&mut cat, texts, "the-gap").map_err(|e| e.to_string());
    check(&["cat", "of no record type"]).unwrap();
    let other = check(&["cat", "another text"]).unwrap_err();
    assert!(other.contains("expected `another text`"), "{other}");
    fs::write(&file, "of no record type").unwrap();
    let closed = check(&["of no record type"]).unwrap_err();
    assert!(closed.contains("the gap the-gap is closed"), "{closed}");
}

#[test]
fn a_change_to_any_expected_artifact_fails_the_comparison() {
    let tmp = Scratch::new();
    let ui = tmp.ui();
    let golden = ui.root.join(GOLDEN);
    let todo = ui.root.join(TODO);
    let mut files = vec![ui.root.join(RUNTIME)];
    let pages = ui.root.join(PAGES);
    for page in pages::PAGES {
        for dir in [
            pages.join(page.name).join("out/ui-web"),
            ui.root.join(page.golden()),
        ] {
            files.extend(page.files.iter().map(|name| dir.join(name)));
        }
    }
    for (dir, names) in [
        (ui.root.join(LIVE), "app.js graph.mjs graph.wasm"),
        (ui.root.join(LAYOUT), "graph.mjs graph.wasm"),
        (todo.join("default"), "index.html routes.json"),
        (golden.join("todo-docker"), "index.html routes.json"),
        (todo.join("moved"), "index.html routes.json app.css app.js"),
        (
            todo.join("renamed"),
            "index.html routes.json app.css app.js",
        ),
        (golden.join("console-kinds"), "app.css"),
        (golden.join("todo-docker-v2"), "index.html"),
        (golden.join("console-kinds-v2"), "index.html"),
        (ui.root.join("todo"), "index.html app.css app.js"),
        (ui.root.join("kinds"), "index.html app.css app.js"),
    ] {
        files.extend(names.split_whitespace().map(|name| dir.join(name)));
    }
    let check = || -> Result<()> {
        ui.compare_sites()?;
        for fixture in &FIXTURES {
            ui.compare_console4(&ui.root.join(fixture.name), fixture)?;
        }
        for page in pages::PAGES {
            ui.compare_page(page, &pages.join(page.name))?;
        }
        Ok(())
    };
    for path in &files {
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, b"expected").unwrap();
    }
    check().unwrap();
    for path in files {
        fs::write(&path, b"unexpected").unwrap();
        assert!(check().is_err(), "{} was not checked", path.display());
        fs::write(path, b"expected").unwrap();
    }
}

fn args(cmd: &Command) -> Vec<&str> {
    cmd.get_args().map(|arg| arg.to_str().unwrap()).collect()
}

fn setting<'a>(cmd: &'a Command, key: &str) -> &'a OsStr {
    cmd.get_envs().find(|(k, _)| *k == key).unwrap().1.unwrap()
}

#[test]
fn todo_demo_and_moved_binding_use_the_same_executable_in_the_project() {
    let tmp = Scratch::new();
    let ui = tmp.ui();
    let dir = ui.root.join(TODO);
    for (profile, expected) in [
        ("", &[][..]),
        ("moved", &["--profile", "moved"][..]),
        (
            "moved renamed",
            &["--profile", "moved", "--profile", "renamed"][..],
        ),
    ] {
        let console = ui.todo_build(&dir, profile, false);
        let service = ui.todo_build(&dir, profile, true);
        for cmd in [&console, &service] {
            assert_eq!(cmd.get_program(), ui.spec);
            assert_eq!(setting(cmd, "SPEC"), ui.spec);
            assert_eq!(setting(cmd, "XDG_DATA_HOME"), dir.join("data"));
            assert_eq!(cmd.get_current_dir().unwrap(), dir.join("project"));
        }
        assert_eq!(
            &args(&console)[..6],
            [
                "build",
                "console.spec",
                "build.spec",
                "routes.spec",
                "--target",
                "ui-web"
            ]
        );
        assert_eq!(&args(&console)[6..], expected);
        assert_eq!(setting(&service, "CGO_ENABLED"), "0");
        let a = args(&service);
        assert_eq!(
            &a[..7],
            [
                "build",
                "build.spec",
                "routes.spec",
                "--target",
                "go",
                "--entry",
                "service"
            ]
        );
        assert_eq!(&a[7..a.len() - 2], expected);
        assert_eq!(
            &a[a.len() - 2..],
            ["--out", dir.join("service").to_str().unwrap()]
        );
    }
}

#[test]
fn model_and_service_share_the_checked_spec_and_keep_separate_outputs() {
    let tmp = Scratch::new();
    let ui = tmp.ui();
    for fixture in &FIXTURES {
        let [model, build] = ui.service4_commands(fixture);
        for cmd in [&model, &build] {
            assert_eq!(cmd.get_program(), ui.spec);
            assert_eq!(setting(cmd, "SPEC"), ui.spec);
            assert_eq!(cmd.get_current_dir().unwrap(), ui.root);
        }
        let dir = ui.root.join(fixture.service);
        assert_eq!(args(&model), ["model", fixture.source]);
        assert_eq!(setting(&build, "CGO_ENABLED"), "0");
        assert_eq!(
            args(&build),
            [
                "build",
                "--v2",
                "--model",
                dir.join("model.json").to_str().unwrap(),
                "--name",
                fixture.name,
                "--target",
                "go",
                "--entry",
                "service",
                "--out",
                dir.join("build").to_str().unwrap(),
            ]
        );
    }
}

#[test]
fn the_service_of_a_systems_unit_is_built_from_the_unit() {
    let tmp = Scratch::new();
    let ui = tmp.ui();
    let build = ui.gauges_service();
    assert_eq!(build.get_program(), ui.spec);
    assert_eq!(setting(&build, "CGO_ENABLED"), "0");
    assert_eq!(
        args(&build),
        [
            "build",
            "writers/fixtures/jsx/gauges/program.spec",
            "--name",
            "gauges",
            "--target",
            "go",
            "--entry",
            "service",
            "--out",
            ui.root
                .join("build/writers/gauges-service/build")
                .to_str()
                .unwrap(),
        ]
    );
}

#[test]
fn playwright_receives_the_checked_spec_and_every_site_and_service() {
    let tmp = Scratch::new();
    let ui = tmp.ui();
    let [ci, browser] = ui.browser();
    for cmd in [&ci, &browser] {
        assert_eq!(
            cmd.get_current_dir().unwrap(),
            ui.root.join("writers/ui-web/tests/browser")
        );
        assert_eq!(setting(cmd, "SPEC"), ui.spec);
    }
    assert_eq!(ci.get_program(), "npm");
    assert_eq!(args(&ci), ["ci", "--no-audit", "--no-fund"]);
    assert_eq!(browser.get_program(), "unshare");
    assert_eq!(
        args(&browser),
        [
            "--map-root-user",
            "--net",
            "npx",
            "playwright",
            "test",
            "--config",
            "playwright.service.config.mjs",
            "--workers=1"
        ]
    );
    assert_eq!(setting(&browser, "UI_WEB_SPEC"), ui.spec);
    for (key, path) in [
        ("UI_WEB_SERVICE", "todo-console/service/go/todo"),
        ("UI_WEB_CONSOLE", "todo-console/renamed"),
        ("UI_WEB_CONSOLE_MOVED", "todo-console/moved"),
        ("UI_WEB_PROJECT", "todo-console/project"),
        ("UI_WEB_SITE", "pages/livegraph/out/ui-web"),
        ("UI_WEB_SERVICE4", "todo-docker-service-v2/build/go/todo"),
        ("UI_WEB_CONSOLE4", "console4/todo/out/ui-web"),
        (
            "UI_WEB_SERVICE4_KINDS",
            "console-kinds-service-v2/build/go/kinds",
        ),
        ("UI_WEB_CONSOLE4_KINDS", "console4/kinds/out/ui-web"),
        ("UI_WEB_SERVICE4_GAUGES", "gauges-service/build/go/gauges"),
        ("UI_WEB_GAUGES", "gauges/page/out/ui-web"),
    ] {
        assert_eq!(
            setting(&browser, key),
            ui.root.join("build/writers").join(path)
        );
    }
}

#[test]
fn fixture_manifests_use_the_selected_protocol_and_local_writer() {
    let tmp = Scratch::new();
    let ui = tmp.ui();
    let digest = format!("sha256:{}", "a".repeat(64));
    let program = format!("\"{}/build/writers/release/spec-ui\"", ui.root.display());
    for (name, template, spec, inputs) in [
        (
            "todo",
            include_str!("../fixtures/todo.spec.in"),
            "spec 0.1\n",
            ["protocol = 3", "routesOf = todo", "program = "],
        ),
        (
            "kinds",
            include_str!("../fixtures/console4.spec.in"),
            "spec 0.1\n",
            ["protocol = 4", r#"name = "kinds-console4""#, "program = "],
        ),
        (
            "todo-03",
            include_str!("../fixtures/todo-03.spec.in"),
            "spec 0.3\n",
            ["protocol: 3;", "routesOf: todo;", "program: "],
        ),
        (
            "kinds-03",
            include_str!("../fixtures/console4-03.spec.in"),
            "spec 0.3\n",
            ["protocol: 4;", r#"name: "kinds-03-console4";"#, "program: "],
        ),
    ] {
        let path = tmp.0.join(name);
        ui.manifest(&path, template, name, &digest).unwrap();
        let text = fs::read_to_string(&path).unwrap();
        for input in inputs {
            assert!(text.contains(input), "{name}: {input}");
        }
        assert!(text.starts_with(spec) && text.contains(&program));
        assert_eq!(text.contains(r#""page.spec""#), spec == "spec 0.3\n");
        assert!(text.contains(&digest));
        assert!(!text.contains('@'));
        assert!(ui.manifest(&path, template, name, &digest).is_err());
    }
}

#[test]
fn every_page_names_its_units_and_its_golden_files() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"))
        .ancestors()
        .nth(2)
        .unwrap();
    let fixtures = root.join("writers/fixtures");
    for page in pages::PAGES {
        for source in page.staged() {
            assert!(fixtures.join(&source).exists(), "{}: {source}", page.name);
        }
        for file in page.files {
            let golden = root.join(page.golden()).join(file);
            assert!(golden.is_file(), "{}", golden.display());
        }
        let writer = Path::new("/tools/spec-ui");
        let text = page.manifest(writer).unwrap();
        assert!(text.starts_with("spec 0.1\n") && !text.contains('@'));
        assert_eq!(text.contains("options = [[\""), page.variant.is_some());
        assert_eq!(text.contains("routesOf = "), page.service.is_some());
        if let Some(service) = page.service {
            for unit in service.sources() {
                assert!(fixtures.join(&unit).is_file(), "{unit}");
                assert!(!page.sources().contains(&unit));
            }
        }
        let site = page.site(writer).unwrap();
        assert_eq!(
            site.is_some(),
            ["machine", "marks", "messages", "workbench"].contains(&page.name)
        );
        match site {
            Some(site) => {
                assert!(site.starts_with("spec 0.3\n") && !site.contains('@'));
                assert!(site.contains("    routesOf: "));
                assert!(site.contains(r#"program: "/tools/spec-ui";"#));
                assert!(!text.contains("Plugin"));
                pages::draft(&site).unwrap();
            }
            None => assert!(text.contains(r#"program = "/tools/spec-ui""#)),
        }
    }
}

#[test]
fn a_page_is_built_over_the_draft_by_one_changed_line() {
    let text = "Plugin uiWeb {\n    protocol: 3;\n}\n";
    assert_eq!(
        pages::draft(text).unwrap(),
        "Plugin uiWeb {\n    protocol: 4;\n}\n"
    );
    assert!(pages::draft("").is_err());
    assert!(pages::draft(&text.repeat(2)).is_err());
}

#[test]
fn both_protocols_write_the_same_files() {
    let tmp = Scratch::new();
    let [drafted, published] = ["out-4", "out"].map(|n| tmp.0.join(n));
    for dir in [&drafted, &published] {
        fs::create_dir_all(dir.join("guide")).unwrap();
        fs::write(dir.join("guide/graph.wasm"), b"\0asm").unwrap();
    }
    let check = || pages::compare_dirs(&drafted, &published);
    check().unwrap();
    fs::write(drafted.join("guide/graph.wasm"), b"\0as").unwrap();
    assert!(check().is_err());
    fs::write(drafted.join("guide/graph.wasm"), b"\0asm").unwrap();
    for dir in [&drafted, &published] {
        fs::write(dir.join("page.html"), b"<p>").unwrap();
        assert_eq!(check().is_ok(), dir == &published);
    }
}

#[test]
fn written_units_are_the_active_ones() {
    let tmp = Scratch::new();
    let [written, active] = ["written", "active"].map(|n| tmp.0.join(n));
    for dir in [&written, &active] {
        fs::create_dir(dir).unwrap();
        assert!(pages::compare_units(&written, &active).is_err());
    }
    let unit = |dir: &Path, name: &str, text: &str| fs::write(dir.join(name), text).unwrap();
    for dir in [&written, &active] {
        unit(dir, "page.spec", "expected");
    }
    unit(&active, "README.md", "notes");
    unit(&active, ".spec", "a manifest");
    unit(&active, "Page.jsx", "its source");
    pages::compare_units(&written, &active).unwrap();
    unit(&written, "page.spec", "unexpected");
    assert!(pages::compare_units(&written, &active).is_err());
    unit(&written, "page.spec", "expected");
    unit(&active, "other.spec", "added");
    assert!(pages::compare_units(&written, &active).is_err());
    unit(&written, "other.spec", "added");
    pages::compare_units(&written, &active).unwrap();
}

#[test]
fn a_report_holds_the_cases_of_this_repository() {
    let case = |file: &str, outcome: &str| serde_json::json!({"case": "a/b", "file": file, "outcome": outcome});
    let report = |cases: &[serde_json::Value]| serde_json::json!({"projects": [{"cases": cases}]});
    let catalog = case("../../build/catalog/specs/std/brand.spec", "refused");
    let own = |outcome| case("shelf-desk.spec", outcome);
    let failed = |cases: &[serde_json::Value]| served::failed(&report(cases));
    assert!(failed(&[catalog.clone(), own("pass")]).unwrap().is_empty());
    for outcome in ["fail", "refused", "waiting"] {
        let bad = failed(&[own("pass"), own(outcome)]).unwrap();
        assert_eq!(bad, [own(outcome).to_string()]);
    }
    assert!(failed(&[catalog]).is_err());
    assert!(failed(&[]).is_err());
}

#[test]
fn a_trace_gives_the_files_a_scenario_wrote() {
    let line = |set: serde_json::Value| serde_json::json!({"step": 1, "set": set}).to_string();
    let names = ["app.js", "index.html"];
    let page = r#"{"app.js": "x", "index.html": "<p>"}"#;
    let files = served::files(&line(serde_json::json!({"files": page})), &names).unwrap();
    assert_eq!(files, ["x", "<p>"]);
    let other = r#"{"../app.js": "x", "index.html": "<p>"}"#;
    assert!(served::files(&line(serde_json::json!({"files": other})), &names).is_err());
    let refused = r#"{"outcome": "refused", "data": {"problems": "reserve has no route"}}"#;
    let problem = served::files(refused, &names).unwrap_err().to_string();
    assert!(problem.contains("reserve has no route"), "{problem}");
    assert!(served::files("", &names).is_err());
}
