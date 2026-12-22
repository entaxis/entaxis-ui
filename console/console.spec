spec 0.3

package ui::console;

use ui;

// The console's two routes take their paths from the service's route table
// (spec docs/routes.md §8.4, records/console-design.md D160): each call
// gives the whole path, a type's `listPath` or an event's `firePath`, which
// the writer fills in when the page is built; nothing here names a path.
HttpRoutePlan listRoute {
    name: "instances";
    method: "GET";
    path: "{path...}";
}

HttpRoutePlan fireRoute {
    name: "fire";
    method: "POST";
    path: "{path...}";
    body: ["facts", "args", "out"];
    emptyRecords: ["facts", "out"];
    records: ["args"];
}

HttpUse instances {
    name: "instances";
    query: true;
    fields: ["path"];
    opening: false;
    route: listRoute;
    answer: "List<ui::ServiceInstance>";
    refresh: 2;
    after: [fire];
    unread: ["type"];
}

HttpUse fire {
    name: "fire";
    query: false;
    fields: ["path", "id", "event", "args"];
    opening: false;
    route: fireRoute;
    answer: "ui::TraceLine";
    timeout: 10;
}

// The same list and step on spec-service/4 (spec docs/build.md §5.1), the
// API of a service built from spec-model/2: an instance with its lifecycle,
// params, state, lets and the operations it admits, values and bodies of
// spec-model/2, and the trace line of contracts §4 (On spec-model/2). A
// console built from a model of spec-model/2 reads these (ui::ServiceType
// model, records/spec-0.3.md), on the same two routes, each call giving
// the whole path.
HttpUse instances4 {
    name: "instances4";
    query: true;
    fields: ["path"];
    opening: false;
    route: listRoute;
    answer: "List<ui::ServiceInstance4>";
    refresh: 2;
    after: [fire4];
    unread: ["type"];
    values: ui::ValueModel.SpecModel2;
}

HttpUse fire4 {
    name: "fire4";
    query: false;
    fields: ["path", "id", "event", "args"];
    opening: false;
    route: fireRoute;
    answer: "ui::TraceLine4";
    timeout: 10;
    values: ui::ValueModel.SpecModel2;
}

Action fireEvent4 {
    name: "fireEvent4";
    parameters: [pathInput, idInput, eventInput, argsInput];
    transport: fire4;
}

Action fireEvent {
    name: "fireEvent";
    parameters: [pathInput, idInput, eventInput, argsInput];
    transport: fire;
}

Parameter pathInput {
    name: "path";
    valueType: "Text";
}

Parameter idInput {
    name: "id";
    valueType: "Text";
}

Parameter eventInput {
    name: "event";
    valueType: "Text";
}

Parameter argsInput {
    name: "args";
    valueType: "Map<Text, Value>";
}
