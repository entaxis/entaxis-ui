spec 0.3

// The page of the synthetic screen Counter.jsx, whose drawing is made by the
// script counter.js in a frame of its own. The page and the drawing show the
// same three kettles, a system of writers/fixtures/jsx/levels/model.spec and
// its two variants, and neither types a value.
package counter;

use ui;

Page counterPage {
    file: "counter.html";
    title: "Kettles on a counter";
    language: "en";
    mode: ui::ThemeMode.System;
    entry: counter;
    arguments: [counterPage_kettles];
}

Argument counterPage_kettles {
    parameter: "kettles";
    form: ui::ArgumentForm.Declared;
    declared: [counterPage_kettle, counterPage_travel, counterPage_office];
}

Declared counterPage_kettle {
    key: "kettle";
    system: "kettle::Kettle";
    parameters: [counterPage_volume, counterPage_colour];
}

Declared counterPage_travel {
    key: "travel";
    system: "kettle::Kettle";
    variant: "travel";
    source: "leaflet";
    parameters: [counterPage_volume, counterPage_colour];
}

Declared counterPage_office {
    key: "office";
    system: "kettle::Kettle";
    variant: "office";
    source: "leaflet";
    parameters: [counterPage_volume, counterPage_colour];
}

ParameterPick counterPage_volume { parameter: "volume"; label: "Volume"; }

ParameterPick counterPage_colour { parameter: "colour"; label: "Colour"; }
