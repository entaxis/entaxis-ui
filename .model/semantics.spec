spec 0.3

// Semantics and accessibility: role, control, accessible name and marks.
// Source order is the reading order.
package ui;

// The role an assistive technology reads. A Meter is a measured value within
// its known range; Header, Footer, Main and Navigation are the landmarks of a
// page, its banner, its content information, its one main content and a set of
// links. A Brand is the brand of a page in its Header, the page's heading of
// level 1, which a branding overlay's brand fills with its name and logo. A
// Log is a polite live region whose new lines are read and old ones are not,
// the lines a run in the page writes.
#[seq(117)]
enum Role { Link, Button, Heading, Subheading, Paragraph, Code, Group, Collection, Dialog, Choice, Option, Field, Checkbox, Status, Image, Meter, Header, Footer, Main, Navigation, Brand, Log, Markdown }

// The behavior a control has (0.6.x UiControl, and NaturalField, DecimalField
// and DurationField, the fields whose value is a natural number, a decimal and
// a duration; IntegerField, the field of a whole number of spec-model/2's Int;
// OptionalField, a group whose value the person gives or leaves absent;
// ListField, a group of the items the person adds and removes; MapField, a
// group of the entries of distinct keys the person adds and removes;
// Disclosure, a group whose content shows while the person opens it by its
// label, closed at first; Menu, a disclosure of links that lies over what
// stands below it and closes when the person chooses one or clicks elsewhere;
// Summary, the first part of a Disclosure without a label, the texts and
// pictures the person opens it by; CodeEditor, a field of many lines of code
// whose value is its text, with the markers of a check drawn over it;
// CodeView, a block of lines of code shown with their highlight classes and a
// check's markers; Filtered, a group of rows and the filters that choose which
// of them show, Filter, a choice of one value of a facet of the rows, and
// FilterCount, the text that says how many rows show; CopyButton, a button that
// puts its value, a text, where the person can paste it from). Behavior belongs
// to the portable tree; a theme only changes its presentation.
#[seq(118)]
enum Control { Form, TextField, NaturalField, IntegerField, DecimalField, DurationField, Checkbox, SubmitButton, ActionButton, AccessNotice, Tabs, Tab, Dialog, Disclosure, Menu, Summary, Collection, Choice, Option, OptionalField, ListField, MapField, CodeEditor, CodeView, Filtered, Filter, FilterCount, CopyButton }

// The semantics of an element: its role, control, accessible name, the texts
// of the buttons of a list or a map that add and remove an entry (`addLabel`,
// `removeLabel`), the messages the runtime shows for the cases the control
// meets (`messages`), whether it is decorative, and the level of a heading.
// `accessibleName` names a Disclosure apart from its label, the summary it
// shows: a name that begins with the label and tells the disclosures of a list
// apart, such as an event's and its instance's. `level` binds a Natural from 1
// to 6, known when the page is built (a document's title is 1, a section one
// deeper than the section that holds it); without it a heading is level 1 and
// a subheading level 2 (0.6.x roles heading and subheading).
//
// The messages, by control, each code with the placeholders the runtime fills:
// a NaturalField `above` (`label`, `entry`, `limit`) for a number above the
// largest natural; a DecimalField `empty` (`label`), `negative`, `malformed`
// (`label`, `entry`), `fraction` (`label`, `entry`, `digits`) and `above`
// (`label`, `entry`, `limit`); a DurationField the same but `fraction`; an
// IntegerField `empty` (`label`), `malformed` (`label`, `entry`), `below` and
// `above` (`label`, `entry`, `limit`), a whole number outside -2^63 to 2^63 -
// 1; a ListField `item` (`label`, `position`), the name of an item in a
// message, and `missing` (`label`), an entry without its value; a MapField
// `key` and `value` (`label`, `position`), `missing` and `duplicate` (`label`,
// `key`, `earlier`, `later`), a key two entries hold; an OptionalField `value`
// (`label`) and `missing`; a CodeEditor `heading` (none), the heading of the
// list of its markers, `error`, `warning` and `note` (none), the names of the
// severities, and `marker` (`severity`, `line`, `column`, `message`), a marker
// in the list, its severity named by its message, and `changed` (`label`), the
// note that the data's text changed under the person's draft; a CodeView the
// same but `changed`; a TextField and a Choice `changed`, where they take
// their first text or option from the data; a FilterCount `shown` (`shown`, `total`), how many of the
// rows show; a CopyButton `copied` (none) and `refused` (`text`), what it says
// after a press, the second with the text it could not copy; a Table and a Collection `empty` (none), the line while it has no
// row or no entry; a Form the texts of its scope's `error`, as a Query's
// (ir.spec) and `timeout` (none) when no answer arrives within the use's
// timeout, and the texts of its `note`, `unknown` and `repeated` (none;
// live.spec). The label of a control is its accessible name; a part in an
// entry is named by its holder's message.
// The roles of the controls (controls.spec control_shape).
// Open: a decorative element has no role and no label, and a text, natural,
// integer, decimal or duration field, a form, a dialog, a choice, a menu and
// tabs have a label (every control has a role and a localized name). A
// disclosure has a label or a Summary, which the writer holds. Needs `present`
// and `absent` evaluated at check time.
// Open: a list and a map name the texts of their buttons that add and remove
// an entry, and only they do.
// Needs `present` evaluated at check time.
// Open: a name apart from the label belongs to a Disclosure.
// Needs `present` evaluated at check time; the writer holds it.
// The messages of the cases a control meets, each once, and of no other case.
// Open: a level belongs to a heading. Needs `present` evaluated at check
// time.
// Open: the level is a constant Natural from 1 to 6. Needs the value of
// a binding at check time.
#[undeclared]
fn headingLevel(level: Binding?) -> Bool;

