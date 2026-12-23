systems 2

package shelf;

use shelf-texts;

/// The values that the page shows: what the old page took from its data.
system ShelfDesk { let view: ShelfPageView = shelfPageView(site(), shelf()); }

fn site() -> Any {
    {
        name: "The lending shelf",
        hours: "9 to 5",
        pages: [
            {id: "home", label: "Home", file: "index.html"},
            {id: "shelf", label: "Shelf", file: "shelf.html", apart: true},
        ],
        changed: {
            shelf: {day: "2026-12-01T10:00:00Z", by: "ada"},
            any: ["home"],
        },
        groups: [
            {
                title: "Books",
                pages: [{label: "Atlas", file: "books/atlas.html"}],
            },
            {title: "House", pages: [{label: "Rules", file: "rules.html"}]},
        ],
        fresh: ["The Sea Atlas"],
    }
}

fn shelf() -> Any {
    {
        books: [
            {
                title: "The Sea Atlas",
                about: "Coasts & tides",
                days: 34,
                lent_to: ["Ada", "Ben"],
                since: "2 November",
                tags: ["maps", "sea"],
                shelfmark: "A 12",
            },
            {title: "Small Gardens", days: 3, lent_to: ["Cem"]},
            {
                title: "Field Notes",
                about: "A diary",
                lent_to: [],
                since: "1 December",
            },
            "a line that is no book",
        ],
    }
}

instance shelfDesk { system: ShelfDesk; }
