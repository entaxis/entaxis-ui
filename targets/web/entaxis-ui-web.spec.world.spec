// web/entaxis-ui-web.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui-web;
use entaxis-ui, html;

/// The list owns its li. Only the title is inside the anchor so its visible and accessible names
/// agree.
component PortableChapter(tree: entaxis-ui::ChapterView) {
    <If test={eui_valid_chapter(tree)}>
      <div class="eui-card" data-eui="chapter">
        <Each of={tree.content} as="r">
          <If test={r.role == "title"}>
            <a class="card" href={tree.href} aria-label={tree.name}>
              <span class="card-title">{r.text}</span>
            </a>
            <Else>
              <span class={eui_card_class(r.role)}>{r.text}</span>
            </Else>
          </If>
        </Each>
      </div>
    </If>
}
