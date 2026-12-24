spec 0.1

# The page of the synthetic screen Board.jsx, which the reader writes as the
# component `board` of the package `records`, the one it is read into and
# this page declares (records/console-design.md D73). Its arguments give the
# entry's parameters the records of the model beside it (model.spec, package
# `gov`; records/page-values-design.md §2.2, D170): `board` one instance by
# its name, `milestones` and `gaps` every instance of their item type in the
# model's order. As console/page.spec, it is library source in spec 0.1: no
# JSX form writes a page.

package records

use ui::{Argument, Page}

boardPage : Page {
    file = "board.html"
    title = "Gaps and roadmap"
    language = "en"
    entry = board
    arguments = [boardPage_board, boardPage_milestones, boardPage_gaps]
}

boardPage_board : Argument {
    parameter = "board"
    form = Record
    record = "gov::roadmap"
}

boardPage_milestones : Argument {
    parameter = "milestones"
    form = Instances
}

boardPage_gaps : Argument {
    parameter = "gaps"
    form = Instances
}
