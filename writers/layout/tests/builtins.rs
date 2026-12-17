//! The entaxis:systems/1 built-ins the packages call and cir/1 lacks
//! (`parse_number`, `lower`, `round`, `floor`, `ceil`, `sqrt`), against what
//! the pinned Entaxis 0.7.3 release answers for the same arguments
//! (`query ... | select parse_number("...")`), and `sqrt` against the
//! IEEE square root.

use ui_layout::num::{ceil, floor, round, sqrt};
use ui_layout::text::{lower, parse_number, trim};

fn parsed(s: &str) -> Option<f64> {
    let x = parse_number(s);
    if x.present { Some(x.value) } else { None }
}

#[test]
fn parse_number_decimal() {
    assert_eq!(parsed("1e3"), Some(1000.0));
    assert_eq!(parsed(".5"), Some(0.5));
    assert_eq!(parsed("5."), Some(5.0));
    assert_eq!(parsed("+5"), Some(5.0));
    assert_eq!(parsed(" 42 "), Some(42.0));
    assert_eq!(parsed("1.5e-3"), Some(0.0015));
    assert_eq!(parsed("1E3"), Some(1000.0));
    assert_eq!(parsed("-0"), Some(0.0));
    assert_eq!(parsed("007"), Some(7.0));
    assert_eq!(parsed("0.1"), Some(0.1));
    assert_eq!(parsed("  8"), Some(8.0));
    assert_eq!(parsed("-.5"), Some(-0.5));
    assert_eq!(parsed("1e+3"), Some(1000.0));
    assert_eq!(parsed("\t8\n"), Some(8.0));
    assert_eq!(parsed("8\u{A0}"), Some(8.0));
    assert_eq!(parsed("18446744073709551615"), Some(18446744073709551615.0));
}

#[test]
fn parse_number_radix() {
    assert_eq!(parsed("0x1_F"), Some(31.0));
    assert_eq!(parsed("0X1F"), Some(31.0));
    assert_eq!(parsed("0b101"), Some(5.0));
    assert_eq!(parsed("0b1_01"), Some(5.0));
    assert_eq!(parsed("0x_1"), Some(1.0));
    assert_eq!(parsed("0x1_"), Some(1.0));
}

#[test]
fn parse_number_absent() {
    for s in [
        "-0x1F", "1_000", "inf", "nan", "-", "", "0x", "1e400", "8px", "Infinity", "0x1.8", "1__0",
        "_1", "+0x10", "space.sm", "fill",
    ] {
        assert_eq!(parsed(s), None, "parse_number({s:?})");
    }
}

#[test]
#[ignore = "f64 differs from 0.6.x: parse_number(\"9007199254740993\") expected 9007199254740993 got 9007199254740992"]
fn parse_number_integer_beyond_2_53() {
    assert_eq!(
        parse_number("9007199254740993").value as i64,
        9007199254740993
    );
}

#[test]
fn lower_kinds() {
    assert_eq!(lower("Column"), "column");
    assert_eq!(lower("ROW"), "row");
    assert_eq!(lower("Stac\u{212A}"), "stack");
    assert_eq!(lower("scroll"), "scroll");
}

#[test]
fn trim_white_space() {
    assert_eq!(trim("  x  "), "x");
    assert_eq!(trim("\u{3000}a b\u{2009}"), "a b");
    assert_eq!(trim(" \t "), "");
    assert_eq!(trim("é"), "é");
}

#[test]
fn rounding() {
    assert_eq!(round(2.5), 3.0);
    assert_eq!(round(-2.5), -3.0);
    assert_eq!(round(0.49999999999999994), 0.0);
    assert_eq!(round(642.5), 643.0);
    assert_eq!(floor(-0.5), -1.0);
    assert_eq!(floor(-2.5), -3.0);
    assert_eq!(ceil(-0.5), 0.0);
    assert_eq!(ceil(2.1), 3.0);
    assert_eq!(ceil(1.12 * 25.0), 29.0);
}

#[test]
fn square_roots() {
    // 0.6.x answers 1.4142135623730951.
    assert_eq!(sqrt(2.0), std::f64::consts::SQRT_2);
    assert_eq!(sqrt(872.0), 29.5296461204668);
    assert_eq!(sqrt(0.0), 0.0);
}

#[test]
fn sqrt_matches_ieee() {
    for i in 0..200_000_u32 {
        let x = f64::from(i);
        assert_eq!(sqrt(x).to_bits(), x.sqrt().to_bits(), "sqrt({x})");
        let y = x / 7.0 + 0.1;
        assert_eq!(sqrt(y).to_bits(), y.sqrt().to_bits(), "sqrt({y})");
    }
    for x in [1e-300, 3.5e-12, 0.25, 1e10, 123456789.123, 1e300] {
        assert_eq!(sqrt(x).to_bits(), x.sqrt().to_bits(), "sqrt({x})");
    }
}
