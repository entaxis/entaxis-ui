/// Starter components in a consumer package.
package entaxis-ui-kit-tests;
use entaxis-ui-jsx, entaxis-ui-author, entaxis-ui-kit, entaxis-ui-kit-web;

/// Check reading order, explicit identities and bound values.
fn kit_handbook() -> Bool {
    let v = jsx_project(
        kit_components() + [decl("component:entaxis-ui-kit-tests/Handbook")],
        "Handbook",
        {topic: "A & {B}"},
        {layouts: [], hosts: [], includes: {}},
    );
    let nodes = v.root.children;
    v.code == ""
        && pluck(nodes, "style") == [
            "kit-badge",
            "kit-heading",
            "kit-card",
            "kit-card",
            "kit-text-link",
            "kit-link",
        ]
        && nodes[1].role == "heading"
        && nodes[1].text == "A & {B}"
        && pluck(nodes[2].children, "id") == ["lesson-title", "lesson-text"]
        && nodes[2].children[1].text == nodes[1].text
        && nodes[3].children[0].id == "extra-title"
        && nodes[3].children[0].role == "subheading"
        && nodes[4].href == "#title"
        && nodes[5].href == "index.html"
}

examples kit_handbook {
    case() => true;
}

/// Instances obey page identity and link rules even when the data comes from a dynamic snapshot.
fn kit_invalid() -> Bool {
    let c = kit_components();
    let target = {layouts: [], hosts: [], includes: {}};
    let card = {id: "row", title_id: "same", text_id: "same", title: "Title", children: "Body"};
    let link = {id: "jump", href: "javascript:alert(1)", children: "Jump"};
    jsx_project(c, "InfoCard", card, target).code == "UI001"
        && jsx_project(c, "LinkButton", link, target).code == "UI001"
}

examples kit_invalid {
    case() => true;
}

/// The body of a listing is one text run. Markup and executable bindings are invalid.
fn kit_content_rules() -> Bool {
    let components = {Code: decl("component:entaxis-ui-kit/Code")};
    let target = {layouts: [], hosts: [], includes: {}};
    let tag = {
        kind: "Code",
        attrs: {id: "command", filename: "Terminal", language: "Shell"},
        children: ["entaxis-ui test {project}"],
    };
    jsx_problem(tag, components, target) == ""
        && jsx_problem(put(tag, "children", []), components, target) == "UI001"
        && jsx_problem(put(tag, "children", ["a", "b"]), components, target) == "UI001"
        && jsx_problem(put(tag, "children", [{Text: "body"}]), components, target) == "UI001"
        && jsx_problem(put(tag, "children", ["{run()}"]), components, target) == "UI001"
}

examples kit_content_rules {
    case() => true;
}

/// Exercise both presets and one local change without altering the source theme.
fn kit_styles() -> Bool {
    let day = kit_css(kit_theme());
    let night = kit_css(kit_dark_theme());
    let custom = kit_css(put(put(kit_theme(), "accent", [13, 77, 145]), "radius", 0));
    day.code == "" && night.code == "" && custom.code == ""
        && contains(day.css, "--kit-accent:rgb(0,95,83);")
        && contains(night.css, "--kit-ink:rgb(230,237,243);")
        && contains(custom.css, "--kit-accent:rgb(13,77,145);")
        && contains(custom.css, "--kit-radius:0px")
        && contains(custom.css, "--kit-space:16px")
        && contains(custom.css, ".kit-link:focus-visible")
        && !contains(custom.css, "<")
        && !contains(custom.css, "$")
}

examples kit_styles {
    case() => true;
}

/// A dynamic override that escapes the typed authoring context must still fail closed.
fn kit_rejections() -> Bool {
    let t = kit_theme();
    let bad = [
        put(t, "radius", -1),
        put(t, "space", 65),
        put(t, "space", 0.5),
        put(t, "radius", "1px}</style>"),
        put(t, "accent", [0, 0, "0);color:red"]),
        put(t, "background", [1, 2]),
        put(t, "surface", [256, 1, 2]),
        put(t, "accent", [0, -1, 0]),
        put(t, "other", 2),
    ];
    all(bad, |theme| kit_css(theme) == {code: "UI203", css: ""})
        && all(
            [
                put(t, "accent", t.surface),
                put(t, "ink", t.background),
                put(t, "on_accent", t.accent),
            ],
            |theme| kit_css(theme) == {code: "UI206", css: ""},
        )
}

examples kit_rejections {
    case() => true;
}

