spec 0.3

// The pages of the screens Progress.jsx and Notes.jsx, whose entries take
// instances of systems: `spec build` evaluates their lets and hands them to the
// writer in a request of spec-plugin/4 (records/page-values-design.md §9.3).
package computed;

use ui;

Page progressPage {
    file: "progress.html";
    title: "Progress";
    language: "en";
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

Page notesPage {
    file: "notes.html";
    title: "Notes";
    language: "en";
    entry: notes;
    arguments: [notesPage_board];
}

Argument notesPage_board {
    parameter: "board";
    form: ui::ArgumentForm.Record;
    record: "board::harbour";
}
