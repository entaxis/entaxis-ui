// entaxis-ui-kit/layout.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.


/// A vertical stack of checked children in reading order.
component Stack(id: String, children: html) {
    <Column id={id} role="group" variant="kit-stack">{children}</Column>
}

/// Related actions or labels wrap together on compact screens.
component Inline(id: String, children: html) {
    <Row id={id} role="group" variant="kit-inline">{children}</Row>
}

/// A responsive group of equal-width items.
component Tiles(id: String, children: html) {
    <Grid id={id} role="group" variant="kit-tiles">{children}</Grid>
}

/// A themed surface for any combination of checked elements.
component Card(id: String, children: html) {
    <Column id={id} role="group" variant="kit-card">{children}</Column>
}

/// One labelled choice group. Its direct children are Tab components.
component Tabs(id: String, label: String, children: html) {
    <Column id={id} role="group" control="Tabs" variant="kit-tabs" label={label}>{children}</Column>
}

/// The label selects a single panel. The first panel starts selected.
component Tab(id: String, label: String, children: html) {
    <Column id={id} role="group" control="Tab" variant="kit-tab" label={label}>{children}</Column>
}

/// Project a region from a public decision. The service still authorizes each operation.
component Access(id: String, allowed: Bool, denied: String, children: html) {
    <If test={allowed}>
      <Column id={id} role="group" variant="kit-access">{children}</Column>
      <Else>
        <AccessNotice id={id}>{denied}</AccessNotice>
      </Else>
    </If>
}

/// Each child is one entry in reading order. An empty collection remains addressable.
component Collection(id: String, label: String, children: html) {
    <Column id={id} role="collection" control="Collection" variant="kit-collection" label={label}>{children}</Column>
}
