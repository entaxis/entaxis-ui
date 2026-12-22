// ui_layout.mjs: the functions of ui_layout.wasm with plain JavaScript values.
// Written by cir-write-wasm (cir docs/cir.md §5.3); do not edit.
// `await init()` loads ui_layout.wasm beside this file (or the module, bytes or
// Response given); then each function runs at once. A cir/1 panic throws
// CirPanic with its message.

const $NAME = "ui_layout";

const $TYPES = {
  records: {
    "Tuple(Str,Int)": [["r0", "string"], ["r1", "int"]],
    "decimal::Nearest": [["present", "bool"], ["value", "float64"]],
    "diagram::CheckedGraphPositions": [["error", "string"], ["value", {"record":"diagram::GraphPositions"}]],
    "diagram::GraphBounds": [["x", "int"], ["y", "int"], ["width", "int"], ["height", "int"]],
    "diagram::GraphLink": [["from", "int"], ["to", "int"], ["label", {"record":"graph::GraphLabel"}]],
    "diagram::GraphPlaceRequest": [["width", "int"], ["nodes", "int"], ["node", {"record":"graph::OptGraphLabel"}], ["links", {"list":{"record":"diagram::GraphLink"}}]],
    "diagram::GraphPlacedEdge": [["arrow", {"record":"graph::GraphArrow"}], ["label", {"record":"graph::GraphPoint"}]],
    "diagram::GraphPlacedNode": [["cell", {"record":"graph::GraphCell"}], ["center", {"record":"graph::GraphPoint"}]],
    "diagram::GraphPositions": [["fit", {"record":"graph::GraphFit"}], ["layout", {"record":"graph::GraphLayout"}], ["nodes", {"list":{"record":"diagram::GraphPlacedNode"}}], ["edges", {"list":{"record":"diagram::GraphPlacedEdge"}}], ["bounds", {"record":"diagram::GraphBounds"}], ["unplaced", "int"]],
    "engine::UiInstance": [["id", "string"], ["path", "string"], ["ancestors", {"list":"string"}], ["generation", "int"], ["kind", "string"], ["role", "string"], ["order", "string"], ["text", "string"], ["name", "string"], ["argument", "string"], ["destination", "string"], ["action", "string"], ["enabled", "bool"], ["layout", {"map":"string"}], ["draft", "string"]],
    "engine::UiTree": [["epoch", "int"], ["revision", "int"], ["focus", "string"], ["nodes", {"list":{"record":"engine::UiInstance"}}]],
    "fitting::CheckedFitMeasures": [["error", "string"], ["value", {"record":"fitting::FitMeasures"}]],
    "fitting::CheckedFitOptimum": [["error", "string"], ["value", {"record":"fitting::FitOptimum"}]],
    "fitting::CheckedFitPoint": [["error", "string"], ["value", {"record":"fitting::FitPoint"}]],
    "fitting::CheckedFitReport": [["error", "string"], ["value", {"record":"fitting::FitReport"}]],
    "fitting::CheckedListOfFitPoint": [["error", "string"], ["present", "bool"], ["value", {"list":{"record":"fitting::FitPoint"}}]],
    "fitting::FitCandidate": [["one_until", "int"], ["two_until", "int"], ["value", "int"], ["feasible", "bool"], ["measures", {"record":"fitting::FitMeasures"}]],
    "fitting::FitInput": [["min_card", "int"], ["gap", "int"], ["groups", {"list":"int"}]],
    "fitting::FitMeasures": [["rows", "int"], ["min_width", "int"], ["feasible", "int"]],
    "fitting::FitOptimum": [["candidates", "int"], ["feasible", "int"], ["best", {"record":"fitting::OptFitCandidate"}], ["rows", {"list":{"record":"fitting::FitCandidate"}}]],
    "fitting::FitParams": [["min_card", "int"], ["gap", "int"], ["groups", {"list":"int"}], ["one_until", "int"], ["two_until", "int"]],
    "fitting::FitPoint": [["one_until", "int"], ["two_until", "int"], ["score", "int"], ["min_width", "int"], ["feasible", "bool"]],
    "fitting::FitReport": [["min_card", "int"], ["gap", "int"], ["groups", {"list":"int"}], ["trace", {"list":{"record":"fitting::FitPoint"}}], ["best", {"record":"fitting::FitPoint"}], ["layout", {"record":"page::OptPageLayout"}]],
    "fitting::OptFitCandidate": [["present", "bool"], ["value", {"record":"fitting::FitCandidate"}]],
    "graph::CheckedGraphArrow": [["error", "string"], ["present", "bool"], ["value", {"record":"graph::GraphArrow"}]],
    "graph::CheckedGraphFit": [["error", "string"], ["value", {"record":"graph::GraphFit"}]],
    "graph::CheckedGraphLayout": [["error", "string"], ["value", {"record":"graph::GraphLayout"}]],
    "graph::CheckedGraphLimits": [["error", "string"], ["value", {"record":"graph::GraphLimits"}]],
    "graph::CheckedGraphMeasures": [["error", "string"], ["value", {"record":"graph::GraphMeasures"}]],
    "graph::CheckedGraphOptimum": [["error", "string"], ["value", {"record":"graph::GraphOptimum"}]],
    "graph::CheckedGraphPoint": [["error", "string"], ["present", "bool"], ["value", {"record":"graph::GraphPoint"}]],
    "graph::GraphArrow": [["start", {"record":"graph::GraphPoint"}], ["control", {"record":"graph::GraphPoint"}], ["end", {"record":"graph::GraphPoint"}], ["clearance", "float64"], ["marker", "int"], ["stroke", "float64"]],
    "graph::GraphCandidate": [["across", "int"], ["inset", "int"], ["margin", "int"], ["value", "int"], ["feasible", "bool"], ["measures", {"record":"graph::GraphMeasures"}]],
    "graph::GraphCell": [["column", "int"], ["row", "int"]],
    "graph::GraphFit": [["status", "string"], ["layout", {"record":"graph::OptGraphLayout"}], ["room", "int"], ["clearance", "int"], ["reason", "string"]],
    "graph::GraphLabel": [["width", "int"], ["height", "int"]],
    "graph::GraphLayout": [["columns", "int"], ["rows", "int"], ["width", "int"], ["height", "int"], ["inset", "int"], ["left", "int"], ["right", "int"], ["top", "int"], ["bottom", "int"], ["across", "int"], ["down", "int"], ["radius", "int"], ["column_y", "int"], ["row_x", "int"]],
    "graph::GraphLimits": [["left", "int"], ["right", "int"], ["top", "int"], ["bottom", "int"], ["down", "int"], ["radius", "int"], ["column_y", "int"], ["row_x", "int"], ["min_pitch", "int"], ["reason", "string"]],
    "graph::GraphMeasures": [["room", "int"], ["clearance", "int"], ["pitch", "int"], ["rank", "int"], ["selected", "int"], ["feasible", "int"]],
    "graph::GraphOptimum": [["candidates", "int"], ["feasible", "int"], ["best", {"record":"graph::OptGraphCandidate"}], ["rows", {"list":{"record":"graph::GraphCandidate"}}]],
    "graph::GraphParams": [["width", "int"], ["columns", "int"], ["rows", "int"], ["node", {"record":"graph::GraphLabel"}], ["column", {"record":"graph::GraphLabel"}], ["row", {"record":"graph::GraphLabel"}], ["across", "int"], ["inset", "int"], ["margin", "int"]],
    "graph::GraphPoint": [["x", "float64"], ["y", "float64"]],
    "graph::GraphRequest": [["width", "int"], ["columns", "int"], ["rows", "int"], ["node", {"record":"graph::OptGraphLabel"}], ["column", {"record":"graph::OptGraphLabel"}], ["row", {"record":"graph::OptGraphLabel"}]],
    "graph::OptGraphCandidate": [["present", "bool"], ["value", {"record":"graph::GraphCandidate"}]],
    "graph::OptGraphLabel": [["present", "bool"], ["value", {"record":"graph::GraphLabel"}]],
    "graph::OptGraphLayout": [["present", "bool"], ["value", {"record":"graph::GraphLayout"}]],
    "layout::Axis": [["inner", "float64"], ["sizes", {"list":"float64"}], ["offsets", {"list":"float64"}], ["findings", {"list":{"record":"layout::Finding"}}]],
    "layout::CheckedFindings": [["error", "string"], ["value", {"list":{"record":"layout::Finding"}}]],
    "layout::CheckedFrame": [["error", "string"], ["value", {"record":"layout::Frame"}]],
    "layout::CheckedResult": [["error", "string"], ["present", "bool"], ["value", {"record":"layout::Result"}]],
    "layout::CheckedShares": [["error", "string"], ["value", {"record":"layout::Shares"}]],
    "layout::Child": [["id", "string"], ["width", {"record":"layout::OptSize"}], ["height", {"record":"layout::OptSize"}], ["preferred_width", {"record":"opt::OptNum"}], ["preferred_height", {"record":"opt::OptNum"}], ["measurements", {"record":"layout::OptListOfMeasurement"}], ["required", {"record":"opt::OptBool"}]],
    "layout::Choice": [["selected", "string"], ["code", "string"]],
    "layout::Demand": [["id", "string"], ["size", {"record":"layout::Size"}], ["preferred", {"record":"opt::OptNum"}]],
    "layout::Finding": [["code", "string"], ["parent", "string"], ["axis", "string"], ["path", {"list":"string"}], ["correction", "string"], ["deficit", {"record":"opt::OptNum"}], ["reservations", {"record":"opt::OptListOfNum"}], ["gap_space", {"record":"opt::OptNum"}]],
    "layout::Frame": [["id", "string"], ["x", "float64"], ["y", "float64"], ["width", "float64"], ["height", "float64"], ["z", "int"]],
    "layout::Layout": [["id", "string"], ["kind", "string"], ["width", {"record":"opt::OptNum"}], ["height", {"record":"opt::OptNum"}], ["padding", {"record":"opt::OptNum"}], ["border", {"record":"opt::OptNum"}], ["gap", {"record":"opt::OptNum"}], ["direction", {"record":"opt::OptStr"}], ["writing", {"record":"opt::OptStr"}], ["align", {"record":"opt::OptStr"}], ["distribution", {"record":"opt::OptStr"}], ["overflow", {"record":"opt::OptStr"}], ["scroll_axis", {"record":"opt::OptStr"}]],
    "layout::Measurement": [["width", "float64"], ["height", "float64"]],
    "layout::OptAxis": [["present", "bool"], ["value", {"record":"layout::Axis"}]],
    "layout::OptChoice": [["present", "bool"], ["value", {"record":"layout::Choice"}]],
    "layout::OptListOfMeasurement": [["present", "bool"], ["value", {"list":{"record":"layout::Measurement"}}]],
    "layout::OptSize": [["present", "bool"], ["value", {"record":"layout::Size"}]],
    "layout::Result": [["width", "float64"], ["height", "float64"], ["frames", {"list":{"record":"layout::Frame"}}], ["findings", {"list":{"record":"layout::Finding"}}]],
    "layout::Shares": [["widths", {"list":"float64"}], ["remaining", "float64"]],
    "layout::Size": [["kind", "string"], ["value", {"record":"opt::OptNum"}], ["min", {"record":"opt::OptNum"}], ["max", {"record":"opt::OptNum"}]],
    "layout::Variant": [["name", "string"], ["ancestor", {"record":"opt::OptStr"}], ["min_width", {"record":"opt::OptNum"}], ["max_width", {"record":"opt::OptNum"}]],
    "opt::CheckedBool": [["error", "string"], ["value", "bool"]],
    "opt::CheckedInt": [["error", "string"], ["present", "bool"], ["value", "int"]],
    "opt::CheckedNum": [["error", "string"], ["value", "float64"]],
    "opt::OptBool": [["present", "bool"], ["value", "bool"]],
    "opt::OptListOfNum": [["present", "bool"], ["value", {"list":"float64"}]],
    "opt::OptMapOfNum": [["present", "bool"], ["value", {"map":"float64"}]],
    "opt::OptNum": [["present", "bool"], ["value", "float64"]],
    "opt::OptStr": [["present", "bool"], ["value", "string"]],
    "page::OptPageLayout": [["present", "bool"], ["value", {"record":"page::PageLayout"}]],
    "page::OptPageVariant": [["present", "bool"], ["value", {"record":"page::PageVariant"}]],
    "page::PageLayout": [["name", "string"], ["variants", {"list":{"record":"page::PageVariant"}}]],
    "page::PageVariant": [["max", "int"], ["tracks", {"list":"int"}], ["gap", "int"], ["limit", "int"], ["inset", "int"], ["leading", {"record":"opt::OptBool"}]],
    "placement::OptListOfResponsive": [["present", "bool"], ["value", {"list":{"record":"placement::Responsive"}}]],
    "placement::OptMapOfPreferred": [["present", "bool"], ["value", {"map":{"record":"placement::Preferred"}}]],
    "placement::OptPlaced": [["present", "bool"], ["value", {"record":"placement::Placed"}]],
    "placement::Placed": [["variant", "string"], ["result", {"record":"layout::Result"}]],
    "placement::Placement": [["width", {"record":"opt::OptNum"}], ["height", {"record":"opt::OptNum"}], ["tokens", {"record":"opt::OptMapOfNum"}], ["offers", {"record":"opt::OptMapOfNum"}], ["variants", {"record":"placement::OptListOfResponsive"}], ["preferred", {"record":"placement::OptMapOfPreferred"}]],
    "placement::Preferred": [["width", {"record":"opt::OptNum"}], ["height", {"record":"opt::OptNum"}], ["measurements", {"record":"layout::OptListOfMeasurement"}]],
    "placement::Responsive": [["when", {"record":"layout::Variant"}], ["layout", {"map":"string"}]],
    "text::ParsedNumber": [["present", "bool"], ["integer", "bool"], ["int_value", "int"], ["value", "float64"]],
  },
  enums: {
  },
};

