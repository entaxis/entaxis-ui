/// Expected HTML belongs to the independent checks, outside the renderer.
package ui-markup-checks;
use entaxis-ui-document;

/// Check that field descriptions, choice labels and messages stay text after rendering.
fn form_escaping() -> Bool {
    let choice = {
        kind: "Text",
        id: "offers",
        role: "checkbox",
        style: "kit-checkbox",
        text: "A & B",
    };
    let field = {
        kind: "Text",
        id: "name",
        role: "field",
        style: "kit-field",
        label: "Display name",
        text: "Start <here>.",
    };
    let notice = {
        kind: "Text",
        id: "status",
        role: "status",
        style: "kit-notice",
        text: "<guest>",
    };
    valid_form_controls([choice, field, notice])
        && FormControl(choice)
            == "<label class=\"kit-checkbox\" for=\"offers\"><input id=\"offers\" \
                type=\"checkbox\" disabled>A &amp; B</label>"
        && FormControl(field)
            == "<div class=\"kit-field\"><label for=\"name\">Display name</label><input \
                id=\"name\" type=\"text\" aria-describedby=\"name-hint\" required disabled><p \
                id=\"name-hint\">Start &lt;here&gt;.</p></div>"
        && FormControl(notice)
            == "<p id=\"status\" role=\"status\" class=\"kit-notice\">&lt;guest&gt;</p>"
}

examples form_escaping {
    case() => true;
}
