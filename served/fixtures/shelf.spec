systems 2

/// The shelf of a small library. It is served over the routes of `shelf.spec.routes.spec`, and the
/// page of the package `shelf-desk` is written from the same table.
package shelf;

/// A book that a member has reserved.
struct Loan {
    book: String,
    days: Int,
    member: String,
}

/// The requests a shelf takes.
contract requests {}

/// What a shelf says after it accepted a request.
contract news {}

system Shelf {
    state {
        visits: Int = 0;
        loans: List<Loan> = [];
    }

    event Visited {}
    event Reserved { book: String }

    port desk: offers requests;
    port told: requires news;

    /// Counts a visit.
    operation connect() {
        emit Visited {};
        update { visits: state.visits + 1 };
    }

    /// Reserves a book for a member. A gateway names the member.
    operation reserve(book: String, days: Int, member: String) {
        require !any(state.loans, |l| l.book == book) else reserved;
        emit Reserved {book: book};
        update { loans: state.loans + [{book: book, days: days, member: member}] };
    }

    /// The books that are reserved.
    query loans() -> List<Loan> {
        state.loans
    }

    scenario twice {
        step reserve(book: "atlas", days: 1, member: "ada");
        step reserve(book: "atlas", days: 7, member: "ben") reason(reserved);
        expect { state.loans == [{book: "atlas", days: 1, member: "ada"}]; }
    }
}