const $SIGNATURES = {
  "case::lower_char": { js: "lower_char", params: [["c", "string"]], result: "string" },
  "case::is_skipped": { js: "is_skipped", params: [["c", "string"]], result: "bool" },
  "case::is_cased": { js: "is_cased", params: [["c", "string"]], result: "bool" },
  "decimal::nearest": { js: "nearest", params: [["digits", {"list":"int"}], ["exp10", "int"]], result: {"record":"decimal::Nearest"} },
  "diagram::graph_loop": { js: "graph_loop", params: [["g", {"record":"graph::GraphLayout"}], ["cell", {"record":"graph::GraphCell"}]], result: {"record":"graph::CheckedGraphArrow"} },
  "diagram::graph_loop_nested": { js: "graph_loop_nested", params: [["g", {"record":"graph::GraphLayout"}], ["cell", {"record":"graph::GraphCell"}], ["nth", "int"], ["rise", "int"]], result: {"record":"graph::CheckedGraphArrow"} },
  "diagram::graph_clear_arc": { js: "graph_clear_arc", params: [["g", {"record":"graph::GraphLayout"}], ["from", {"record":"graph::GraphCell"}], ["to", {"record":"graph::GraphCell"}], ["nodes", {"list":{"record":"diagram::GraphPlacedNode"}}], ["loops", {"list":"bool"}]], result: {"record":"graph::CheckedGraphArrow"} },
  "diagram::graph_label": { js: "graph_label", params: [["g", {"record":"graph::GraphLayout"}], ["from", {"record":"graph::GraphCell"}], ["to", {"record":"graph::GraphCell"}], ["label", {"record":"graph::GraphLabel"}]], result: {"record":"graph::CheckedGraphPoint"} },
  "diagram::graph_label_at": { js: "graph_label_at", params: [["g", {"record":"graph::GraphLayout"}], ["from", {"record":"graph::GraphCell"}], ["to", {"record":"graph::GraphCell"}], ["label", {"record":"graph::GraphLabel"}], ["along", "float64"]], result: {"record":"graph::CheckedGraphPoint"} },
  "diagram::graph_label_on": { js: "graph_label_on", params: [["g", {"record":"graph::GraphLayout"}], ["from", {"record":"graph::GraphCell"}], ["to", {"record":"graph::GraphCell"}], ["a", {"record":"graph::GraphArrow"}], ["label", {"record":"graph::GraphLabel"}], ["along", "float64"]], result: {"record":"graph::CheckedGraphPoint"} },
  "diagram::graph_place": { js: "graph_place", params: [["q", {"record":"diagram::GraphPlaceRequest"}]], result: {"record":"diagram::CheckedGraphPositions"} },
  "fitting::eui_fit_grid": { js: "eui_fit_grid", params: [["a", "int"], ["b", "int"], ["gap", "int"]], result: {"record":"page::PageLayout"} },
  "fitting::eui_fit_width": { js: "eui_fit_width", params: [["grid", {"record":"page::PageLayout"}], ["width", "int"]], result: {"record":"opt::CheckedInt"} },
  "fitting::eui_fit_rows": { js: "eui_fit_rows", params: [["groups", {"list":"int"}], ["cols", "int"]], result: {"record":"opt::CheckedInt"} },
  "fitting::eui_fit_point": { js: "eui_fit_point", params: [["a", "int"], ["b", "int"], ["cfg", {"record":"fitting::FitInput"}]], result: {"record":"fitting::CheckedFitPoint"} },
  "fitting::eui_fit_start": { js: "eui_fit_start", params: [["cfg", {"record":"fitting::FitInput"}]], result: {"record":"fitting::CheckedFitPoint"} },
  "fitting::eui_fit_trial": { js: "eui_fit_trial", params: [["p", {"record":"fitting::FitPoint"}], ["first", "bool"], ["cfg", {"record":"fitting::FitInput"}]], result: {"record":"fitting::CheckedFitPoint"} },
  "fitting::eui_fit_winner": { js: "eui_fit_winner", params: [["p", {"record":"fitting::FitPoint"}], ["trials", {"list":{"record":"fitting::FitPoint"}}]], result: {"record":"fitting::FitPoint"} },
  "fitting::eui_fit_step": { js: "eui_fit_step", params: [["trace", {"list":{"record":"fitting::FitPoint"}}], ["cfg", {"record":"fitting::FitInput"}]], result: {"record":"fitting::CheckedListOfFitPoint"} },
  "fitting::eui_fit_climb": { js: "eui_fit_climb", params: [["cfg", {"record":"fitting::FitInput"}]], result: {"record":"fitting::CheckedFitReport"} },
  "fitting::fit_params": { js: "fit_params", params: [], result: {"record":"fitting::FitParams"} },
  "fitting::fit_cfg": { js: "fit_cfg", params: [["p", {"record":"fitting::FitParams"}]], result: {"record":"fitting::FitInput"} },
  "fitting::fit_measures": { js: "fit_measures", params: [["p", {"record":"fitting::FitParams"}]], result: {"record":"fitting::CheckedFitMeasures"} },
  "fitting::fit_search": { js: "fit_search", params: [["p", {"record":"fitting::FitParams"}]], result: {"record":"fitting::CheckedFitReport"} },
  "fitting::fit_compact": { js: "fit_compact", params: [["p", {"record":"fitting::FitParams"}]], result: {"record":"fitting::CheckedFitOptimum"} },
  "graph::some_label": { js: "some_label", params: [["width", "int"], ["height", "int"]], result: {"record":"graph::OptGraphLabel"} },
  "graph::no_label": { js: "no_label", params: [], result: {"record":"graph::OptGraphLabel"} },
  "graph::graph_limits": { js: "graph_limits", params: [["q", {"record":"graph::GraphRequest"}]], result: {"record":"graph::CheckedGraphLimits"} },
  "graph::graph_grid": { js: "graph_grid", params: [["q", {"record":"graph::GraphRequest"}], ["m", {"record":"graph::GraphLimits"}], ["across", "int"], ["inset", "int"], ["margin", "int"]], result: {"record":"graph::CheckedGraphLayout"} },
  "graph::graph_clearance": { js: "graph_clearance", params: [["g", {"record":"graph::GraphLayout"}]], result: {"record":"opt::CheckedInt"} },
  "graph::graph_fit": { js: "graph_fit", params: [["q", {"record":"graph::GraphRequest"}]], result: {"record":"graph::CheckedGraphFit"} },
  "graph::graph_center": { js: "graph_center", params: [["g", {"record":"graph::GraphLayout"}], ["column", "int"], ["row", "int"]], result: {"record":"graph::CheckedGraphPoint"} },
  "graph::graph_arrow": { js: "graph_arrow", params: [["g", {"record":"graph::GraphLayout"}], ["from", {"record":"graph::GraphCell"}], ["to", {"record":"graph::GraphCell"}]], result: {"record":"graph::CheckedGraphArrow"} },
  "graph::graph_rank": { js: "graph_rank", params: [["across", "int"], ["inset", "int"], ["margin", "int"]], result: {"record":"opt::CheckedInt"} },
  "graph::graph_search_params": { js: "graph_search_params", params: [], result: {"record":"graph::GraphParams"} },
  "graph::graph_search_request": { js: "graph_search_request", params: [["p", {"record":"graph::GraphParams"}], ["offer", "int"]], result: {"record":"graph::GraphRequest"} },
  "graph::graph_search_invariants": { js: "graph_search_invariants", params: [["p", {"record":"graph::GraphParams"}], ["offer", "int"]], result: {"record":"opt::CheckedBool"} },
  "graph::graph_search_measures": { js: "graph_search_measures", params: [["p", {"record":"graph::GraphParams"}], ["offer", "int"]], result: {"record":"graph::CheckedGraphMeasures"} },
  "graph::graph_search_readable": { js: "graph_search_readable", params: [["p", {"record":"graph::GraphParams"}]], result: {"record":"graph::CheckedGraphOptimum"} },
  "int::refuse": { js: "refuse", params: [["err", "string"], ["f", "string"], ["text", "string"]], result: "string" },
  "int::nested": { js: "nested", params: [["err", "string"], ["f", "string"], ["error", "string"]], result: "string" },
  "int::add": { js: "add", params: [["err", "string"], ["f", "string"], ["a", "int"], ["b", "int"]], result: {"record":"Tuple(Str,Int)"} },
  "int::sub": { js: "sub", params: [["err", "string"], ["f", "string"], ["a", "int"], ["b", "int"]], result: {"record":"Tuple(Str,Int)"} },
  "int::mul": { js: "mul", params: [["err", "string"], ["f", "string"], ["a", "int"], ["b", "int"]], result: {"record":"Tuple(Str,Int)"} },
  "int::floor_div": { js: "floor_div", params: [["err", "string"], ["f", "string"], ["a", "int"], ["b", "int"]], result: {"record":"Tuple(Str,Int)"} },
  "int::ceil_div": { js: "ceil_div", params: [["err", "string"], ["f", "string"], ["a", "int"], ["b", "int"]], result: {"record":"Tuple(Str,Int)"} },
  "int::ceil_of": { js: "ceil_of", params: [["err", "string"], ["f", "string"], ["x", "float64"], ["text", "string"]], result: {"record":"Tuple(Str,Int)"} },
  "layout::no_choice": { js: "no_choice", params: [], result: {"record":"layout::OptChoice"} },
  "layout::some_size": { js: "some_size", params: [["value", {"record":"layout::Size"}]], result: {"record":"layout::OptSize"} },
  "layout::no_size": { js: "no_size", params: [], result: {"record":"layout::OptSize"} },
  "layout::some_measurements": { js: "some_measurements", params: [["value", {"list":{"record":"layout::Measurement"}}]], result: {"record":"layout::OptListOfMeasurement"} },
  "layout::no_measurements": { js: "no_measurements", params: [], result: {"record":"layout::OptListOfMeasurement"} },
  "layout::default_measurements": { js: "default_measurements", params: [["ms", {"record":"layout::OptListOfMeasurement"}]], result: {"list":{"record":"layout::Measurement"}} },
  "layout::layout_extent": { js: "layout_extent", params: [["box_", {"record":"layout::Layout"}], ["axis", "string"]], result: {"record":"opt::OptNum"} },
  "layout::plain_finding": { js: "plain_finding", params: [["code", "string"], ["parent", "string"], ["axis", "string"], ["path", {"list":"string"}], ["correction", "string"]], result: {"record":"layout::Finding"} },
  "layout::eui_variant": { js: "eui_variant", params: [["offers", {"map":"float64"}], ["variants", {"list":{"record":"layout::Variant"}}]], result: {"record":"layout::OptChoice"} },
  "layout::eui_variant_valid": { js: "eui_variant_valid", params: [["offers", {"map":"float64"}], ["v", {"record":"layout::Variant"}], ["fallback", "bool"]], result: "bool" },
  "layout::eui_matches_offer": { js: "eui_matches_offer", params: [["offers", {"map":"float64"}], ["v", {"record":"layout::Variant"}]], result: "bool" },
  "layout::eui_demand": { js: "eui_demand", params: [["c", {"record":"layout::Child"}], ["axis", "string"], ["preferred", {"record":"opt::OptNum"}]], result: {"record":"layout::Demand"} },
  "layout::eui_clamp": { js: "eui_clamp", params: [["v", "float64"], ["s", {"record":"layout::Size"}]], result: "float64" },
  "layout::eui_reserve": { js: "eui_reserve", params: [["d", {"record":"layout::Demand"}], ["inner", "float64"]], result: {"record":"opt::OptNum"} },
  "layout::eui_weight": { js: "eui_weight", params: [["s", {"record":"layout::Size"}], ["n", "float64"]], result: "float64" },
  "layout::eui_redistribute": { js: "eui_redistribute", params: [["demands", {"list":{"record":"layout::Demand"}}], ["a", {"record":"layout::Shares"}]], result: {"record":"layout::CheckedShares"} },
  "layout::eui_offset": { js: "eui_offset", params: [["mode", "string"], ["spare", "float64"]], result: "float64" },
  "layout::eui_positions": { js: "eui_positions", params: [["sizes", {"list":"float64"}], ["gap", "float64"], ["distribution", "string"], ["spare", "float64"]], result: {"list":"float64"} },
  "layout::eui_deficit": { js: "eui_deficit", params: [["box_", {"record":"layout::Layout"}], ["axis", "string"], ["sizes", {"list":"float64"}], ["gaps", "float64"], ["delta", "float64"]], result: {"list":{"record":"layout::Finding"}} },
  "layout::eui_unresolved": { js: "eui_unresolved", params: [["box_", {"record":"layout::Layout"}], ["axis", "string"], ["ds", {"list":{"record":"layout::Demand"}}], ["linear", "bool"]], result: {"list":{"record":"layout::Finding"}} },
  "layout::eui_linear": { js: "eui_linear", params: [["box_", {"record":"layout::Layout"}], ["axis", "string"], ["extent", {"record":"opt::OptNum"}], ["ds", {"list":{"record":"layout::Demand"}}]], result: {"record":"layout::OptAxis"} },
  "layout::eui_intrinsic": { js: "eui_intrinsic", params: [["d", {"record":"layout::Demand"}]], result: {"record":"opt::OptNum"} },
  "layout::eui_shared": { js: "eui_shared", params: [["box_", {"record":"layout::Layout"}], ["axis", "string"], ["extent", {"record":"opt::OptNum"}], ["ds", {"list":{"record":"layout::Demand"}}]], result: {"record":"layout::OptAxis"} },
  "layout::eui_axis": { js: "eui_axis", params: [["box_", {"record":"layout::Layout"}], ["axis", "string"], ["inset", "float64"], ["ds", {"list":{"record":"layout::Demand"}}]], result: {"record":"layout::OptAxis"} },
  "layout::eui_size_valid": { js: "eui_size_valid", params: [["s", {"record":"layout::OptSize"}]], result: "bool" },
  "layout::eui_child_valid": { js: "eui_child_valid", params: [["c", {"record":"layout::Child"}]], result: "bool" },
  "layout::eui_box_problems": { js: "eui_box_problems", params: [["box_", {"record":"layout::Layout"}], ["cs", {"list":{"record":"layout::Child"}}]], result: {"list":{"record":"layout::Finding"}} },
  "layout::eui_measured_height": { js: "eui_measured_height", params: [["c", {"record":"layout::Child"}], ["width", "float64"]], result: {"record":"opt::OptNum"} },
  "layout::eui_frame": { js: "eui_frame", params: [["box_", {"record":"layout::Layout"}], ["child", {"record":"layout::Child"}], ["inset", "float64"], ["x", {"record":"layout::Axis"}], ["y", {"record":"layout::Axis"}], ["i", "int"]], result: {"record":"layout::CheckedFrame"} },
  "layout::eui_clip_problems": { js: "eui_clip_problems", params: [["box_", {"record":"layout::Layout"}], ["cs", {"list":{"record":"layout::Child"}}], ["frames", {"list":{"record":"layout::Frame"}}], ["width", "float64"], ["height", "float64"]], result: {"record":"layout::CheckedFindings"} },
  "layout::eui_reject_layout": { js: "eui_reject_layout", params: [["box_", {"record":"layout::Layout"}], ["issues", {"list":{"record":"layout::Finding"}}]], result: {"record":"layout::Result"} },
  "layout::eui_place_layout": { js: "eui_place_layout", params: [["box_", {"record":"layout::Layout"}], ["cs", {"list":{"record":"layout::Child"}}], ["inset", "float64"], ["x", {"record":"layout::Axis"}]], result: {"record":"layout::CheckedResult"} },
  "layout::eui_layout": { js: "eui_layout", params: [["box_", {"record":"layout::Layout"}], ["children", {"list":{"record":"layout::Child"}}]], result: {"record":"layout::Result"} },
  "layout::eui_snap": { js: "eui_snap", params: [["f", {"record":"layout::Frame"}], ["scale", "float64"]], result: {"record":"layout::CheckedFrame"} },
  "num::min": { js: "min", params: [["a", "float64"], ["b", "float64"]], result: "float64" },
  "num::max": { js: "max", params: [["a", "float64"], ["b", "float64"]], result: "float64" },
  "num::abs": { js: "abs", params: [["x", "float64"]], result: "float64" },
  "num::trunc": { js: "trunc", params: [["x", "float64"]], result: "float64" },
  "num::floor": { js: "floor", params: [["x", "float64"]], result: "float64" },
  "num::ceil": { js: "ceil", params: [["x", "float64"]], result: "float64" },
  "num::round": { js: "round", params: [["x", "float64"]], result: "float64" },
  "num::sqrt": { js: "sqrt", params: [["x", "float64"]], result: {"record":"opt::CheckedNum"} },
  "num::sum": { js: "sum", params: [["xs", {"list":"float64"}]], result: "float64" },
  "opt::checked_int": { js: "checked_int", params: [["value", "int"]], result: {"record":"opt::CheckedInt"} },
  "opt::failed_int": { js: "failed_int", params: [["message", "string"]], result: {"record":"opt::CheckedInt"} },
  "opt::some_num": { js: "some_num", params: [["value", "float64"]], result: {"record":"opt::OptNum"} },
  "opt::no_num": { js: "no_num", params: [], result: {"record":"opt::OptNum"} },
  "opt::some_str": { js: "some_str", params: [["value", "string"]], result: {"record":"opt::OptStr"} },
  "opt::no_str": { js: "no_str", params: [], result: {"record":"opt::OptStr"} },
  "opt::some_bool": { js: "some_bool", params: [["value", "bool"]], result: {"record":"opt::OptBool"} },
  "opt::no_bool": { js: "no_bool", params: [], result: {"record":"opt::OptBool"} },
  "opt::some_nums": { js: "some_nums", params: [["value", {"list":"float64"}]], result: {"record":"opt::OptListOfNum"} },
  "opt::no_nums": { js: "no_nums", params: [], result: {"record":"opt::OptListOfNum"} },
  "opt::some_num_map": { js: "some_num_map", params: [["value", {"map":"float64"}]], result: {"record":"opt::OptMapOfNum"} },
  "opt::no_num_map": { js: "no_num_map", params: [], result: {"record":"opt::OptMapOfNum"} },
  "opt::default_num": { js: "default_num", params: [["x", {"record":"opt::OptNum"}], ["d", "float64"]], result: "float64" },
  "opt::default_str": { js: "default_str", params: [["x", {"record":"opt::OptStr"}], ["d", "string"]], result: "string" },
  "opt::default_bool": { js: "default_bool", params: [["x", {"record":"opt::OptBool"}], ["d", "bool"]], result: "bool" },
  "opt::default_num_map": { js: "default_num_map", params: [["x", {"record":"opt::OptMapOfNum"}]], result: {"map":"float64"} },
  "opt::lookup_num": { js: "lookup_num", params: [["m", {"map":"float64"}], ["key", "string"]], result: {"record":"opt::OptNum"} },
  "opt::lookup_str": { js: "lookup_str", params: [["m", {"map":"string"}], ["key", "string"]], result: {"record":"opt::OptStr"} },
  "opt::contains_text": { js: "contains_text", params: [["xs", {"list":"string"}], ["x", "string"]], result: "bool" },
  "opt::distinct_texts": { js: "distinct_texts", params: [["xs", {"list":"string"}]], result: "bool" },
  "page::frame": { js: "frame", params: [["upper", "int"], ["tracks", {"list":"int"}], ["gap", "int"], ["limit", "int"], ["inset", "int"]], result: {"record":"page::PageVariant"} },
  "page::page_frame": { js: "page_frame", params: [["layout", {"record":"page::PageLayout"}], ["width", "int"]], result: {"record":"page::OptPageVariant"} },
  "page::valid_layout": { js: "valid_layout", params: [["rule", {"record":"page::PageLayout"}]], result: {"record":"opt::CheckedBool"} },
  "placement::no_placement": { js: "no_placement", params: [], result: {"record":"placement::Placement"} },
  "placement::eui_units": { js: "eui_units", params: [["text", {"record":"opt::OptStr"}], ["tokens", {"map":"float64"}]], result: {"record":"opt::OptNum"} },
  "placement::eui_axis_request": { js: "eui_axis_request", params: [["style", {"map":"string"}], ["axis", "string"], ["tokens", {"map":"float64"}]], result: {"record":"layout::Size"} },
  "placement::eui_known_style": { js: "eui_known_style", params: [["style", {"map":"string"}]], result: "bool" },
  "placement::eui_to_child": { js: "eui_to_child", params: [["x", {"record":"engine::UiInstance"}], ["env", {"record":"placement::Placement"}], ["actions", {"list":"string"}]], result: {"record":"layout::Child"} },
  "placement::eui_choose_layout": { js: "eui_choose_layout", params: [["parent", {"record":"engine::UiInstance"}], ["env", {"record":"placement::Placement"}]], result: {"record":"layout::OptChoice"} },
  "placement::eui_group_extent": { js: "eui_group_extent", params: [["request", {"record":"layout::Size"}], ["allocation", {"record":"opt::OptNum"}]], result: {"record":"opt::OptNum"} },
  "placement::eui_to_box": { js: "eui_to_box", params: [["parent", {"record":"engine::UiInstance"}], ["env", {"record":"placement::Placement"}], ["style", {"map":"string"}]], result: {"record":"layout::Layout"} },
  "placement::eui_bad_group": { js: "eui_bad_group", params: [["path", "string"], ["code", "string"], ["correction", "string"]], result: {"record":"placement::Placed"} },
  "placement::eui_place_measured": { js: "eui_place_measured", params: [["box_", {"record":"layout::Layout"}], ["cs", {"list":{"record":"layout::Child"}}]], result: {"record":"layout::CheckedResult"} },
  "placement::eui_place_chosen": { js: "eui_place_chosen", params: [["p", {"record":"engine::UiInstance"}], ["children", {"list":{"record":"engine::UiInstance"}}], ["actions", {"list":"string"}], ["env", {"record":"placement::Placement"}], ["variant", "string"]], result: {"record":"placement::Placed"} },
  "placement::eui_place_group": { js: "eui_place_group", params: [["tree", {"record":"engine::UiTree"}], ["parent", "string"], ["env", {"record":"placement::Placement"}]], result: {"record":"placement::OptPlaced"} },
  "text::char_len": { js: "char_len", params: [["s", "string"], ["i", "int"]], result: "int" },
  "text::char_at": { js: "char_at", params: [["s", "string"], ["i", "int"]], result: "string" },
  "text::chars": { js: "chars", params: [["s", "string"]], result: {"list":"string"} },
  "text::lower": { js: "lower", params: [["s", "string"]], result: "string" },
  "text::is_space": { js: "is_space", params: [["c", "string"]], result: "bool" },
  "text::trim": { js: "trim", params: [["s", "string"]], result: "string" },
  "text::parse_number": { js: "parse_number", params: [["s", "string"]], result: {"record":"text::ParsedNumber"} },
};

