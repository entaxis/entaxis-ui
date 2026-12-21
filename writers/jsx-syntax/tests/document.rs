use jsx_syntax::{
    document::{self, AttributeKind, Body, Item, Value},
    parse,
};

#[test]
fn the_document_keeps_all_siblings_and_the_original_field_range() {
    let fields = "package: sample\r\nsummary: A page\r\nlet:\r\n  size: 2\r\n";
    let input =
        format!("---\r\n{fields}---\r\n<first/>{{x}}<second key={{let.size}}>λ</second>\r\n");
    let document = document::component(&input).unwrap();
    assert_eq!(document.fields.text(&input), fields);
    let [
        Item::Node(a),
        Item::Expr { inner, .. },
        Item::Node(b),
        Item::Text { span },
    ] = document.items.as_slice()
    else {
        panic!("{document:?}")
    };
    assert_eq!(a.span.text(&input), "<first/>");
    assert_eq!(inner.text(&input), "x");
    assert_eq!(span.text(&input), "\r\n");
    let AttributeKind::Named {
        name,
        value: Value::Expr { inner },
        ..
    } = &b.attrs[0].kind
    else {
        panic!()
    };
    assert_eq!(name, "key");
    assert_eq!(inner.text(&input), "let.size");
    let Body::Content { items, .. } = &b.body else {
        panic!()
    };
    assert!(matches!(items.as_slice(),[Item::Text{span}] if span.text(&input)=="λ"));
    let rendering = parse(&input);
    assert!(rendering.component.is_none());
    assert!(!rendering.refusals.is_empty());
}

#[test]
fn a_template_without_fields_uses_the_same_syntax_and_depth_limit() {
    let src = " {a}<!--note--><b><c/></b>";
    assert_eq!(document::template(src).unwrap().len(), 4);
    assert!(document::component(src).is_err());
    assert!(document::component("---\nx: y\n<open/>").is_err());
    for src in [
        "<x></y>",
        "<a/><broken>",
        "{unterminated",
        "</b>",
        "<a>bad }</a>",
    ] {
        assert!(document::template(src).is_err(), "{src}");
    }
    let deep = format!("{}{}", "<t>".repeat(202), "</t>".repeat(202));
    assert!(document::template(&deep).is_err());
}
