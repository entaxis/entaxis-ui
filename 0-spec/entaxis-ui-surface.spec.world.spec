// entaxis-ui-surface.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui-surface;

/// Project the finite policy once for targets that operate without an interpreter.
fn panel_transitions() -> Map<String, Map<String, PanelChange>> {
    let modes: List<PanelMode> = decl("type:entaxis-ui-surface/PanelMode").enum;
    let events: List<PanelEvent> = decl("type:entaxis-ui-surface/PanelEvent").enum;
    from_entries(map(modes, |m| [m, from_entries(map(events, |e| [e, panel_change(m, e)]))]))
}

/// Targets choose the first available control in the same pager.
fn pager_policy() -> Map<String, List<PagerControl>> {
    let parts: List<PagerControl> = decl("type:entaxis-ui-surface/PagerControl").enum;
    from_entries(map(parts, |part| [part, pager_focus(part)]))
}

/// Derive each table from the same enum used for model exploration.
fn disclosure_policy() -> DisclosurePolicy {
    let modes: List<PanelMode> = decl("type:entaxis-ui-surface/PanelMode").enum;
    let events: List<PanelEvent> = decl("type:entaxis-ui-surface/PanelEvent").enum;
    let focus: List<PanelFocus> = decl("type:entaxis-ui-surface/PanelFocus").enum;
    let keys: List<MenuKey> = decl("type:entaxis-ui-surface/MenuKey").enum;
    let parts: List<RowPart> = decl("type:entaxis-ui-surface/RowPart").enum;
    {
        compact_max_width: 600,
        compact: filter_layout(true),
        wide: filter_layout(false),
        menu: from_entries(map(parts, |p| [p, row_in_menu(p)])),
        edge: from_entries(map(keys, |k| [k, menu_move(k, true)])),
        inside: from_entries(map(keys, |k| [k, menu_move(k, false)])),
        changes: from_entries(
            map(
                modes,
                |m| [
                    m,
                    from_entries(
                        map(
                            events,
                            |e| [e, from_entries(map(focus, |f| [f, disclosure_change(m, e, f)]))],
                        ),
                    ),
                ],
            ),
        ),
    }
}