export const types = $TYPES;
export const signatures = $SIGNATURES;

export class CirPanic extends Error {
  constructor(message) {
    super(message);
    this.name = "CirPanic";
  }
}

let $compiled = null;
let $live = null;
let $dv = null;
let $u8 = null;
const $enc = new TextEncoder();
const $dec = new TextDecoder("utf-8", { fatal: true });

export async function init(source) {
  let s = source === undefined ? new URL($NAME + ".wasm", import.meta.url) : source;
  if (typeof s === "string" || s instanceof URL) s = fetch(s);
  s = await s;
  if (s instanceof WebAssembly.Module) {
    $compiled = s;
  } else if (typeof Response !== "undefined" && s instanceof Response) {
    if (!s.ok) throw new Error(`${$NAME}.wasm: ${s.status} ${s.statusText}`);
    const kind = s.headers.get("content-type") || "";
    $compiled =
      typeof WebAssembly.compileStreaming === "function" && kind.startsWith("application/wasm")
        ? await WebAssembly.compileStreaming(s)
        : await WebAssembly.compile(await s.arrayBuffer());
  } else {
    $compiled = await WebAssembly.compile(s);
  }
  $live = (await WebAssembly.instantiate($compiled, {})).exports;
  $dv = null;
  return functions;
}

// The exports of the live instance (made again after a panic), for tests.
export function wasm() {
  return $instance();
}

