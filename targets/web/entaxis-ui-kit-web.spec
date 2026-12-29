systems 2

/// A web stylesheet for the portable starter components.
package entaxis-ui-kit-web;
use entaxis-ui-kit;

/// An invalid theme has no stylesheet.
struct KitStylesheet {
    code: String,
    css: String,
}

/// Classes are fixed. Only checked RGB channels and pixel counts cross into CSS.
fn kit_css(theme: entaxis-ui-kit::KitTheme) -> KitStylesheet {
    let p = kit_palette(theme);
    if p.code != "" {
        {code: p.code, css: ""}
    } else {
        let css = fold(
            entries(p.tokens),
            kit_rules(),
            |sheet, e| {
                let value = if e.value.kind == "color" {
                    join_with(map(e.value.rgb, |channel| str(channel)), ",")
                } else {
                    str(e.value.value)
                };
                replace(sheet, "$" + e.key + "$", value)
            },
        );
        {code: "", css: css}
    }
}

/// Placeholders are only numeric values. Neither property names nor selectors come from the theme.
fn kit_rules() -> String {
    ":root {\n  --kit-background:rgb($background$); --kit-surface:rgb($surface$); \
        --kit-ink:rgb($ink$);\n  --kit-accent:rgb($accent$); --kit-on-accent:rgb($on_accent$);\
        \n  --kit-radius:$radius$px; --kit-space:$space$px;\n}\nbody {\n  margin:0; \
        color:var(--kit-ink); background:var(--kit-background);\n  font:1rem/1.55 \
        system-ui,sans-serif; \
        overflow-wrap:anywhere;\n}\n.kit-heading,.kit-subheading,.kit-paragraph,.kit-badge { \
        margin:0 }\n.kit-heading,.kit-subheading { line-height:1.15; text-wrap:balance \
        }\n.kit-heading { font-size:clamp(2rem,4vw,3rem); letter-spacing:-.03em \
        }\n.kit-subheading { font-size:1.375rem; letter-spacing:-.015em }\n.Column.kit-card {\
        \n  box-sizing:border-box; max-inline-size:100%; gap:calc(var(--kit-space) / 2);\n  bac\
        kground:var(--kit-surface); padding:var(--kit-space); border-radius:var(--kit-radius);\
        \n  border-inline-start:.25rem solid var(--kit-accent);\n}\n.kit-badge,.kit-link {\n  b\
        ox-sizing:border-box; inline-size:fit-content; max-inline-size:100%; font-weight:650;\
        \n  border-radius:var(--kit-radius);\n}\n.kit-badge {\n  color:var(--kit-accent); \
        font-size:.875rem; border:1px solid currentColor; padding:.125em .625em;\n}\n.kit-link \
        {\n  display:inline-flex; align-items:center; justify-content:center;\n  min-block-size\
        :44px; min-inline-size:44px; padding:.5em 1em;\n  color:var(--kit-on-accent); \
        background:var(--kit-accent); text-decoration:none;\n}\na,.kit-text-link { \
        color:var(--kit-accent); text-decoration:underline; text-underline-offset:.2em \
        }\n.kit-link:hover,.kit-text-link:hover { text-decoration:underline .15em \
        }\n.kit-link:focus-visible,.kit-text-link:focus-visible { outline:3px solid \
        var(--kit-accent); outline-offset:3px }\n.kit-collection {\n  display:grid; \
        grid-template-columns:repeat(auto-fit,minmax(min(100%,17rem),1fr)); inline-size:100%; \
        list-style:none; margin:0; padding:0; row-gap:var(--kit-space); \
        column-gap:var(--kit-space);\n}\n.kit-collection>li { min-inline-size:0 \
        }\n.kit-collection .kit-card { row-gap:var(--kit-space) }\n.kit-collection .kit-notice { \
        font-weight:550; color:var(--kit-accent) }\n.kit-dialog { color:var(--kit-ink); \
        background:var(--kit-surface); border:0; box-sizing:border-box; \
        inline-size:min(24rem,100% - 2rem); padding:0; border-radius:var(--kit-radius); \
        box-shadow:0 12px 64px #0002 }\n.kit-dialog::backdrop { background:#081d2b66 \
        }\n.kit-dialog .kit-form { padding:clamp(1rem,5vw,2rem) }\n.kit-dialog .kit-inline { \
        align-self:stretch; justify-content:flex-end }\n.kit-choice { font:inherit; \
        color:var(--kit-ink); background:var(--kit-surface); inline-size:100%; \
        min-block-size:44px; padding:.45rem; border:1px solid var(--kit-accent); \
        border-radius:var(--kit-radius) }\n.kit-dialog :focus-visible { outline:3px solid \
        var(--kit-accent); outline-offset:3px }"
}
