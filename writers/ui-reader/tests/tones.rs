//! The reader over the synthetic screen of tones a mapping gives
//! (records/console-design.md D101): writers/fixtures/jsx/tones reads into the
//! expected unit of writers/fixtures/tones byte for byte, which checks with
//! `.model/`, the kit's units, the screen's transport and its page. A call of
//! Badge names the value as `tone` and the mapping as `tones`, literal; the
//! kit binds both on its Text as `Appearance.tone` and `.tones`, the mapping's
//! default the identity of the four tones with `*=neutral`. The answer is also
//! written to build/writers/tones-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances};

const DIR: &str = "writers/fixtures/jsx/tones";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/tones",
        "build/writers/tones-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_the_transport_and_the_page() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_check(
        &[("tones", &units), ("kit", &kit)],
        &[
            "writers/fixtures/jsx/tones/transport.spec",
            "writers/fixtures/jsx/tones/page.spec",
        ],
    );
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

/// The kit's Badge and KpiTrend bind `tones` beside `tone`; its default
/// maps each tone to itself and any other value to neutral. The screen's
/// live badge gives the state as `tone` and its mapping as `tones`.
#[test]
fn the_kit_binds_its_mapping_and_the_screen_gives_one() {
    let (_, kit) = answer("kit");
    for name in ["Badge", "KpiTrend"] {
        let unit = kit
            .units
            .iter()
            .find(|u| u.path == format!("{name}.spec"))
            .unwrap_or_else(|| panic!("{name}.spec"));
        let all = instances(&unit.text);
        let comp = format!("kit{name}");
        let (_, app) = &all[&format!("{comp}_n0_app")];
        assert_eq!(app["tones"], format!("{comp}_n0_tones"), "{name}");
        let (_, param) = &all[&format!("{comp}_p_tones")];
        assert_eq!(
            param["default"],
            "\"neutral=neutral, ok=ok, info=info, warn=warn, error=error, *=neutral\"",
            "{name}"
        );
    }
    let (_, units) = answer(DIR);
    let unit = &units.units[0].text;
    assert_eq!(
        unit.matches("literal = \"Absent=warn, Open=ok, Closed=error, *=neutral\"")
            .count(),
        2,
        "{unit}"
    );
    assert!(unit.contains("expression = \"instance.state\""), "{unit}");
}
