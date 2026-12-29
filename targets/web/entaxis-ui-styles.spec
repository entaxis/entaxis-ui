systems 2

/// Existing stylesheet emitters shared by static pages and the Studio web view.
package entaxis-ui-styles;

/// The same layout rules apply to a published document and a gallery specimen.
fn document_groups() -> String {
    "\n.Column,.Row,.Grid{display:flex;gap:var(--kit-space);align-items:flex-start;max-width:10\
        0%}\n.Column{flex-direction:column}.Row{flex-wrap:wrap}.Grid{display:grid;width:100%;gr\
        id-template-columns:repeat(auto-fit,minmax(min(14rem,100%),1fr))}\n"
}

/// Only validated theme tokens can change this stylesheet.
fn document_layout() -> String {
    code_styles() + tab_styles() + form_styles() + document_groups()
        + "\nmain{max-width:60rem;margin:auto;padding:clamp(1rem,5vw,4rem);overflow-wrap:anywhe\
            re}\n"
}

/// The page can tune fields and actions together. Their tap targets stay at least 44 px tall.
fn form_control_height(height: Int) -> String {
    "\n.kit-field input,.kit-submit,.kit-action{min-block-size:" + str(max(44, min(64, height)))
        + "px}\n"
}

/// Form controls use the page palette and stay inside their container on narrow screens.
fn form_styles() -> String {
    "\n.kit-form,.kit-field,.kit-submit,.kit-action,.kit-checkbox,.kit-field \
        input{box-sizing:border-box;min-inline-size:0;max-inline-size:100%;font:inherit;color:i\
        nherit;overflow-wrap:anywhere}\n.kit-form{display:flex;flex-direction:column;align-item\
        s:flex-start;inline-size:min(100%,32rem);gap:var(--kit-space);padding:var(--kit-space);\
        border-radius:var(--kit-radius);background:var(--kit-surface)}\n.kit-field{display:grid\
        ;gap:.45rem;inline-size:100%}\n.kit-field \
        label,.kit-submit,.kit-action{font-weight:600}\n.kit-field \
        p,.kit-notice{margin:0}\n.kit-field \
        input,.kit-submit,.kit-action{min-block-size:44px;padding:.65rem .95rem;border:1px solid \
        var(--kit-accent);border-radius:var(--kit-radius);background:var(--kit-surface)}\n.kit-\
        field \
        input{inline-size:100%;font-size:max(1rem,16px)}\n.kit-submit,.kit-action{min-inline-si\
        ze:44px;cursor:pointer}\n.kit-submit{background:var(--kit-accent);color:var(--kit-on-ac\
        cent)}\n.kit-action{color:var(--kit-accent)}\n.kit-checkbox{display:inline-flex;align-i\
        tems:center;gap:.65rem;min-block-size:44px}\n.kit-checkbox \
        input{flex:none;inline-size:1.35rem;block-size:1.35rem;margin:0;accent-color:var(--kit-\
        accent)}\n.kit-field \
        input:disabled,.kit-submit:disabled,.kit-action:disabled,.kit-checkbox \
        input:disabled{cursor:not-allowed;opacity:.72}\n.kit-field \
        input:focus-visible,.kit-submit:focus-visible,.kit-action:focus-visible,.kit-checkbox \
        input:focus-visible{outline:3px solid var(--kit-accent);outline-offset:3px}\n"
}

/// Keep all labels above the selected panel, even when the row wraps.
fn tab_styles() -> String {
    "\n.kit-tabs { display:flex; flex-wrap:wrap; width:100%; min-width:0; border:0; margin:0; \
        padding:0; box-sizing:border-box; align-items:stretch; overflow-wrap:anywhere \
        }\n.kit-tabs>legend,.kit-tabs>input { position:absolute; width:1px; height:1px; \
        margin:0; padding:0; overflow:hidden; clip-path:inset(50%); white-space:nowrap \
        }\n.kit-tabs>label { order:1; display:grid; place-items:center; box-sizing:border-box; \
        max-width:100%; min-height:44px; min-width:44px; padding:.5rem .75rem; cursor:pointer; \
        font-weight:600; border-block:3px solid transparent }\n.kit-tabs>input:checked+label { \
        border-bottom-color:currentColor; color:var(--kit-accent) }\n.kit-tabs>label:hover { \
        color:var(--kit-accent) }\n.kit-tabs>input:focus-visible+label { outline:2px solid \
        currentColor; outline-offset:-4px }\n.kit-tabs>.kit-panel { display:none; order:2; \
        flex:1 0 100%; min-width:0; padding-top:var(--kit-space); border-top:1px solid \
        var(--kit-accent) }\n.kit-tabs>input:checked+label+.kit-panel { display:flex; \
        flex-direction:column; gap:var(--kit-space); align-items:flex-start }\n"
}

/// Shared syntax colors and panel layout. The source remains selectable with scripting disabled.
fn code_styles() -> String {
    ".code-panel {\n  background:#102730; color:#e9f2f4; border-radius:.85rem;\n  overflow:hidd\
        en; width:100%; min-width:0; max-width:100%;\n  font: .9rem/1.65 \
        \"SFMono-Regular\",Consolas,\"Liberation Mono\",monospace;\n}\n.code-heading {\n  displ\
        ay:flex; align-items:center; justify-content:space-between;\n  flex-wrap:wrap; gap:.3rem \
        1rem; padding:.78rem 1.25rem;\n  border-bottom:1px solid #33515b; \
        background:#152f39;\n}\n.code-file { color:#d5eaec; font-size:.84rem; \
        overflow-wrap:anywhere }\n.code-file::before { content:\"\"; display:inline-block; \
        width:.48rem; height:.48rem; background:#6ce3c3; border-radius:50%; margin-right:.6rem \
        }\n.code-lang { color:#9cc2c9; font-size:.72rem; text-transform:uppercase; \
        letter-spacing:.075em }\n.code-panel .code { color:inherit; font:inherit; \
        padding:1.24rem; margin:0; white-space:pre-wrap; overflow-wrap:anywhere }\n.code-panel \
        code { font:inherit }\n.code .tag,.code .command { color:#70ebc7 }\n.code .literal { \
        color:#ffd1a2 }\n.code .binding,.code .call { color:#9edbff }\n.code .keyword { \
        color:#dbb8ff }\n.code .type,.code .prop { color:#bbccff }\n.code .comment { \
        color:#9dbfc6; font-style:italic }\n.code .number { color:#ffbbcc }\n@media \
        (max-width:30rem) {\n  .code-panel .code { padding:1rem; font-size:.82rem }\n  .code-he\
        ading { padding:.65rem 1rem }\n}\n"
}
