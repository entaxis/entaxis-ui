/// One census for a publication, finite screens and disposable applications.
package entaxis-ui-review;
layer world;

/// Evidence belongs to one site. A second viewport never counts as another submission.
domain application-review;

/// Each kind consumes the existing target driver for that control.
enum JourneyKind { publication, screen, editor, autosave, collection, inline, unbound }

/// Model, target and owner evidence are independent. Unbound actions stay in the inventory.
struct SiteEvidence {
    key: String,
    kind: JourneyKind,
    modeled: Bool,
    exercised: Bool,
    readback: Bool,
    failed: Bool,
}

/// An entry in source order. The target keeps the associated private bindings.
struct SiteDecision {
    key: String,
    kind: JourneyKind,
    status: String,
    complete: Bool,
}

/// Every site appears once even when a command has multiple uses.
struct ReviewPlan {
    sites: List<SiteDecision>,
    discovered: Int,
    modeled: Int,
    exercised: Int,
    verified: Int,
    pending: Int,
    failed: Int,
    complete: Bool,
}

/// Readback must follow a browser action for the same site.
fn review_site(s: SiteEvidence) -> SiteDecision {
    let owner = contains(["editor", "autosave", "collection", "inline"], s.kind);
    let status = if s.failed {
        "failed"
    } else if s.kind == "unbound" {
        "unsupported"
    } else if s.readback && s.exercised && owner {
        "owner"
    } else if s.exercised {
        "browser"
    } else if s.modeled {
        "model"
    } else {
        "pending"
    };
    {
        key: s.key,
        kind: s.kind,
        status: status,
        complete: (s.modeled || s.kind == "publication")
            && (status == "owner" || status == "browser" && !owner),
    }
}

examples review_site {
    case(
        {key: "a", kind: "editor", modeled: true, exercised: true, readback: false, failed: false},
    ) => {key: "a", kind: "editor", status: "browser", complete: false};
    case(
        {key: "b", kind: "inline", modeled: true, exercised: true, readback: true, failed: false},
    ) => {key: "b", kind: "inline", status: "owner", complete: true};
    case(
        {key: "c", kind: "screen", modeled: true, exercised: true, readback: false, failed: false},
    ) => {key: "c", kind: "screen", status: "browser", complete: true};
}

/// Reject aliases and impossible evidence. Empty discovery cannot certify an application.
fn review_plan(rows: List<SiteEvidence>) -> ReviewPlan? {
    let keys = pluck(rows, "key");
    let kinds = ["publication", "screen", "editor", "autosave", "collection", "inline", "unbound"];
    if len(set(keys)) != len(keys) || any(
        rows,
        |s| !contains(kinds, s.kind) || type_of(s.key) != "string" || trim(s.key) == ""
            || any([s.modeled, s.exercised, s.readback, s.failed], |v| type_of(v) != "bool")
            || s.readback
                && (!s.exercised
                    || !contains(["editor", "autosave", "collection", "inline"], s.kind))
            || s.kind == "unbound" && (s.modeled || s.exercised),
    ) {
        null
    } else {
        let sites = map(rows, |s| review_site(s));
        let pending = len(filter(sites, |s| !s.complete && s.status != "failed"));
        let failed = len(filter(sites, |s| s.status == "failed"));
        {
            sites: sites,
            discovered: len(sites),
            modeled: len(filter(rows, |r| r.modeled)),
            exercised: len(filter(rows, |r| r.exercised)),
            verified: len(filter(sites, |s| s.status == "owner" && s.complete)),
            pending: pending,
            failed: failed,
            complete: len(sites) > 0 && pending == 0 && failed == 0,
        }
    }
}

/// A change is eligible only with equal inventory and successful witnesses on every affected site.
/// A stable gap elsewhere stays visible and prevents a claim of full application coverage.
fn review_change(before: ReviewPlan, after: ReviewPlan, affected: List<String>) -> Bool {
    let keys = pluck(before.sites, "key");
    len(affected) > 0 && keys == pluck(after.sites, "key")
        && all(affected, |key| contains(keys, key))
        && all(
            range(len(before.sites)),
            |i| {
                let a = before.sites[i];
                let b = after.sites[i];
                a.kind == b.kind && b.status != "failed"
                    && (if contains(affected, a.key) {
                        a.complete && b.complete
                    } else {
                        a.status == b.status && a.complete == b.complete
                    })
            },
        )
}

/// The same operation may be bound twice. Neither a model nor the first result covers both.
fn review_examples() -> List<Bool> {
    let a = {
        key: "first",
        kind: "inline",
        modeled: true,
        exercised: true,
        readback: true,
        failed: false,
    };
    let b = {
        key: "second",
        kind: "editor",
        modeled: true,
        exercised: false,
        readback: false,
        failed: false,
    };
    let p = review_plan([a, b]);
    [
        p.discovered == 2 && p.verified == 1 && p.pending == 1 && !p.complete,
        review_change(p, p, ["first"]),
        !review_change(p, p, ["second"]),
        !review_change(p, review_plan([a]), ["first"]),
        review_plan([a, a]) == null,
        review_plan([merge(b, {readback: true})]) == null,
        !review_plan([]).complete,
        review_plan([merge(a, {failed: true})]).failed == 1,
    ]
}

examples review_examples {
    case() => [true, true, true, true, true, true, true, true];
}
