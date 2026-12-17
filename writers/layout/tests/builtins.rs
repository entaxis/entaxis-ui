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
fn parse_number_integer_beyond_2_53() {
    let p = parse_number("9007199254740993");
    assert!(p.present && p.integer);
    assert_eq!(p.int_value, 9007199254740993);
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
    assert_eq!(sqrt(2.0).value, std::f64::consts::SQRT_2);
    assert_eq!(sqrt(872.0).value, 29.5296461204668);
    assert_eq!(sqrt(0.0).value, 0.0);
}

#[test]
fn sqrt_matches_ieee() {
    for i in 0..200_000_u32 {
        let x = f64::from(i);
        assert_eq!(sqrt(x).value.to_bits(), x.sqrt().to_bits(), "sqrt({x})");
        let y = x / 7.0 + 0.1;
        assert_eq!(sqrt(y).value.to_bits(), y.sqrt().to_bits(), "sqrt({y})");
    }
    for x in [1e-300, 3.5e-12, 0.25, 1e10, 123456789.123, 1e300] {
        assert_eq!(sqrt(x).value.to_bits(), x.sqrt().to_bits(), "sqrt({x})");
    }
}

fn exact(s: &str) -> Option<i64> {
    let p = parse_number(s);
    if p.present && p.integer {
        Some(p.int_value)
    } else {
        None
    }
}

/// Digits alone are an Int within 64 bits; beyond, a binary64 number. A `0x`
/// or `0b` literal beyond 2^63 - 1 is no number.
#[test]
fn parse_number_integers() {
    assert_eq!(exact("9223372036854775807"), Some(9223372036854775807));
    assert_eq!(exact("9223372036854775808"), None);
    assert_eq!(parsed("9223372036854775808"), Some(9.223372036854776e18));
    assert_eq!(exact("-9223372036854775808"), Some(i64::MIN));
    assert_eq!(exact("-9223372036854775809"), None);
    assert_eq!(parsed("-9223372036854775809"), Some(-9.223372036854776e18));
    assert_eq!(exact("0x7FFFFFFFFFFFFFFF"), Some(9223372036854775807));
    assert_eq!(parsed("0x8000000000000000"), None);
    assert_eq!(parsed("0xFFFFFFFFFFFFFFFF"), None);
    assert_eq!(parsed("0x10000000000000000"), None);
    assert_eq!(exact("0x20000000000001"), Some(9007199254740993));
    let ones = "1".repeat(63);
    assert_eq!(exact(&format!("0b{ones}")), Some(9223372036854775807));
    assert_eq!(parsed(&format!("0b1{ones}")), None);
    assert_eq!(parsed("-0b1"), None);
    assert_eq!(parsed("0x_"), None);
    assert_eq!(exact("0x__1__"), Some(1));
    assert_eq!(exact("0B101"), Some(5));
    assert_eq!(exact("+9007199254740993"), Some(9007199254740993));
    assert_eq!(exact("-9007199254740993"), Some(-9007199254740993));
    assert_eq!(exact("-0"), Some(0));
    assert_eq!(exact("1.0"), None);
    assert_eq!(parsed("1.0"), Some(1.0));
    assert_eq!(exact("1e2"), None);
    assert_eq!(parsed("1e2"), Some(100.0));
    assert_eq!(parsed("9007199254740993.0"), Some(9007199254740992.0));
}

/// Decimals are the nearest binary64 number, ties to even, absent beyond its
/// range.
#[test]
fn parse_number_nearest() {
    let cases: [(&str, Option<f64>); 24] = [
        ("2.2250738585072011e-308", Some(2.225073858507201e-308)),
        ("2.2250738585072014e-308", Some(2.2250738585072014e-308)),
        ("4.9e-324", Some(5e-324)),
        ("2.4703282292062327e-324", Some(0.0)),
        ("2.4703282292062328e-324", Some(5e-324)),
        ("1e-400", Some(0.0)),
        ("1.7976931348623157e308", Some(1.7976931348623157e308)),
        ("1.7976931348623158e308", Some(1.7976931348623157e308)),
        ("1.7976931348623159e308", None),
        ("0.30000000000000004", Some(0.30000000000000004)),
        (
            "123456789012345678901234567890",
            Some(1.2345678901234568e29),
        ),
        (
            "3.14159265358979323846264338327950288",
            // 0.6.x answers 3.141592653589793.
            Some(std::f64::consts::PI),
        ),
        ("7.038531e-26", Some(7.038531e-26)),
        ("9007199254740992.5", Some(9007199254740992.0)),
        ("9007199254740993.5", Some(9007199254740994.0)),
        ("0.1e1", Some(1.0)),
        ("00000000000000000000000000000001e0", Some(1.0)),
        (
            "1.00000000000000011102230246251565404236316680908203125",
            Some(1.0),
        ),
        (
            "1.00000000000000011102230246251565404236316680908203124",
            Some(1.0),
        ),
        (
            "1.00000000000000011102230246251565404236316680908203126",
            Some(1.0000000000000002),
        ),
        ("1e9999999999999999999", None),
        ("1e-7", Some(1e-7)),
        ("1e21", Some(1e21)),
        ("123456.789e3", Some(123456789.0)),
    ];
    for (s, want) in cases {
        assert_eq!(parsed(s), want, "parse_number({s:?})");
    }
    let tiny = format!("0.{}1e400", "0".repeat(374));
    assert_eq!(parsed(&tiny), Some(1e25));
}

