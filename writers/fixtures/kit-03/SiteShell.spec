spec 0.3

package ui::kit;

use ui;

// The frame of a page of a site, a PageHeader over the whole width that holds the Brand, a PageNav of TextLinks, the one to the page itself underlined, and what stands at its end; then the PageMain and the PageFooter in a centered column. Its panels rule off their PanelHeader and their PanelFooter.
Component kitSiteShell {
    symbol: "SiteShell";
    parameters: [kitSiteShell_p_id];
    slots: [kitSiteShell_s_children];
    body: kitSiteShell_n0;
}

Parameter kitSiteShell_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitSiteShell_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitSiteShell_n0 {
    form: ui::BodyForm.Element;
    element: kitSiteShell_n0_el;
}

Element kitSiteShell_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitSiteShell_n0_id;
    appearance: kitSiteShell_n0_app;
    semantics: kitSiteShell_n0_sem;
    children: [kitSiteShell_n1];
}

Binding kitSiteShell_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitSiteShell_n0_app {
    variant: kitSiteShell_n0_variant;
}

TextRuns kitSiteShell_n0_variant {
    runs: [kitSiteShell_n0_variant_r0];
}

Run kitSiteShell_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-site";
}

Semantics kitSiteShell_n0_sem {
    role: ui::Role.Group;
}

Body kitSiteShell_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitSiteShell_n1_slot;
}

SlotRef kitSiteShell_n1_slot {
    name: "children";
}
