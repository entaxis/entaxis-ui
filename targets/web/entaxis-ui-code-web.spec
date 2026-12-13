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
            let next = default(parts[i + 1], "");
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

/// Preserve source including whitespace, special characters, and punctuation.
fn code_round_trip(source: String) -> Bool {
    join_with(pluck(site_tokens(source), "text"), "") == source
}

examples code_round_trip {
    case("/// A & B\n  <Heading id=\"hello\">{name}</Heading>") => true;
    case("entaxis-ui test hello --param n=42") => true;
    case("let x = put(t, \"accent\", [255, 0, 0]); // café") => true;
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

/// The displayed source round trips to the loaded declaration.
component CodeView(source: String) {
    <pre class="code">
      <code>
        <Each of={site_tokens(source)} as="token">
          <span class={token.style}>{token.text}</span>
        </Each>
      </code>
    </pre>
}

/// A labeled listing. The same renderer handles terminal commands and Entaxis source.
component CodeBlock(id: String, filename: String, language: String, source: String) {
    <div id={id} class="code-panel">
      <div class="code-heading">
        <span class="code-file">{filename}</span>
        <span class="code-lang">{language}</span>
      </div>
      <CodeView source={source} />
    </div>
}

/// Preformatted source code.
element pre {
    extends: "global";
}
