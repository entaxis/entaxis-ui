spec 0.1

# The page of the synthetic screen Reviews.jsx, which guards a read through
# an optional reference of the model beside it (records/console-design.md
# D191): `gaps` is every gap in the order of the model, one with a reviewer
# and two without. As page.spec, it is library source in spec 0.1.

package records

use ui::{Argument, Page}

reviewsPage : Page {
    file = "reviews.html"
    title = "Reviews"
    language = "en"
    entry = reviews
    arguments = [reviewsPage_gaps]
}

reviewsPage_gaps : Argument {
    parameter = "gaps"
    form = Instances
}