function $instance() {
  if ($live === null) {
    if ($compiled === null) throw new Error(`${$NAME}: call init() first`);
    $live = new WebAssembly.Instance($compiled, {}).exports;
    $dv = null;
  }
  return $live;
}

function $view() {
  const b = $live.memory.buffer;
  if ($dv === null || $dv.buffer !== b) {
    $dv = new DataView(b);
    $u8 = new Uint8Array(b);
  }
}

function $alloc(size) {
  const a = $live["cir.alloc"](size);
  $view();
  return a;
}

function $show(v) {
  if (typeof v === "bigint") return `${v}n`;
  if (typeof v === "string") return JSON.stringify(v);
  if (Array.isArray(v)) return "an array";
  if (v instanceof Map) return "a Map";
  if (v === null) return "null";
  if (typeof v === "object") return "an object";
  return String(v);
}

function $bad(where, what, v) {
  throw new TypeError(`${where}: ${what} wanted, not ${$show(v)}`);
}

const $INTS = {
  int: [-(2n ** 63n), 2n ** 63n - 1n],
  int64: [-(2n ** 63n), 2n ** 63n - 1n],
  int8: [-128n, 127n],
  int16: [-32768n, 32767n],
  int32: [-(2n ** 31n), 2n ** 31n - 1n],
  uint8: [0n, 255n],
  uint16: [0n, 65535n],
  uint32: [0n, 2n ** 32n - 1n],
  uint64: [0n, 2n ** 64n - 1n],
};
const $WIDE = new Set(["int", "int64", "uint64"]);

