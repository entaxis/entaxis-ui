spec 0.1

# A page of the screen Board.jsx whose argument of form Record names an
# instance of another type than its parameter's, a milestone where a board
# is taken (records/page-values-design.md §4.2, D170): the writer refuses
# it by the argument, the name and both types. A test checks it in place of
# ../page.spec.

package records

use ui::{Argument, Page}

boardPage : Page {
    file = "board.html"
    title = "Gaps and roadmap"
    entry = board
    arguments = [boardPage_board, boardPage_milestones, boardPage_gaps]
}

boardPage_board : Argument {
    parameter = "board"
    form = Record
    record = "gov::firstPage"
}

boardPage_milestones : Argument {
    parameter = "milestones"
    form = Instances
}

boardPage_gaps : Argument {
    parameter = "gaps"
    form = Instances
}
