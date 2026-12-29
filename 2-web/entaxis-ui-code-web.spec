systems 2

/// Code listings for the HTML target. All decoration happens at publication.
package entaxis-ui-code-web;
use html;

/// Each code panel displays literal, escaped text from a checked declaration.
struct CodeToken {
    style: String,
    text: String,
}

/// Color only the copy of the source printed for readers. Projection uses the parsed template.
fn site_tokens(s: String) -> List<CodeToken> {
    let parts = map(
        regex_find_all(
            s,
            "//[^\n]*|\"(\\\\.|[^\"\\\\])*\"|[{][a-zA-Z0-9._]+[}]|</?[A-Za-z][A-Za-z0-9.-]*|--?\
                [a-zA-Z-]+|[a-zA-Z_][a-zA-Z0-9_-]*|[0-9]+|[ \t\n]+|.",
        ),
        |p| p[0],
    );
    map(
        range(len(parts)),
        |i| {
            let v = parts[i];
            let next = default(if(i + 1 < len(parts), parts[i + 1], null), "");
            {
                text: v,
                style: if startswith(v, "//") {
                    "comment"
                } else if startswith(v, "<") && len(v) > 1 {
                    "tag"
                } else if startswith(v, "\"") {
                    "literal"
                } else if startswith(v, "{") && endswith(v, "}") {
                    "binding"
                } else if contains(
                    [
                        "component",
                        "fn",
                        "let",
                        "package",
                        "use",
                        "if",
                        "else",
                        "true",
                        "false",
                        "return",
                        "struct",
                    ],
                    v,
                ) {
                    "keyword"
                } else if v == "entaxis-ui" {
                    "command"
                } else if startswith(v, "--") || next == "=" {
                    "prop"
                } else if matches_regex(v, "^[0-9]+$") {
                    "number"
                } else if next == "(" {
                    "call"
                } else if contains(["String", "Int", "Bool", "Any", "List", "Map"], v) {
                    "type"
                } else {
                    ""
                },
            }
        },
    )
}

examples site_tokens {
    case(
        "<Text>Hello</Text>",
    ) => [
             {style: "tag", text: "<Text"},
             {style: "", text: ">"},
             {style: "", text: "Hello"},
             {style: "tag", text: "</Text"},
             {style: "", text: ">"},
         ];
}

/// A complete tag includes its quoted attribute values, even when they contain '>'.
fn html_tag_tokens(tag: String) -> List<CodeToken> {
    let parts = regex_find_all(
        tag,
        "(</?[A-Za-z][A-Za-z0-9:_.-]*)|([A-Za-z_:][A-Za-z0-9:_.-]*)|(=\\s*)(\"[^\"]*\"|'[^']*'|\
            [^\"'\\s>]+)|\\s+|.",
    );
    flatten(
        map(
            parts,
            |m| if first(slice(m, 3, 4)) != null {
                [{text: m[3], style: ""}, {text: m[4], style: "literal"}]
            } else {
                let style = if first(slice(m, 1, 2)) != null { "tag" } else if first(slice(m, 2, 3)) != null { "prop" } else { "" };
                [{text: m[0], style: style}]
            },
        ),
    )
}

/// Keep text outside tags intact, including escaped markup and incomplete input.
fn html_tokens(source: String) -> List<CodeToken> {
    let parts = regex_find_all(
        source,
        "(<!--(?:[^-]|-[^-])*-->)|(<![Dd][Oo][Cc][Tt][Yy][Pp][Ee][^>]*>)|(</?[A-Za-z][A-Za-z0-9\
            :-]*(?:[^>\"']|\"[^\"]*\"|'[^']*')*>)|[^<]+|<",
    );
    flatten(
        map(
            parts,
            |m| if first(slice(m, 3, 4)) != null {
                html_tag_tokens(m[0])
            } else {
                let style = if first(slice(m, 1, 2)) != null {
                    "comment"
                } else if first(slice(m, 2, 3)) != null {
                    "keyword"
                } else {
                    ""
                };
                [{text: m[0], style: style}]
            },
        ),
    )
}

/// A colon following a complete string marks an object key. Preserve its spacing separately.
fn json_tokens(source: String) -> List<CodeToken> {
    let parts = regex_find_all(
        source,
        "(\"(?:\\\\.|[^\"\\\\])*\")(\\s*:)?|(true|false|null)|(-?(?:0|[1-9][0-9]*)(?:[.][0-9]+)\
            ?(?:[eE][+-]?[0-9]+)?)|[\\s,{}:\\[\\]]+|.",
    );
    flatten(
        map(
            parts,
            |m| if first(slice(m, 2, 3)) != null {
                [{text: m[1], style: "prop"}, {text: m[2], style: ""}]
            } else {
                let style = if first(slice(m, 1, 2)) != null {
                    "literal"
                } else if first(slice(m, 3, 4)) != null {
                    "keyword"
                } else if first(slice(m, 4, 5)) != null {
                    "number"
                } else {
                    ""
                };
                [{text: m[0], style: style}]
            },
        ),
    )
}