#[seq(119)]
#[rules([
!(self.control == Control.Form || self.control == Control.Tabs || self.control == Control.Tab || self.control == Control.OptionalField || self.control == Control.ListField || self.control == Control.MapField || self.control == Control.Disclosure || self.control == Control.Menu || self.control == Control.Summary || self.control == Control.Filtered || self.control == Control.Filter) || self.role == Role.Group,
!(self.control == Control.Collection) || self.role == Role.Collection,
!(self.control == Control.Dialog) || self.role == Role.Dialog,
!(self.control == Control.Choice) || self.role == Role.Choice,
!(self.control == Control.Option) || self.role == Role.Option,
!(self.control == Control.TextField || self.control == Control.NaturalField || self.control == Control.IntegerField || self.control == Control.DecimalField || self.control == Control.DurationField || self.control == Control.CodeEditor) || self.role == Role.Field,
!(self.control == Control.CodeView) || self.role == Role.Code,
!(self.control == Control.Checkbox) || self.role == Role.Checkbox,
!(self.control == Control.SubmitButton || self.control == Control.ActionButton || self.control == Control.CopyButton) || self.role == Role.Button,
!(self.control == Control.AccessNotice || self.control == Control.FilterCount) || self.role == Role.Status,
!self.decorative || spec01::absent(self.role) && spec01::absent(self.label),
!(self.control == Control.TextField || self.control == Control.NaturalField || self.control == Control.IntegerField || self.control == Control.DecimalField || self.control == Control.DurationField || self.control == Control.CodeEditor || self.control == Control.CodeView || self.control == Control.Form || self.control == Control.Dialog || self.control == Control.Choice || self.control == Control.Tabs || self.control == Control.Tab || self.control == Control.Collection || self.control == Control.OptionalField || self.control == Control.ListField || self.control == Control.MapField || self.control == Control.Menu || self.control == Control.Filter) || spec01::present(self.label),
!(self.control == Control.Summary) || spec01::absent(self.label),
!(self.control == Control.ListField || self.control == Control.MapField) || spec01::present(self.addLabel) && spec01::present(self.removeLabel),
!(spec01::present(self.addLabel) || spec01::present(self.removeLabel)) || (self.control == Control.ListField || self.control == Control.MapField),
!spec01::present(self.accessibleName) || self.control == Control.Disclosure,
spec01::unique(self.messages),
spec01::unique(map(self.messages, |item| item.code)),
!(self.control == Control.NaturalField) || spec01::contains(map(self.messages, |item| item.code), "above"),
!(self.control == Control.DecimalField) || spec01::contains(map(self.messages, |item| item.code), "empty") && spec01::contains(map(self.messages, |item| item.code), "negative") && spec01::contains(map(self.messages, |item| item.code), "malformed") && spec01::contains(map(self.messages, |item| item.code), "fraction") && spec01::contains(map(self.messages, |item| item.code), "above"),
!(self.control == Control.DurationField) || spec01::contains(map(self.messages, |item| item.code), "empty") && spec01::contains(map(self.messages, |item| item.code), "negative") && spec01::contains(map(self.messages, |item| item.code), "malformed") && spec01::contains(map(self.messages, |item| item.code), "above"),
!(self.control == Control.IntegerField) || spec01::contains(map(self.messages, |item| item.code), "empty") && spec01::contains(map(self.messages, |item| item.code), "malformed") && spec01::contains(map(self.messages, |item| item.code), "below") && spec01::contains(map(self.messages, |item| item.code), "above"),
!(self.control == Control.ListField) || spec01::contains(map(self.messages, |item| item.code), "item") && spec01::contains(map(self.messages, |item| item.code), "missing"),
!(self.control == Control.MapField) || spec01::contains(map(self.messages, |item| item.code), "key") && spec01::contains(map(self.messages, |item| item.code), "value") && spec01::contains(map(self.messages, |item| item.code), "missing") && spec01::contains(map(self.messages, |item| item.code), "duplicate"),
!(self.control == Control.OptionalField) || spec01::contains(map(self.messages, |item| item.code), "value") && spec01::contains(map(self.messages, |item| item.code), "missing"),
!(self.control == Control.CodeEditor) || spec01::contains(map(self.messages, |item| item.code), "heading") && spec01::contains(map(self.messages, |item| item.code), "error") && spec01::contains(map(self.messages, |item| item.code), "warning") && spec01::contains(map(self.messages, |item| item.code), "note") && spec01::contains(map(self.messages, |item| item.code), "marker") && spec01::contains(map(self.messages, |item| item.code), "changed"),
!(self.control == Control.CodeView) || spec01::contains(map(self.messages, |item| item.code), "heading") && spec01::contains(map(self.messages, |item| item.code), "error") && spec01::contains(map(self.messages, |item| item.code), "warning") && spec01::contains(map(self.messages, |item| item.code), "note") && spec01::contains(map(self.messages, |item| item.code), "marker"),
!(self.control == Control.FilterCount) || spec01::contains(map(self.messages, |item| item.code), "shown"),
!(self.control == Control.CopyButton) || spec01::contains(map(self.messages, |item| item.code), "copied") && spec01::contains(map(self.messages, |item| item.code), "refused"),
all(self.messages, |m| self.control == Control.TextField || self.control == Control.Choice || self.control == Control.NaturalField || self.control == Control.IntegerField || self.control == Control.DecimalField || self.control == Control.DurationField || self.control == Control.ListField || self.control == Control.MapField || self.control == Control.OptionalField || self.control == Control.CodeEditor || self.control == Control.CodeView || self.control == Control.FilterCount || self.control == Control.CopyButton || self.control == Control.Collection || self.control == Control.Form),
all(self.messages, |m| !(self.control == Control.FilterCount) || m.code == "shown"),
all(self.messages, |m| !(self.control == Control.CopyButton) || (m.code == "copied" || m.code == "refused")),
all(self.messages, |m| !(self.control == Control.Collection) || m.code == "empty"),
all(self.messages, |m| !(self.control == Control.TextField || self.control == Control.Choice) || m.code == "changed"),
all(self.messages, |m| !(self.control == Control.NaturalField) || m.code == "above"),
all(self.messages, |m| !(self.control == Control.DecimalField) || (m.code == "empty" || m.code == "negative" || m.code == "malformed" || m.code == "fraction" || m.code == "above")),
all(self.messages, |m| !(self.control == Control.DurationField) || (m.code == "empty" || m.code == "negative" || m.code == "malformed" || m.code == "above")),
all(self.messages, |m| !(self.control == Control.IntegerField) || (m.code == "empty" || m.code == "malformed" || m.code == "below" || m.code == "above")),
all(self.messages, |m| !(self.control == Control.ListField) || (m.code == "item" || m.code == "missing")),
all(self.messages, |m| !(self.control == Control.MapField) || (m.code == "key" || m.code == "value" || m.code == "missing" || m.code == "duplicate")),
all(self.messages, |m| !(self.control == Control.OptionalField) || (m.code == "value" || m.code == "missing")),
all(self.messages, |m| !(self.control == Control.CodeEditor) || (m.code == "heading" || m.code == "error" || m.code == "warning" || m.code == "note" || m.code == "marker" || m.code == "changed")),
all(self.messages, |m| !(self.control == Control.CodeView) || (m.code == "heading" || m.code == "error" || m.code == "warning" || m.code == "note" || m.code == "marker")),
all(self.messages, |m| !(self.control == Control.Form) || (m.code == "http" || m.code == "httpText" || m.code == "httpEmpty" || m.code == "network" || m.code == "answer" || m.code == "input" || m.code == "timeout" || m.code == "unknown" || m.code == "repeated")),
!spec01::present(self.level) || self.role == Role.Heading,
headingLevel(self.level)
])]
struct Semantics {
    role: Role?;
    control: Control?;
    label: TextRuns?;
    addLabel: TextRuns?;
    removeLabel: TextRuns?;
    accessibleName: TextRuns?;
    #[default([])]
    messages: List<MessageText>;
    #[default(false)]
    decorative: Bool;
    level: Binding?;
}