function $int(where, k, v) {
  let b;
  if (typeof v === "bigint") b = v;
  else if (typeof v === "number" && Number.isSafeInteger(v)) b = BigInt(v);
  else $bad(where, `an integer (${k})`, v);
  const [lo, hi] = $INTS[k];
  if (b < lo || b > hi) throw new RangeError(`${where}: ${b} is out of the range of ${k}`);
  return b;
}

function $isRef(t) {
  return typeof t !== "string" || t === "string" || t === "bigint";
}

// A JS value of the scalar shape `t` as a wasm value, or of a reference
// shape as the address of a block made for it.
function $put(t, v, where) {
  if (typeof t === "string") {
    if (t in $INTS) return BigInt.asIntN(64, $int(where, t, v));
    switch (t) {
      case "float64":
      case "float32":
        if (typeof v !== "number") $bad(where, "a number", v);
        return v;
      case "bool":
        if (typeof v !== "boolean") $bad(where, "a boolean", v);
        return v ? 1 : 0;
      case "string":
        return $text(where, v);
      case "bigint":
        return $big(where, v);
    }
  }
  if (t.enum !== undefined) {
    if (typeof v !== "string" || !$TYPES.enums[t.enum].includes(v))
      $bad(where, `one of ${t.enum}'s values (${$TYPES.enums[t.enum].map((x) => JSON.stringify(x)).join(", ")})`, v);
    return $text(where, v);
  }
  if (t.list !== undefined) return $list(where, t.list, v);
  if (t.map !== undefined) return $map(where, t.map, v);
  return $record(where, t.record, v);
}

