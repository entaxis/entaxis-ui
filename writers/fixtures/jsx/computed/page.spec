spec 0.3

// The page of the screen Progress.jsx, whose entry takes instances of two
// systems: `spec build` evaluates their lets and hands them to the writer in
// a request of spec-plugin/4 (records/page-values-design.md §9.3).
package computed;

use ui;

Page progressPage {
    file: "progress.html";
    title: "Progress";
    entry: progress;
    arguments: [progressPage_progress, progressPage_effort];
}

Argument progressPage_progress {
    parameter: "progress";
    form: ui::ArgumentForm.Record;
    record: "gov::progress";
}

Argument progressPage_effort {
    parameter: "effort";
    form: ui::ArgumentForm.Record;
    record: "work::effort";
}
