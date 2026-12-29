// entaxis-ui-appearance/search.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.


/// Enumerate the same input domains Core uses to explore the proposal operation.
fn theme_domain() -> ThemeDomain {
    decl("system:entaxis-ui-appearance/ThemeSearch").explore.inputs.propose
}

// line 223, system ThemeSearch: #[domain(appearance)]
