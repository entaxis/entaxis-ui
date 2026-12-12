/// Static web profile. Strings enter only escaped text and attribute positions.
package entaxis-ui-web;
use entaxis-ui, html;

/// Keep the tutorial's existing typography and inspection hooks.
fn eui_card_class(role: String) -> String {
    {label: "card-no", title: "card-title", body: "card-lead", secondary: "card-meta"}[role]
}

/// Bind the portable column to the tutorial's theme. Keep spacing on the parent.
fn eui_chapter_style() -> String {
    let layout = eui_node(eui_chapter_definition(), "body").layout;
    let space = {"space.sm": ".55rem", "space.lg": "1.35rem 1.35rem 1.2rem"};
    ".card[data-eui=chapter]{display:flex;flex-direction:column;box-sizing:border-box;min-inlin\
        e-size:0;inline-size:100%;gap:"
        + space[layout.gap]
        + ";padding:"
        + space[layout.padding]
        + ";overflow:visible;overflow-wrap:anywhere;}"
        + ".card[data-eui=chapter]::after{inset-inline-start:0;inset-inline-end:auto;}"
        + ".card[data-eui=chapter]:focus-visible{outline:2px solid \
            var(--accent-text);outline-offset:2px;}"
        + "@media(prefers-reduced-motion:reduce){.card[data-eui=chapter],.card[data-eui=chapter\
            ]::after{transition:none;transform:none;}}"
}

/// The containing list owns its li. The column shares the anchor's layout box.
component PortableChapter(tree: entaxis-ui::ChapterView) {
    <If test={tree.available}>
      <a class="card" href={tree.href} aria-label={tree.name} data-eui="chapter">
        <Each of={tree.content} as="r">
          <span class={eui_card_class(r.role)}>{r.text}</span>
        </Each>
      </a>
    </If>
}