/// A denied branch cannot read the hidden hint. A string cannot stand in for a boolean.
fn kit_workspace() -> Bool {
    let c = kit_components() + [decl("component:entaxis-ui-kit-tests/Workspace")];
    let target = {layouts: [], hosts: [], includes: {}};
    let fields = {can_edit: true, title: "{hint} & <title>", hint: "Private instructions"};
    let allowed = jsx_project(c, "Workspace", fields, target);
    let form = allowed.root.children[1].children[0].children[0];
    let denied = jsx_project(
        c,
        "Workspace",
        {can_edit: false, title: "Guest", hint: null},
        target,
    );
    let bad = jsx_project(c, "Workspace", put(fields, "can_edit", "true"), target);
    allowed.code == "" && allowed.root.children[0].children[0].children[0].text == fields.title
        && form.label == fields.title
        && form.children[0].text == fields.hint
        && denied.code == ""
        && denied.root.children[1].children == [
            {
                kind: "Text",
                id: "decision",
                control: "AccessNotice",
                role: "status",
                style: "kit-notice",
                text: "Read only",
            },
        ]
        && bad.code == "UI004"
        && !has(bad, "root")
}

examples kit_workspace {
    case() => true;
}

/// Only checked call-site elements can enter a container. Reject injected nodes from data,
/// duplicate identities, and unsupported hosts in branches the page would never select.
fn kit_container_checks() -> Bool {
    let c = kit_components();
    let t = {layouts: [], hosts: [], includes: {}};
    let text = {Text: {id: "x", children: ["one"]}};
    let page = {name: "Example", args: {}, template: [{Stack: {id: "s", children: [text, text]}}]};
    let body = {
        id: "a",
        allowed: "{false}",
        denied: "No",
        children: [{Host: {id: "x", name: "no"}}],
    };
    let bad = put(page, "template", [{Access: body}]);
    jsx_project(c, "Card", {id: "box", children: [text]}, t).code == "UI004"
        && jsx_project(c + [page], "Example", {}, t).code == "UI001"
        && jsx_project(c + [bad], "Example", {}, t).code == "UI401"
        && jsx_problem(
            {kind: "Card", attrs: {id: "box"}, children: ["{injected}"]},
            {Card: decl("component:entaxis-ui-kit/Card")},
            t,
        )
            == "UI001"
}

examples kit_container_checks {
    case() => true;
}

/// A guarded wrapper has one insertion point. Malformed alternate branches still fail checking.
fn kit_malformed() -> Bool {
    let c = kit_components();
    let t = {layouts: [], hosts: [], includes: {}};
    let gate = decl("component:entaxis-ui-kit/Access");
    let root = gate.template[0];
    let double = put(gate, "template", [put(root, "else", root.then)]);
    let args = {id: "a", allowed: "{false}", denied: "No"};
    let invalid = [
        "not a list",
        [{Column: {id: "x", children: 42}}],
        [{Column: {id: "x"}, Row: {id: "y"}}],
        [{if: "ok", then: "no"}],
        [{each: "items", as: "it", children: null}],
    ];
    jsx_check_component(double, {}, t) == "UI001" && all(
        invalid,
        |kids| {
            let item = {Access: put(args, "children", kids)};
            let page = {name: "Example", args: {}, template: [item]};
            jsx_project(c + [page], "Example", {}, t).code == "UI001"
        },
    )
}

examples kit_malformed {
    case() => true;
}

/// An application composes the kit with local data.
component Handbook(topic: String) {
    <Column id="handbook" role="main">
      <Badge id="status">New</Badge>
      <Heading id="title">{topic}</Heading>
      <InfoCard id="lesson" title_id="lesson-title" text_id="lesson-text" title="Basics">{topic}</InfoCard>
      <InfoCard id="extra" title_id="extra-title" text_id="extra-text" title="More">Further reading</InfoCard>
      <TextLink id="back" href="#title">Back to top</TextLink>
      <LinkButton id="next" href="index.html">Start over</LinkButton>
    </Column>
}

/// Nested wrappers receive only their own attributes. The calling page supplies the field values.
component Workspace(can_edit: Bool, title: String, hint: String) {
    <Tabs id="workspace" label="Workspace">
      <Tab id="summary" label="Summary">
        <Card id="lesson">
          <Subheading id="title">{title}</Subheading>
        </Card>
      </Tab>
      <Tab id="edit" label="Edit">
        <Access id="decision" allowed={can_edit} denied="Read only">
          <Form id="profile" label={title}>
            <TextField id="handle" label="Handle">{hint}</TextField>
            <SubmitButton id="submit">Save</SubmitButton>
          </Form>
        </Access>
      </Tab>
    </Tabs>
}
