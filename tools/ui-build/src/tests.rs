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
fn a_change_to_any_expected_artifact_fails_the_comparison() {
    let tmp = Scratch::new();
    let ui = tmp.ui();
    let golden = ui.root.join(GOLDEN);
    let todo = ui.root.join(TODO);
    let mut files = vec![ui.root.join(RUNTIME)];
    for (dir, names) in [
        (
            ui.root.join(LIVE).join("site"),
            "live.html current.html hidden.html app.js graph.mjs graph.wasm",
        ),
        (
            golden.join("livegraph-page"),
            "live.html current.html hidden.html",
        ),
        (ui.root.join("build/layout-wasm"), "graph.mjs graph.wasm"),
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
    assert_eq!(browser.get_program(), "npx");
    assert_eq!(
        args(&browser),
        [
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
        ("UI_WEB_SITE", "livegraph-site/site"),
        ("UI_WEB_SERVICE4", "todo-docker-service-v2/build/go/todo"),
        ("UI_WEB_CONSOLE4", "console4/todo/out/ui-web"),
        (
            "UI_WEB_SERVICE4_KINDS",
            "console-kinds-service-v2/build/go/kinds",
        ),
        ("UI_WEB_CONSOLE4_KINDS", "console4/kinds/out/ui-web"),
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
    for (name, template, protocol, input) in [
        (
            "todo",
            include_str!("../fixtures/todo.spec.in"),
            3,
            "routesOf = todo",
        ),
        (
            "live",
            include_str!("../fixtures/live.spec.in"),
            3,
            r#""Live.spec", "Current.spec", "Hidden.spec", "page.spec", "transport.spec""#,
        ),
        (
            "kinds",
            include_str!("../fixtures/console4.spec.in"),
            4,
            r#"name = "kinds-console4""#,
        ),
    ] {
        let path = tmp.0.join(name);
        ui.manifest(&path, template, name, &digest).unwrap();
        let text = fs::read_to_string(&path).unwrap();
        assert!(text.contains(&format!("protocol = {protocol}")));
        assert!(text.contains(input));
        assert!(text.contains(&format!(
            r#"program = "{}/build/writers/release/spec-ui""#,
            ui.root.display()
        )));
        assert_eq!(text.contains(&digest), name != "live");
        assert_eq!(text.contains("Hidden.spec"), name == "live");
        assert!(!text.contains('@'));
        assert!(ui.manifest(&path, template, name, &digest).is_err());
    }
}
