/// Optional project colors.
package app-theme;
use entaxis-ui-kit;

/// Set the accent and inherit the other tokens.
fn page_theme() -> entaxis-ui-kit::KitTheme {
    put(kit_theme(), "accent", [13, 77, 145])
}
