spec 0.3

// The transport of the synthetic screen Gauges.jsx: GET api/stations/{id}, an
// instance of the system beside this file as the service of Spec answers it,
// every 2 s (records/console-design.md D227).
use ui;

HttpRoutePlan stationRoute {
    name: "station";
    method: "GET";
    path: "api/stations/{id}";
}

HttpUse stationRead {
    name: "station";
    query: true;
    fields: ["id"];
    opening: false;
    route: stationRoute;
    answer: "meters::Station";
    refresh: 2;
    values: ui::ValueModel.SpecModel2;
}
