//! Layout, placement, fitting and graph layout of entaxis-ui, ported one to
//! one from the 0.6.x Entaxis packages `entaxis-ui-layout`,
//! `entaxis-ui-placement`, `entaxis-ui-fitting` and `entaxis-ui-graph`
//! (org decision adr-0040). `README.md` maps every 0.6.x function to its
//! Rust function. The module [`diagram`] goes beyond 0.6.x: the layout of a
//! state machine's graph on the grid of [`graph`], with self-loops and edge
//! labels (entaxis-ui records/console-design.md D121 to D123).
//!
//! The crate is written in the part of Rust that cir-read-rust reads into
//! cir/1 (cir `docs/cir.md` §6.4): `i64` for Int, `f64` for Number, structs of
//! the crate, `Option`, `Vec`, `BTreeMap<String, _>`, `char`, and the
//! iterator adapters, closures and methods of the standard library §6.4
//! names. What it does not read yet shows here in four places:
//!
//! - A map is read by a loop over its entries ([`opt::lookup_num`]): `get`
//!   and an index by key are refused.
//! - `lower` has its own tables ([`case`]): `to_lowercase` is refused.
//! - `?` and `let ... else` are refused, so an absent value returns through a
//!   `match`.
//! - A result that is a value or an error is a `Checked` record, whose
//!   `error` is empty beside a value: `match` reads no `Result`.

// Clippy's replacements for these are what §6.4 refuses: `(a..=b).contains`,
// `contains` of a list, `unwrap_or_default`, `?` and an `if let` joined by `&&`.
#![allow(
    clippy::collapsible_if,
    clippy::manual_range_contains,
    clippy::needless_range_loop,
    clippy::neg_cmp_op_on_partial_ord,
    clippy::unwrap_or_default,
    clippy::question_mark,
    clippy::manual_clamp,
    clippy::useless_vec
)]

pub mod case;
pub mod diagram;
pub mod engine;
pub mod fitting;
pub mod graph;
pub mod int;
pub mod layout;
pub mod num;
pub mod opt;
pub mod page;
pub mod placement;
pub mod text;
