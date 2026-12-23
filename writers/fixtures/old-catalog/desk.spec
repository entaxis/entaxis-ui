systems 2

/// The values of a page of the old catalog: the record of gaps of its example, and the site that
/// the page stands in.
package desk;

use views-kit;

/// The record of the example, which `task writers:old` puts beside this file.
fn gaps_record() -> Any;

fn site() -> Any {
    {
        title: "Notes service",
        look: vk_look_of({wordmark: "Field Notes"}),
        nav: [
            {id: "goal", label: "Goal", href: "goal.html"},
            {id: "roadmap", label: "Roadmap", href: "roadmap.html"},
            {id: "topology", label: "Topology", href: "topology.html"},
            {id: "architecture", label: "Architecture", href: "architecture.html"},
            {
                id: "catalog",
                label: "Catalog",
                href: "catalog.html",
                sep: true,
            },
        ],
        sections: [
            {
                title: "Development",
                items: [{id: "gaps", label: "Gaps", href: "gaps.html"}],
            },
        ],
        stamp: "2026-12-02",
        updated: {},
        changed: {},
    }
}

system GapsDesk { let view: GrvGapsPageView = grvGapsPageView(site(), gaps_record()); }

instance gapsDesk { system: GapsDesk; }
