spec 0.3

// The page of the synthetic screen Kettles.jsx, whose entry takes a system of
// writers/fixtures/jsx/levels/model.spec and its two variants as the model
// declares them (records/console-design.md D235). The page names the params
// and what to call them, and types no value.
package kettles;

use ui;

Page kettlesPage {
    file: "kettles.html";
    title: "Three kettles";
    language: "en";
    entry: kettles;
    arguments: [kettlesPage_kettles];
}

Argument kettlesPage_kettles {
    parameter: "kettles";
    form: ui::ArgumentForm.Declared;
    declared: [kettlesPage_kettle, kettlesPage_travel, kettlesPage_office];
}

Declared kettlesPage_kettle {
    key: "kettle";
    system: "kettle::Kettle";
    parameters: [kettlesPage_power, kettlesPage_volume, kettlesPage_standby, kettlesPage_colour];
}

Declared kettlesPage_travel {
    key: "travel";
    system: "kettle::Kettle";
    variant: "travel";
    source: "leaflet";
    parameters: [kettlesPage_power, kettlesPage_volume, kettlesPage_standby, kettlesPage_colour];
}

Declared kettlesPage_office {
    key: "office";
    system: "kettle::Kettle";
    variant: "office";
    source: "leaflet";
    parameters: [kettlesPage_power, kettlesPage_volume, kettlesPage_standby, kettlesPage_colour];
}

ParameterPick kettlesPage_power { parameter: "power"; label: "Power"; }

ParameterPick kettlesPage_volume { parameter: "volume"; label: "Volume"; }

ParameterPick kettlesPage_standby { parameter: "standby"; label: "Current while it waits"; }

ParameterPick kettlesPage_colour { parameter: "colour"; }
