spec 0.3

// The synthetic model of the screen Progress.jsx: gaps with their owners, and
// a system that computes from them a figure, a ranked list, a value that may
// be absent and a row for each gap (records/page-values-design.md §9.1). It
// has what spec-model/1 has no form of: an alias, an `Int` and closures. The
// ranked list is keyed by the identity of its gaps, the rows by position.
package gov;

type Title = String;

enum Status { Open, Resolved }

#[undeclared]
fn identity(id: String) -> Bool;

struct Team { id: String, name: String }

#[seq(0)]
#[rules([identity(self.id)])]
struct Gap {
    id: String,
    title: Title,
    owner: Team,
    #[default(Status.Open)]
    status: Status,
    #[default(5)]
    weight: Int,
    #[default([])]
    needs: List<Gap>,
    note: String?,
}

struct Row { gap: Gap, ready: Bool }

system Progress {
    params { title: Title; gaps: List<Gap>; share: decimal = 0.50; window: Duration = 1.5; }
    state { phase: Status = Status.Open; frozen: Bool = false; }
    let open: Int = count(params.gaps, |g| g.status == Status.Open);
    let next: List<Gap> = sort_by(filter(params.gaps, |g| g.status == Status.Open), |g| g.weight);
    let rows: List<Row> = map(params.gaps, |g| Row {
        gap: g,
        ready: g.status == Status.Open && all(g.needs, |n| n.status == Status.Resolved),
    });
    let blocked: Gap? = null;
}

Team language { id: "language"; name: "Language"; }

Team writers { id: "writers"; name: "Writers"; }

Gap collections { id: "collections"; title: "Collections in a type"; owner: language; status: Status.Resolved; }

Gap loops { id: "loops"; title: "Loops over a list"; owner: language; needs: [collections]; }

Gap tables { id: "tables"; title: "Tables of rows"; owner: writers; weight: 1; needs: [loops]; note: "After the loops"; }

instance progress {
    system: Progress;
    params: {title: "Progress of the gaps", gaps: [collections, loops, tables]};
}
