spec 0.1

# The page of the synthetic screen Borrowed.jsx, which the reader writes as
# the component `borrowed` of the package `rows`; it takes every loan of the
# model beside it.

package rows

use ui::{Argument, Page}

borrowedPage : Page {
    file = "rows.html"
    title = "Borrowed books"
    language = "en"
    entry = borrowed
    arguments = [borrowedPage_loans]
}

borrowedPage_loans : Argument {
    parameter = "loans"
    form = Instances
}
