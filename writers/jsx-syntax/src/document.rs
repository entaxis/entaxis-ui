//! Source structure for tools that inspect components. This reads JSX
//! before the checks in [`crate::parse`]. A well-formed document can still
//! use elements, bindings, or header fields that no writer can render.
//! All spans are byte ranges in the original input.

pub use crate::markup::{
    RawAttr as Attribute, RawAttrKind as AttributeKind, RawBody as Body, RawItem as Item,
    RawNode as Node, RawValue as Value,
};
use crate::{
    Refusal, Span, header,
    markup::{Markup, syntax},
};

#[derive(Debug)]
pub struct Document {
    /// The field block excluding its two delimiter lines.
    pub fields: Span,
    /// The template in source order, including comments and whitespace.
    pub items: Vec<Item>,
}

fn check_length(src: &str) -> Result<(), Refusal> {
    u32::try_from(src.len())
        .map(|_| ())
        .map_err(|_| syntax(0, 0, "the file is longer than 4 GiB"))
}

/// Read a standalone component. Field interpretation belongs to the
/// reader of the component's declared language.
pub fn component(src: &str) -> Result<Document, Refusal> {
    check_length(src)?;
    let (fields, start) = header::sections(src)?;
    Ok(Document {
        fields,
        items: Markup::new(src).siblings(start)?,
    })
}

/// Read markup embedded in an existing declaration, with no field block.
pub fn template(src: &str) -> Result<Vec<Item>, Refusal> {
    check_length(src)?;
    Markup::new(src).siblings(0)
}
