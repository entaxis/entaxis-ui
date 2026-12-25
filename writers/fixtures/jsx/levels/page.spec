spec 0.3

// The page of the synthetic screen Levels.jsx, whose entry takes what the model
// beside it declares (records/console-design.md D235): `levels` three systems
// as levels, `travel` one system with the values of a variant. The page names
// the params and what to call them, and types no value.
package levels;

use ui;

Page levelsPage {
    file: "levels.html";
    title: "The levels of a kettle";
    language: "en";
    entry: levels;
    arguments: [levelsPage_levels, levelsPage_travel];
}

Argument levelsPage_levels {
    parameter: "levels";
    form: ui::ArgumentForm.Declared;
    declared: [levelsPage_kettle, levelsPage_element, levelsPage_wire];
}

Declared levelsPage_kettle {
    key: "kettle";
    system: "kettle::Kettle";
    parameters: [levelsPage_power, levelsPage_volume, levelsPage_standby, levelsPage_colour];
}

Declared levelsPage_element {
    key: "element";
    system: "kettle::Element";
    parameters: [levelsPage_area];
}

Declared levelsPage_wire {
    key: "wire";
    system: "kettle::Wire";
    parameters: [levelsPage_volts, levelsPage_resistance];
}

Argument levelsPage_travel {
    parameter: "travel";
    form: ui::ArgumentForm.Declared;
    declared: [levelsPage_small];
}

Declared levelsPage_small {
    key: "small";
    system: "kettle::Kettle";
    variant: "travel";
    source: "leaflet";
    parameters: [levelsPage_power, levelsPage_volume, levelsPage_standby];
}

ParameterPick levelsPage_power { parameter: "power"; label: "Power"; }
ParameterPick levelsPage_volume { parameter: "volume"; label: "Volume"; }
ParameterPick levelsPage_standby { parameter: "standby"; label: "Current while it waits"; }
ParameterPick levelsPage_colour { parameter: "colour"; }
ParameterPick levelsPage_area { parameter: "area"; label: "Area of the plate"; }
ParameterPick levelsPage_volts { parameter: "volts"; label: "Voltage"; }
ParameterPick levelsPage_resistance { parameter: "resistance"; label: "Resistance"; }