// Stores a value `$put` gave into the slot at `a`.
function $store(t, a, x) {
  $view();
  if (typeof t === "string" && t in $INTS) $dv.setBigInt64(a, x, true);
  else if (t === "float64") $dv.setFloat64(a, x, true);
  else if (t === "float32") $dv.setFloat32(a, x, true);
  else $dv.setUint32(a, x, true);
}

function $text(where, s) {
  if (typeof s !== "string") $bad(where, "a string", s);
  if (s.length === 0) return 0;
  if (typeof s.isWellFormed === "function" && !s.isWellFormed())
    throw new TypeError(`${where}: a string with a lone surrogate`);
  const b = $enc.encode(s);
  const a = $alloc(12 + b.length);
  $dv.setUint32(a + 8, b.length, true);
  $u8.set(b, a + 12);
  return a;
}

function $big(where, v) {
  let b;
  if (typeof v === "bigint") b = v;
  else if (typeof v === "number" && Number.isSafeInteger(v)) b = BigInt(v);
  else $bad(where, "an integer (bigint)", v);
  if (b === 0n) return 0;
  const neg = b < 0n;
  if (neg) b = -b;
  const limbs = [];
  while (b > 0n) {
    limbs.push(Number(b & 0xffffffffn));
    b >>= 32n;
  }
  const a = $alloc(12 + 4 * limbs.length);
  $dv.setInt32(a + 8, neg ? -limbs.length : limbs.length, true);
  limbs.forEach((l, i) => $dv.setUint32(a + 12 + 4 * i, l, true));
  return a;
}

function $list(where, et, v) {
  if (!Array.isArray(v)) $bad(where, "an array", v);
  const n = v.length;
  if (n === 0) return 0;
  const a = $alloc(16 + 8 * n);
  $dv.setUint32(a + 8, n, true);
  $dv.setUint32(a + 12, n, true);
  for (let i = 0; i < n; i++) $store(et, a + 16 + 8 * i, $put(et, v[i], `${where}[${i}]`));
  return a;
}

function $cmpBytes(x, y) {
  const n = Math.min(x.length, y.length);
  for (let i = 0; i < n; i++) if (x[i] !== y[i]) return x[i] - y[i];
  return x.length - y.length;
}

function $map(where, et, v) {
  let entries;
  if (v instanceof Map) entries = [...v.entries()];
  else if (v !== null && typeof v === "object" && !Array.isArray(v)) entries = Object.entries(v);
  else $bad(where, "a Map or an object", v);
  if (entries.length === 0) return 0;
  const keyed = entries.map(([k, x]) => {
    if (typeof k !== "string") $bad(`${where}: a key`, "a string", k);
    if (typeof k.isWellFormed === "function" && !k.isWellFormed())
      throw new TypeError(`${where}: a key with a lone surrogate`);
    return [$enc.encode(k), k, x];
  });
  keyed.sort((p, q) => $cmpBytes(p[0], q[0]));
  const n = keyed.length;
  const a = $alloc(16 + 16 * n);
  $dv.setUint32(a + 8, n, true);
  $dv.setUint32(a + 12, n, true);
  keyed.forEach(([, k, x], i) => {
    const e = a + 16 + 16 * i;
    const ka = $text(`${where}: a key`, k);
    $view();
    $dv.setUint32(e, ka, true);
    $store(et, e + 8, $put(et, x, `${where}[${JSON.stringify(k)}]`));
  });
  return a;
}

function $record(where, name, v) {
  const fields = $TYPES.records[name];
  if (v === null || typeof v !== "object" || Array.isArray(v) || v instanceof Map)
    $bad(where, `a ${name} object`, v);
  const a = $alloc(8 + 8 * fields.length);
  fields.forEach(([f, ft], i) => {
    if (!(f in v)) throw new TypeError(`${where}: a ${name} without the field ${f}`);
    $store(ft, a + 8 + 8 * i, $put(ft, v[f], `${where}.${f}`));
  });
  return a;
}

// The value of the slot at `a` of shape `t`.
function $load(t, a) {
  if (typeof t === "string") {
    switch (t) {
      case "int":
      case "int64":
        return $dv.getBigInt64(a, true);
      case "uint64":
        return $dv.getBigUint64(a, true);
      case "float64":
        return $dv.getFloat64(a, true);
      case "float32":
        return $dv.getFloat32(a, true);
      case "bool":
        return $dv.getInt32(a, true) !== 0;
    }
    if (t in $INTS) return Number($dv.getBigInt64(a, true));
  }
  return $get(t, $dv.getUint32(a, true));
}

function $textAt(a) {
  if (a === 0) return "";
  const n = $dv.getUint32(a + 8, true);
  return $dec.decode($u8.subarray(a + 12, a + 12 + n));
}

// The value of shape `t` held by the block at `a`.
function $get(t, a) {
  if (t === "string") return $textAt(a);
  if (t === "bigint") {
    if (a === 0) return 0n;
    const len = $dv.getInt32(a + 8, true);
    let b = 0n;
    for (let i = Math.abs(len) - 1; i >= 0; i--) b = (b << 32n) | BigInt($dv.getUint32(a + 12 + 4 * i, true));
    return len < 0 ? -b : b;
  }
  if (t.enum !== undefined) return $textAt(a);
  if (t.list !== undefined) {
    if (a === 0) return [];
    const n = $dv.getUint32(a + 8, true);
    const out = new Array(n);
    for (let i = 0; i < n; i++) out[i] = $load(t.list, a + 16 + 8 * i);
    return out;
  }
  if (t.map !== undefined) {
    const m = new Map();
    if (a === 0) return m;
    const n = $dv.getUint32(a + 8, true);
    for (let i = 0; i < n; i++) {
      const e = a + 16 + 16 * i;
      m.set($textAt($dv.getUint32(e, true)), $load(t.map, e + 8));
    }
    return m;
  }
  const o = {};
  $TYPES.records[t.record].forEach(([f, ft], i) => {
    o[f] = $load(ft, a + 8 + 8 * i);
  });
  return o;
}

// The JS value of a wasm $result of shape `t`.
function $result(t, r) {
  if (typeof t === "string") {
    if ($WIDE.has(t)) return t === "uint64" ? BigInt.asUintN(64, r) : r;
    if (t in $INTS) return Number(r);
    if (t === "bool") return r !== 0;
    if (t === "float64" || t === "float32") return r;
  }
  $view();
  return $get(t, r);
}

function $call(name, args) {
  const sig = $SIGNATURES[name];
  if (args.length !== sig.params.length)
    throw new TypeError(`${sig.js}: ${sig.params.length} arguments wanted, not ${args.length}`);
  const x = $instance();
  try {
    const wasm = sig.params.map(([p, t], i) => $put(t, args[i], `${sig.js}: argument ${i} (${p})`));
    const r = x[name](...wasm);
    if (sig.result === null) return undefined;
    const out = $result(sig.result, r);
    if ($isRef(sig.result)) x["cir.drop." + name](r);
    return out;
  } catch (e) {
    const p = x["cir.panic"].value;
    $live = null;
    $dv = null;
    if (p !== -1 && e instanceof WebAssembly.RuntimeError) {
      const b = x.memory.buffer;
      const n = new DataView(b).getUint32(p + 8, true);
      const message = p === 0 ? "" : $dec.decode(new Uint8Array(b, p + 12, n));
      throw new CirPanic(message);
    }
    throw e;
  }
}

