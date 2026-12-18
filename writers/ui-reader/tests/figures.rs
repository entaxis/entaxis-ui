//! The reader over the synthetic screen of key figures and toned badges
//! (records/console-design.md D100): writers/fixtures/jsx/figures reads into
//! the expected unit of writers/fixtures/figures byte for byte, which checks
//! with `.model/`, the kit's units as the reader writes them from `kit/` and
//! the screen's page. A tone is the TextRuns of `Appearance.tone`: the
//! kit's Badge and KpiTrend bind their parameter `tone`, whose default is
//! neutral, and a call names its tone as an argument. Every declaration has
//! its provenance and every construct its coverage. The answer is also
//! written to build/writers/figures-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances};

const DIR: &str = "writers/fixtures/jsx/figures";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/figures",
        "build/writers/figures-units",
    );
    println!("{}", common::summary(&answer));
}

#[test]
fn the_units_check_with_the_read_kit_and_the_page() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("figures", &units), ("kit", &kit)],
        &["writers/fixtures/jsx/figures/page.spec"],
    );
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

/// The kit's Badge and KpiTrend bind their parameter `tone` as the tone of
/// their root, beside its variant; its default is neutral.
#[test]
fn the_kit_binds_its_tone_parameter_as_the_appearance_tone() {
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
        assert_eq!(app["tone"], format!("{comp}_n0_tone"), "{name}");
        assert!(app.contains_key("variant"), "{name}");
        let (_, run) = &all[&format!("{comp}_n0_tone_r0")];
        assert_eq!(run["form"], "Binding", "{name}");
        let (_, param) = &all[&format!("{comp}_p_tone")];
        assert_eq!(param["default"], "\"neutral\"", "{name}");
    }
    let (_, units) = answer(DIR);
    let unit = &units.units[0].text;
    assert!(unit.contains("literal = \"warn\""), "{unit}");
    assert!(unit.contains("component = ui::kit::kitKpiTrend"), "{unit}");
    assert!(unit.contains("component = ui::kit::kitKpiRow"), "{unit}");
}
