/// A public, finite library for comparing targets. Each operation has one owner.
package ui-books;
use entaxis-ui-kit, entaxis-ui-author, entaxis-ui-compose, entaxis-ui-jsx;

/// The catalog contains two works and no private fields.
domain circulation;

/// Stable identities are independent of titles.
enum Work { north, south }

/// The same values identify the available options.
enum Availability { available, loaned }

/// Public labels for one scalar state field.
fn availability(work: Work) -> entaxis-ui-compose::NodeBinding {
    {
        props: {
            display: {
                field: "catalog." + work,
                captions: {available: "Available", loaned: "On loan"},
            },
        },
    }
}

/// Each button carries its own stable row argument.
fn open_work(work: Work) -> entaxis-ui-compose::NodeBinding {
    {props: {intent: {does: "edit", args: {book: work}}}}
}

/// The tree and the model are shared by every target.
fn library_view() -> entaxis-ui-compose::BoundView {
    let source = kit_components() + jsx_components("ui-books");
    let page = jsx_project(
        jsx_catalog(source, "Books"),
        "Books",
        {},
        {layouts: [], hosts: [], includes: {}},
    );
    let cancel = {does: "cancel"};
    {
        name: "Books",
        page: page,
        nodes: {
            north: availability("north"),
            south: availability("south"),
            editNorth: open_work("north"),
            editSouth: open_work("south"),
            editor: {props: {display: {field: "editing"}, intent: cancel}},
            dialogTitle: {
                props: {
                    display: {
                        field: "editing",
                        captions: {
                            "": "Edit book",
                            north: "Northanger Abbey",
                            south: "South Sea Tales",
                        },
                    },
                },
            },
            form: {props: {intent: {does: "save"}}},
            status: {
                props: {display: {field: "draft"}, intent: {does: "choose", selection: "status"}},
            },
            discard: {props: {intent: cancel}},
        },
    }
}

/// Selecting a new status changes a draft. Only Save changes the catalog.
#[domain(circulation)]
system Library {
    state {
        catalog: Map<String, Availability> = {north: "available", south: "loaned"};
        editing: String = "";
        draft: Availability = "available";
    }

    invariant sorted(keys(state.catalog)) == ["north", "south"];
    invariant state.editing == "" || has(state.catalog, state.editing);
    invariant state.editing != "" || state.draft == "available";

    operation edit(book: Work) {
        require state.editing == "" else busy;
        update {
            editing: book,
            draft: state.catalog[book],
        }
    }

    operation choose(status: Availability) {
        require state.editing != "" else closed;
        update {
            draft: status,
        }
    }

    operation save() {
        require state.editing != "" else closed;
        update {
            catalog: put(state.catalog, state.editing, state.draft),
            editing: "",
            draft: "available",
        }
    }

    operation cancel() {
        require state.editing != "" else closed;
        update {
            editing: "",
            draft: "available",
        }
    }

    scenario change {
        step edit(book: "north") expect { state.editing == "north" && state.draft == "available"; };
        step choose(status: "loaned") expect {
            state.draft == "loaned" && state.catalog.north == "available";
        };
        step save() expect {
            state.catalog == {north: "loaned", south: "loaned"} && state.editing == "";
        };
        step edit(book: "south") expect { state.draft == "loaned" && state.editing == "south"; };
        step choose(status: "available");
        step save() expect { state.catalog == {north: "loaned", south: "available"}; };
    }

    scenario discard {
        step choose(status: "loaned") refused(closed);
        step save() refused(closed);
        step cancel() refused(closed);
        step edit(book: "south");
        step edit(book: "north") refused(busy);
        step choose(status: "available");
        step cancel() expect {
            state.catalog == {north: "available", south: "loaned"} && state.editing == "";
        };
        step edit(book: "south") expect { state.draft == "loaned"; };
        step cancel() expect { state.draft == "available" && state.editing == ""; };
    }

    property safe {
        formula: "AG invariants";
    }

    explore {
        depth: 12;
        seed: 104729;
    }
}

/// Each edition owns its layout once, including the initially closed editor.
component Books() {
    <Stack id="books">
      <Heading id="title">Books</Heading>
      <Collection id="catalog" label="Library">
        <Card id="first">
          <Subheading id="firstTitle">Northanger Abbey</Subheading>
          <AccessNotice id="north">Available</AccessNotice>
          <ActionButton id="editNorth">Edit Northanger Abbey</ActionButton>
        </Card>
        <Card id="second">
          <Subheading id="secondTitle">South Sea Tales</Subheading>
          <AccessNotice id="south">On loan</AccessNotice>
          <ActionButton id="editSouth">Edit South Sea Tales</ActionButton>
        </Card>
      </Collection>
      <Dialog id="editor" label="Edit book">
        <Form id="form" label="Circulation">
          <Subheading id="dialogTitle">Edit book</Subheading>
          <Choice id="status" label="Status">
            <Option id="available">Available</Option>
            <Option id="loaned">On loan</Option>
          </Choice>
          <Inline id="buttons">
            <ActionButton id="discard">Cancel</ActionButton>
            <SubmitButton id="save">Save</SubmitButton>
          </Inline>
        </Form>
      </Dialog>
    </Stack>
}