export function lower_char(...args) {
  return $call("case::lower_char", args);
}

export function is_skipped(...args) {
  return $call("case::is_skipped", args);
}

export function is_cased(...args) {
  return $call("case::is_cased", args);
}

export function nearest(...args) {
  return $call("decimal::nearest", args);
}

export function graph_loop(...args) {
  return $call("diagram::graph_loop", args);
}

export function graph_loop_nested(...args) {
  return $call("diagram::graph_loop_nested", args);
}

export function graph_clear_arc(...args) {
  return $call("diagram::graph_clear_arc", args);
}

export function graph_label(...args) {
  return $call("diagram::graph_label", args);
}

export function graph_label_at(...args) {
  return $call("diagram::graph_label_at", args);
}

export function graph_label_on(...args) {
  return $call("diagram::graph_label_on", args);
}

export function graph_place(...args) {
  return $call("diagram::graph_place", args);
}

export function eui_fit_grid(...args) {
  return $call("fitting::eui_fit_grid", args);
}

export function eui_fit_width(...args) {
  return $call("fitting::eui_fit_width", args);
}

export function eui_fit_rows(...args) {
  return $call("fitting::eui_fit_rows", args);
}

export function eui_fit_point(...args) {
  return $call("fitting::eui_fit_point", args);
}

export function eui_fit_start(...args) {
  return $call("fitting::eui_fit_start", args);
}

export function eui_fit_trial(...args) {
  return $call("fitting::eui_fit_trial", args);
}

export function eui_fit_winner(...args) {
  return $call("fitting::eui_fit_winner", args);
}

export function eui_fit_step(...args) {
  return $call("fitting::eui_fit_step", args);
}

export function eui_fit_climb(...args) {
  return $call("fitting::eui_fit_climb", args);
}

export function fit_params(...args) {
  return $call("fitting::fit_params", args);
}

export function fit_cfg(...args) {
  return $call("fitting::fit_cfg", args);
}

export function fit_measures(...args) {
  return $call("fitting::fit_measures", args);
}

export function fit_search(...args) {
  return $call("fitting::fit_search", args);
}

export function fit_compact(...args) {
  return $call("fitting::fit_compact", args);
}

export function some_label(...args) {
  return $call("graph::some_label", args);
}

export function no_label(...args) {
  return $call("graph::no_label", args);
}

export function graph_limits(...args) {
  return $call("graph::graph_limits", args);
}

export function graph_grid(...args) {
  return $call("graph::graph_grid", args);
}

export function graph_clearance(...args) {
  return $call("graph::graph_clearance", args);
}

export function graph_fit(...args) {
  return $call("graph::graph_fit", args);
}

export function graph_center(...args) {
  return $call("graph::graph_center", args);
}

export function graph_arrow(...args) {
  return $call("graph::graph_arrow", args);
}

export function graph_rank(...args) {
  return $call("graph::graph_rank", args);
}

export function graph_search_params(...args) {
  return $call("graph::graph_search_params", args);
}

export function graph_search_request(...args) {
  return $call("graph::graph_search_request", args);
}

export function graph_search_invariants(...args) {
  return $call("graph::graph_search_invariants", args);
}

export function graph_search_measures(...args) {
  return $call("graph::graph_search_measures", args);
}

export function graph_search_readable(...args) {
  return $call("graph::graph_search_readable", args);
}

export function refuse(...args) {
  return $call("int::refuse", args);
}

export function nested(...args) {
  return $call("int::nested", args);
}

export function add(...args) {
  return $call("int::add", args);
}

export function sub(...args) {
  return $call("int::sub", args);
}

export function mul(...args) {
  return $call("int::mul", args);
}

export function floor_div(...args) {
  return $call("int::floor_div", args);
}

export function ceil_div(...args) {
  return $call("int::ceil_div", args);
}

export function ceil_of(...args) {
  return $call("int::ceil_of", args);
}

export function no_choice(...args) {
  return $call("layout::no_choice", args);
}

export function some_size(...args) {
  return $call("layout::some_size", args);
}

export function no_size(...args) {
  return $call("layout::no_size", args);
}

export function some_measurements(...args) {
  return $call("layout::some_measurements", args);
}

export function no_measurements(...args) {
  return $call("layout::no_measurements", args);
}

export function default_measurements(...args) {
  return $call("layout::default_measurements", args);
}

export function layout_extent(...args) {
  return $call("layout::layout_extent", args);
}

export function plain_finding(...args) {
  return $call("layout::plain_finding", args);
}

export function eui_variant(...args) {
  return $call("layout::eui_variant", args);
}

export function eui_variant_valid(...args) {
  return $call("layout::eui_variant_valid", args);
}

export function eui_matches_offer(...args) {
  return $call("layout::eui_matches_offer", args);
}

export function eui_demand(...args) {
  return $call("layout::eui_demand", args);
}

export function eui_clamp(...args) {
  return $call("layout::eui_clamp", args);
}

export function eui_reserve(...args) {
  return $call("layout::eui_reserve", args);
}

export function eui_weight(...args) {
  return $call("layout::eui_weight", args);
}

export function eui_redistribute(...args) {
  return $call("layout::eui_redistribute", args);
}

export function eui_offset(...args) {
  return $call("layout::eui_offset", args);
}

export function eui_positions(...args) {
  return $call("layout::eui_positions", args);
}

export function eui_deficit(...args) {
  return $call("layout::eui_deficit", args);
}

export function eui_unresolved(...args) {
  return $call("layout::eui_unresolved", args);
}

export function eui_linear(...args) {
  return $call("layout::eui_linear", args);
}

export function eui_intrinsic(...args) {
  return $call("layout::eui_intrinsic", args);
}

export function eui_shared(...args) {
  return $call("layout::eui_shared", args);
}

export function eui_axis(...args) {
  return $call("layout::eui_axis", args);
}

export function eui_size_valid(...args) {
  return $call("layout::eui_size_valid", args);
}

export function eui_child_valid(...args) {
  return $call("layout::eui_child_valid", args);
}

export function eui_box_problems(...args) {
  return $call("layout::eui_box_problems", args);
}

export function eui_measured_height(...args) {
  return $call("layout::eui_measured_height", args);
}

export function eui_frame(...args) {
  return $call("layout::eui_frame", args);
}

export function eui_clip_problems(...args) {
  return $call("layout::eui_clip_problems", args);
}

export function eui_reject_layout(...args) {
  return $call("layout::eui_reject_layout", args);
}

export function eui_place_layout(...args) {
  return $call("layout::eui_place_layout", args);
}

export function eui_layout(...args) {
  return $call("layout::eui_layout", args);
}

export function eui_snap(...args) {
  return $call("layout::eui_snap", args);
}

export function min(...args) {
  return $call("num::min", args);
}

export function max(...args) {
  return $call("num::max", args);
}

export function abs(...args) {
  return $call("num::abs", args);
}

export function trunc(...args) {
  return $call("num::trunc", args);
}

export function floor(...args) {
  return $call("num::floor", args);
}

export function ceil(...args) {
  return $call("num::ceil", args);
}

export function round(...args) {
  return $call("num::round", args);
}

export function sqrt(...args) {
  return $call("num::sqrt", args);
}

export function sum(...args) {
  return $call("num::sum", args);
}

export function checked_int(...args) {
  return $call("opt::checked_int", args);
}

export function failed_int(...args) {
  return $call("opt::failed_int", args);
}

export function some_num(...args) {
  return $call("opt::some_num", args);
}

export function no_num(...args) {
  return $call("opt::no_num", args);
}

export function some_str(...args) {
  return $call("opt::some_str", args);
}

export function no_str(...args) {
  return $call("opt::no_str", args);
}

export function some_bool(...args) {
  return $call("opt::some_bool", args);
}

export function no_bool(...args) {
  return $call("opt::no_bool", args);
}

export function some_nums(...args) {
  return $call("opt::some_nums", args);
}

export function no_nums(...args) {
  return $call("opt::no_nums", args);
}

export function some_num_map(...args) {
  return $call("opt::some_num_map", args);
}

export function no_num_map(...args) {
  return $call("opt::no_num_map", args);
}