/// Random decimals against the IEEE nearest number (`str::parse`).
#[test]
fn parse_number_matches_ieee() {
    let mut seed: u64 = 12345;
    let mut next = || {
        seed = seed
            .wrapping_mul(6364136223846793005)
            .wrapping_add(1442695040888963407);
        seed >> 33
    };
    for _ in 0..20000 {
        let digits = 1 + next() % 25;
        let mut m = String::new();
        for _ in 0..digits {
            m.push(char::from(b'0' + (next() % 10) as u8));
        }
        let point = (next() % (digits + 1)) as usize;
        let exponent = (next() % 700) as i64 - 350;
        let text = format!("{}.{}e{}", &m[..point], &m[point..], exponent);
        let text = if text.starts_with('.') {
            format!("0{text}")
        } else {
            text
        };
        let want: f64 = text.parse().unwrap();
        let want = if want.is_finite() { Some(want) } else { None };
        assert_eq!(
            parsed(&text).map(f64::to_bits),
            want.map(f64::to_bits),
            "parse_number({text:?})"
        );
    }
}

/// `trim` removes Unicode White_Space only.
#[test]
fn trim_white_space_set() {
    for c in [
        '\u{9}', '\u{a}', '\u{b}', '\u{c}', '\u{d}', ' ', '\u{85}', '\u{a0}', '\u{1680}',
        '\u{2000}', '\u{200a}', '\u{2028}', '\u{2029}', '\u{202f}', '\u{205f}', '\u{3000}',
    ] {
        assert_eq!(parsed(&format!("{c}8")), Some(8.0), "{c:?}");
    }
    for c in [
        '\u{1c}', '\u{1d}', '\u{1e}', '\u{1f}', '\u{180e}', '\u{200b}', '\u{feff}',
    ] {
        assert_eq!(parsed(&format!("{c}8")), None, "{c:?}");
    }
}

/// Full Unicode lower case (Unicode 17 data) with the Final_Sigma context.
#[test]
fn lower_unicode() {
    assert_eq!(lower("ΑΣ"), "ας");
    assert_eq!(lower("ΑΣ Α"), "ας α");
    assert_eq!(lower("ΣΑ"), "σα");
    assert_eq!(lower("Σ"), "σ");
    assert_eq!(lower("ΑΣ."), "ας.");
    assert_eq!(lower("Α.Σ"), "α.ς");
    assert_eq!(lower("İ"), "i\u{307}");
    assert_eq!(lower("ÄB"), "äb");
    assert_eq!(lower("\u{a7ce}"), "\u{a7cf}");
    assert_eq!(lower("\u{10400}"), "\u{10428}");
    assert_eq!(lower("\u{16ea0}"), "\u{16ebb}");
}

/// 400 random texts of cased, case-ignorable and other characters and capital
/// sigmas, as the release lowers them (`data/lower_random.txt`, text and
/// lower case separated by a tab).
#[test]
fn lower_random_texts() {
    let data = include_str!("data/lower_random.txt");
    let mut n = 0;
    for line in data.lines() {
        let (text, want) = line.split_once('\t').unwrap();
        assert_eq!(lower(text), want, "lower({text:?})");
        n += 1;
    }
    assert_eq!(n, 400);
}

#[test]
fn sqrt_negative_is_an_error() {
    assert_eq!(sqrt(-1.0).error, "sqrt(): argument must not be negative");
}
