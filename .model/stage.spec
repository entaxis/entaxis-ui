spec 0.3

// What an element of kind Stage shows: a drawing that a script of the project
// makes, such as a view in three dimensions that a reader turns. The page says
// the same in text without it, so a reader who gets no drawing misses nothing.
//
// The script is not trusted. It runs in a worker inside a frame of an origin of
// its own: it reaches no part of the page, sends no request, stores nothing and
// sees no document. It gets a canvas and one value when it starts, and what the
// reader does over the canvas after that. It can ask for one thing, that the
// page goes to one of the entries the page named for it.
package ui;

// A drawing. `script` is a resource of placement Product that the build ships,
// a classic script of a worker in UTF-8, whose text a writer's request
// carries. `value` binds what the script gets, known when the page is built: a
// text, a number, a Boolean, a record or a list of them. The page holds all of
// it, each field of a record as well, also one that no element shows: a page for
// the public gives the drawing a record made for it. `about` says what the
// drawing shows and stands above it, also where nothing is drawn. `stop` names
// the button that ends the script; the picture stays as it is then.
// `entries` binds the things the drawing lets a reader choose, a list known
// when the page is built of texts or of records that declare their identity,
// and `within` is the ID of the element of the page that repeats them. A thing
// the reader chooses in the drawing takes them to the first element that the
// repetition holds for it, as a link there does, and the drawing hears of an
// entry the reader goes to on the page. A thing without an element there is
// refused, so the drawing offers nothing the page does not say.
#[seq(164)]
#[rules([
spec01::present(self.entries) == spec01::present(self.within)
])]
struct Drawing {
    script: std::core::Resource;
    value: Binding?;
    about: TextRuns;
    stop: TextRuns;
    entries: Binding?;
    within: TextRuns?;
}
