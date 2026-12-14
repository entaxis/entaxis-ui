/// Expected HTML belongs to the independent checks, outside the renderer.
package ui-markup-checks;
use entaxis-ui-document, entaxis-ui-sheet;

/// Check that field descriptions, choice labels and messages stay text after rendering.
fn form_escaping() -> Bool {
    let choice = {
        kind: "Text",
        id: "offers",
        role: "checkbox",
        control: "Checkbox",
        style: "kit-checkbox",
        text: "A & B",
    };
    let field = {
        kind: "Text",
        id: "name",
        role: "field",
        control: "TextField",
        style: "kit-field",
        label: "Display name",
        text: "Start <here>.",
    };
    let notice = {
        kind: "Text",
        id: "status",
        role: "status",
        control: "AccessNotice",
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

/// Accept the project's styles once, at the end of the cascade on every page.
fn sheet_links() -> Bool {
    let page = "<head></head><body class=\"page\"></body>";
    let script = "<script>const text = \"<body>\"</script></body>";
    let nested = "a/b/index.html";
    let files = styled_pages({"a/b/index.html": page, "other.txt": "untouched"});
    files == {
        "a/b/index.html": "<head><link rel=\"stylesheet\" \
            href=\"../../entaxis.ui.css\"></head><body data-entaxis-page=\"a/b/index.html\" \
            class=\"page\"></body>",
    }
        && contains(styled_page("a\"&.html", page), "data-entaxis-page=\"a&quot;&amp;.html\"")
        && endswith(styled_page(nested, "<head></head><body>" + script), ">" + script)
        && styled_pages({"index.html": page, "entaxis.ui.css": ""}) == null
        && styled_pages({"index.html": "<head>"}) == null
        && styled_page(nested, files[nested]) == ""
        && styled_page(nested, "<head></head><body data-entaxis-page=\"x\"></body>") == ""
        && styled_page(nested, "<head><head></head><body></body>") == ""
}

examples sheet_links {
    case() => true;
}
