//! THIRD-PARTY-NOTICES lists each crate that the released program links, as Cargo names it.

use std::collections::BTreeSet;
use std::process::Command;

#[test]
fn the_notices_list_the_linked_crates() {
    let out = Command::new(env!("CARGO"))
        .args(["tree", "--locked", "--offline", "--package", "spec-ui"])
        .args(["--edges", "normal", "--target", "x86_64-unknown-linux-musl"])
        .args(["--prefix", "none", "--format", "{p}|{l}|{r}"])
        .current_dir(env!("CARGO_MANIFEST_DIR"))
        .output()
        .expect("cargo tree runs");
    assert!(out.status.success(), "{out:?}");
    let tree = String::from_utf8(out.stdout).expect("a tree in UTF-8");
    let mut linked = BTreeSet::new();
    for row in tree.lines().map(|row| row.trim_end_matches(" (*)")) {
        let [package, licence, home] = row.split('|').collect::<Vec<_>>()[..] else {
            panic!("{row}");
        };
        let package = package.trim_end_matches(" (proc-macro)");
        // A crate of Entaxis has a path or a repository behind its version.
        if let [name, version] = package.split(' ').collect::<Vec<_>>()[..] {
            let version = version.trim_start_matches('v');
            let home = home.trim_end_matches(".git");
            linked.insert(format!("{name} {version}: {licence}, {home}"));
        }
    }
    let listed = include_str!("../../../THIRD-PARTY-NOTICES")
        .lines()
        .skip_while(|line| !line.starts_with("3. The crates linked"))
        .take_while(|line| !line.starts_with("Text ") && !line.starts_with("4. "))
        .filter_map(|line| line.strip_prefix("   - "))
        .map(str::to_owned)
        .collect();
    assert_eq!(linked, listed);
}
