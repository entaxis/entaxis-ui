spec 0.1

# The page of the synthetic screen Bookshelf.jsx, which the reader writes as
# the component `bookshelf` of the package `filter`; it takes every book of
# the model beside it.

package filter

use ui::{Argument, Page}

bookshelfPage : Page {
    file = "filter.html"
    title = "Catalogue"
    language = "en"
    entry = bookshelf
    arguments = [bookshelfPage_books]
}

bookshelfPage_books : Argument {
    parameter = "books"
    form = Instances
}