export function default_num(...args) {
  return $call("opt::default_num", args);
}

export function default_str(...args) {
  return $call("opt::default_str", args);
}

export function default_bool(...args) {
  return $call("opt::default_bool", args);
}

export function default_num_map(...args) {
  return $call("opt::default_num_map", args);
}

export function lookup_num(...args) {
  return $call("opt::lookup_num", args);
}

export function lookup_str(...args) {
  return $call("opt::lookup_str", args);
}

export function contains_text(...args) {
  return $call("opt::contains_text", args);
}

export function distinct_texts(...args) {
  return $call("opt::distinct_texts", args);
}

export function frame(...args) {
  return $call("page::frame", args);
}

export function page_frame(...args) {
  return $call("page::page_frame", args);
}

export function valid_layout(...args) {
  return $call("page::valid_layout", args);
}

export function no_placement(...args) {
  return $call("placement::no_placement", args);
}

export function eui_units(...args) {
  return $call("placement::eui_units", args);
}

export function eui_axis_request(...args) {
  return $call("placement::eui_axis_request", args);
}

export function eui_known_style(...args) {
  return $call("placement::eui_known_style", args);
}

export function eui_to_child(...args) {
  return $call("placement::eui_to_child", args);
}

export function eui_choose_layout(...args) {
  return $call("placement::eui_choose_layout", args);
}

export function eui_group_extent(...args) {
  return $call("placement::eui_group_extent", args);
}

export function eui_to_box(...args) {
  return $call("placement::eui_to_box", args);
}

export function eui_bad_group(...args) {
  return $call("placement::eui_bad_group", args);
}

export function eui_place_measured(...args) {
  return $call("placement::eui_place_measured", args);
}

export function eui_place_chosen(...args) {
  return $call("placement::eui_place_chosen", args);
}

export function eui_place_group(...args) {
  return $call("placement::eui_place_group", args);
}

export function char_len(...args) {
  return $call("text::char_len", args);
}

export function char_at(...args) {
  return $call("text::char_at", args);
}

export function chars(...args) {
  return $call("text::chars", args);
}

export function lower(...args) {
  return $call("text::lower", args);
}

export function is_space(...args) {
  return $call("text::is_space", args);
}

export function trim(...args) {
  return $call("text::trim", args);
}

export function parse_number(...args) {
  return $call("text::parse_number", args);
}

export const functions = {
  "case::lower_char": lower_char,
  "case::is_skipped": is_skipped,
  "case::is_cased": is_cased,
  "decimal::nearest": nearest,
  "diagram::graph_loop": graph_loop,
  "diagram::graph_loop_nested": graph_loop_nested,
  "diagram::graph_clear_arc": graph_clear_arc,
  "diagram::graph_label": graph_label,
  "diagram::graph_label_at": graph_label_at,
  "diagram::graph_label_on": graph_label_on,
  "diagram::graph_place": graph_place,
  "fitting::eui_fit_grid": eui_fit_grid,
  "fitting::eui_fit_width": eui_fit_width,
  "fitting::eui_fit_rows": eui_fit_rows,
  "fitting::eui_fit_point": eui_fit_point,
  "fitting::eui_fit_start": eui_fit_start,
  "fitting::eui_fit_trial": eui_fit_trial,
  "fitting::eui_fit_winner": eui_fit_winner,
  "fitting::eui_fit_step": eui_fit_step,
  "fitting::eui_fit_climb": eui_fit_climb,
  "fitting::fit_params": fit_params,
  "fitting::fit_cfg": fit_cfg,
  "fitting::fit_measures": fit_measures,
  "fitting::fit_search": fit_search,
  "fitting::fit_compact": fit_compact,
  "graph::some_label": some_label,
  "graph::no_label": no_label,
  "graph::graph_limits": graph_limits,
  "graph::graph_grid": graph_grid,
  "graph::graph_clearance": graph_clearance,
  "graph::graph_fit": graph_fit,
  "graph::graph_center": graph_center,
  "graph::graph_arrow": graph_arrow,
  "graph::graph_rank": graph_rank,
  "graph::graph_search_params": graph_search_params,
  "graph::graph_search_request": graph_search_request,
  "graph::graph_search_invariants": graph_search_invariants,
  "graph::graph_search_measures": graph_search_measures,
  "graph::graph_search_readable": graph_search_readable,
  "int::refuse": refuse,
  "int::nested": nested,
  "int::add": add,
  "int::sub": sub,
  "int::mul": mul,
  "int::floor_div": floor_div,
  "int::ceil_div": ceil_div,
  "int::ceil_of": ceil_of,
  "layout::no_choice": no_choice,
  "layout::some_size": some_size,
  "layout::no_size": no_size,
  "layout::some_measurements": some_measurements,
  "layout::no_measurements": no_measurements,
  "layout::default_measurements": default_measurements,
  "layout::layout_extent": layout_extent,
  "layout::plain_finding": plain_finding,
  "layout::eui_variant": eui_variant,
  "layout::eui_variant_valid": eui_variant_valid,
  "layout::eui_matches_offer": eui_matches_offer,
  "layout::eui_demand": eui_demand,
  "layout::eui_clamp": eui_clamp,
  "layout::eui_reserve": eui_reserve,
  "layout::eui_weight": eui_weight,
  "layout::eui_redistribute": eui_redistribute,
  "layout::eui_offset": eui_offset,
  "layout::eui_positions": eui_positions,
  "layout::eui_deficit": eui_deficit,
  "layout::eui_unresolved": eui_unresolved,
  "layout::eui_linear": eui_linear,
  "layout::eui_intrinsic": eui_intrinsic,
  "layout::eui_shared": eui_shared,
  "layout::eui_axis": eui_axis,
  "layout::eui_size_valid": eui_size_valid,
  "layout::eui_child_valid": eui_child_valid,
  "layout::eui_box_problems": eui_box_problems,
  "layout::eui_measured_height": eui_measured_height,
  "layout::eui_frame": eui_frame,
  "layout::eui_clip_problems": eui_clip_problems,
  "layout::eui_reject_layout": eui_reject_layout,
  "layout::eui_place_layout": eui_place_layout,
  "layout::eui_layout": eui_layout,
  "layout::eui_snap": eui_snap,
  "num::min": min,
  "num::max": max,
  "num::abs": abs,
  "num::trunc": trunc,
  "num::floor": floor,
  "num::ceil": ceil,
  "num::round": round,
  "num::sqrt": sqrt,
  "num::sum": sum,
  "opt::checked_int": checked_int,
  "opt::failed_int": failed_int,
  "opt::some_num": some_num,
  "opt::no_num": no_num,
  "opt::some_str": some_str,
  "opt::no_str": no_str,
  "opt::some_bool": some_bool,
  "opt::no_bool": no_bool,
  "opt::some_nums": some_nums,
  "opt::no_nums": no_nums,
  "opt::some_num_map": some_num_map,
  "opt::no_num_map": no_num_map,
  "opt::default_num": default_num,
  "opt::default_str": default_str,
  "opt::default_bool": default_bool,
  "opt::default_num_map": default_num_map,
  "opt::lookup_num": lookup_num,
  "opt::lookup_str": lookup_str,
  "opt::contains_text": contains_text,
  "opt::distinct_texts": distinct_texts,
  "page::frame": frame,
  "page::page_frame": page_frame,
  "page::valid_layout": valid_layout,
  "placement::no_placement": no_placement,
  "placement::eui_units": eui_units,
  "placement::eui_axis_request": eui_axis_request,
  "placement::eui_known_style": eui_known_style,
  "placement::eui_to_child": eui_to_child,
  "placement::eui_choose_layout": eui_choose_layout,
  "placement::eui_group_extent": eui_group_extent,
  "placement::eui_to_box": eui_to_box,
  "placement::eui_bad_group": eui_bad_group,
  "placement::eui_place_measured": eui_place_measured,
  "placement::eui_place_chosen": eui_place_chosen,
  "placement::eui_place_group": eui_place_group,
  "text::char_len": char_len,
  "text::char_at": char_at,
  "text::chars": chars,
  "text::lower": lower,
  "text::is_space": is_space,
  "text::trim": trim,
  "text::parse_number": parse_number,
};