/// The browser and the static Code component use the same token classes.
fn code_tokens(source: String, language: String) -> List<CodeToken> {
    let syntax = lower(trim(language));
    if syntax == "html" {
        html_tokens(source)
    } else if syntax == "json" {
        json_tokens(source)
    } else {
        site_tokens(source)
    }
}

examples code_tokens {
    case(
        "<!doctype html><!-- A\nB --><p id='a'>true &amp; 1</p>",
        "HTML",
    ) => [
             {style: "keyword", text: "<!doctype html>"},
             {style: "comment", text: "<!-- A\nB -->"},
             {style: "tag", text: "<p"},
             {style: "", text: " "},
             {style: "prop", text: "id"},
             {style: "", text: "="},
             {style: "literal", text: "'a'"},
             {style: "", text: ">"},
             {style: "", text: "true &amp; 1"},
             {style: "tag", text: "</p"},
             {style: "", text: ">"},
         ];
    case(
        "{\"k\" :[\"x\\\"y\",-6.4E-12,true,null]}",
        "json",
    ) => [
             {style: "", text: "{"},
             {style: "prop", text: "\"k\""},
             {style: "", text: " :"},
             {style: "", text: "["},
             {style: "literal", text: "\"x\\\"y\""},
             {style: "", text: ","},
             {style: "number", text: "-6.4E-12"},
             {style: "", text: ","},
             {style: "keyword", text: "true"},
             {style: "", text: ","},
             {style: "keyword", text: "null"},
             {style: "", text: "]}"},
         ];
}

/// Preserve source including whitespace, special characters, and punctuation.
fn code_round_trip(source: String) -> Bool {
    all(
        ["Entaxis JSX", "HTML", "JSON"],
        |language| join_with(pluck(code_tokens(source, language), "text"), "") == source,
    )
}

examples code_round_trip {
    case("<input type=text disabled title=\"café > ok\"> 3 < 5\n<details") => true;
    case("{\"key\\\"1\" : [0, -0.5, 2e+3, null, false, \"\\\\\", \"雪\"]}\n") => true;
    case("") => true;
    case("/// A & B\n  <Heading id=\"hello\">{name}</Heading>") => true;
    case("entaxis-ui test hello --param n=42") => true;
    case("let x = put(t, \"accent\", [255, 0, 0]); // café") => true;
}

/// The text that the component `CodeView` draws.
fn CodeView(source: String, language: String) -> String {
    "<pre class=\"code\"><code>"
        + join_with(
            map(
                default(code_tokens(source, language), []),
                |token| "<span"
                    + component_attribute("class", token.style)
                    + ">"
                    + component_escaped(token.text)
                    + "</span>",
            ),
            "",
        )
        + "</code></pre>"
}

/// The text that the component `CodeBlock` draws.
fn CodeBlock(id: String, filename: String, language: String, source: String) -> String {
    "<div"
        + component_attribute("id", id)
        + " class=\"code-panel\"><div class=\"code-heading\"><span class=\"code-file\">"
        + component_escaped(filename)
        + "</span><span class=\"code-lang\">"
        + component_escaped(language)
        + "</span></div>"
        + CodeView(source, language)
        + "</div>"
}

/// The text a value has in a drawing: none for null, the items of a list joined, else its JSON.
fn component_text(value: Any) -> String {
    if value == null {
        ""
    } else if type_of(value) == "string" {
        str(value)
    } else if type_of(value) == "list" {
        join_with(
            map(
                value,
                |item| if item == null {
                    ""
                } else if type_of(item) == "string" {
                    str(item)
                } else {
                    to_json(item)
                },
            ),
            ", ",
        )
    } else {
        to_json(value)
    }
}

/// The text of a value with the characters of the markup as references.
fn component_escaped(value: Any) -> String {
    replace(replace(html(component_text(value)), "\"", "&quot;"), "'", "&#39;")
}

/// An attribute with the text of a value; none for null.
fn component_attribute(name: String, value: Any) -> String {
    if value == null { "" } else { " " + name + "=\"" + component_escaped(value) + "\"" }
}
