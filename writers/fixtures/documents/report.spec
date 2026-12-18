spec 0.1

# A page of a report whose tables and lists hold data, values of the model
# written as they are (records/console-design.md D97): a paragraph whose
# Code run holds code with every character a markup format reads, an
# authored table whose cells hold them, then the table of a Tabled and the
# list of a Listed implementation over a type whose field name holds `_` and
# whose values each hold one of `*`, `_`, a backquote, `[`, `<`, `\`, `&`,
# `>` and quotes. The paragraphs' Plain runs and the titles stay prose.

use contracts::document::{Block, Document, Listed, Row, Run, Section, Tabled}

report : Document {
    path = "report/data"
    title = "Data report"
    sections = [findings]
}

findingsText : Run {
    text = "Each value below is data, shown as the model holds it."
}

findingsIntro : Block {
    text = [findingsText]
}

scheduleText : Run {
    text = "Each check runs as "
}

scheduleCode : Run {
    kind = Code
    text = "CIR_SCHEDULE=\"*/5 * * * *\" run <in.txt >out.txt [--dry] `date` C:\\tmp && echo 'ok'"
}

schedule : Block {
    text = [scheduleText, scheduleCode]
}

markupCell : Run {
    text = "*a* _b_ `c` [d] <e> \\f"
}

htmlCell : Run {
    text = "x & y > z \"q\" 'r'"
}

marks : Row {
    cells = [[markupCell], [htmlCell]]
}

characters : Block {
    kind = Table
    caption = "Characters"
    columns = ["Markup", "HTML"]
    rows = [marks]
}

findings : Section {
    title = "Findings"
    blocks = [findingsIntro, schedule, characters]
}

type Finding {
    name : Text
    raw_value : Text
}

star : Finding {
    name = "*starred*"
    raw_value = "2 * 3"
}

underscore : Finding {
    name = "snake_case"
    raw_value = "__init__"
}

backquote : Finding {
    name = "`tick`"
    raw_value = "a``b"
}

bracket : Finding {
    name = "[label](target)"
    raw_value = "[0-9]+"
}

angle : Finding {
    name = "<b>bold</b>"
    raw_value = "<script>alert(1)</script>"
}

backslash : Finding {
    name = "C:\\temp"
    raw_value = "\\d+\\.\\d*"
}

ampersand : Finding {
    name = "Fish & Chips"
    raw_value = "&amp;"
}

greater : Finding {
    name = "a > b"
    raw_value = "->"
}

quotes : Finding {
    name = "\"double\" and 'single'"
    raw_value = "x=\"1\" y='2'"
}

build {
    impl Tabled for Finding {
        section = findings
        title = "Findings and their values"
    }

    impl Listed for Finding {
        section = findings
    }
}
