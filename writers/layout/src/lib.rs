//! Layout, placement, fitting and graph layout of entaxis-ui, ported one to
//! one from the 0.6.x Entaxis packages `entaxis-ui-layout`,
//! `entaxis-ui-placement`, `entaxis-ui-fitting` and `entaxis-ui-graph`
//! (org decision adr-0040). `README.md` maps every 0.6.x function to its
//! Rust function. The module [`diagram`] goes beyond 0.6.x: the layout of a
//! state machine's graph on the grid of [`graph`], with self-loops and edge
//! labels (entaxis-ui records/console-design.md D121 to D123).
//!
//! The crate is written in the part of Rust that cir-read-rust reads into
//! cir/1 (cir `docs/cir.md` §6.4): `i64` for Int, `f64` for Number, records
//! and enumerations of the crate, `Vec`, `BTreeMap<String, _>`, loops instead
//! of iterator adapters and closures, no `Option`, no `char`, no map lookup
//! and no library call that cir/1 has no node for. So:
//!
//! - An optional value `T?` is a record `Opt<T>` of `present` and `value`,
//!   named as cir/1 §0.7 names it (`OptNum`, `OptStr`, `OptListOfNum`). An
//!   absent value carries the zero of its type.
//! - A map is read by a loop over its entries ([`opt::lookup_num`]).
//! - `floor`, `ceil`, `round`, `sqrt`, `min`, `max` and `abs` of numbers are
//!   functions of [`num`], made of `+ - * /`, comparisons and `as`.
//! - `lower`, `trim` and `parse_number` are functions of [`text`], made of
//!   slices at character boundaries and comparisons of texts.

// Clippy's replacements for these are iterator adapters, ranges and library
// calls that §6.4 refuses.
#![allow(
    clippy::manual_range_contains,
    clippy::needless_range_loop,
    clippy::neg_cmp_op_on_partial_ord,
    clippy::manual_find,
    clippy::manual_contains,
    clippy::manual_clamp,
    clippy::same_item_push,
    clippy::useless_vec
)]

pub mod case;
pub mod decimal;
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
