spec 0.3

// The model the synthetic page Levels.jsx shows (records/console-design.md
// D235): a kettle in three levels, each a system that refines a part of the
// one above, with quantities it rolls up and one it derives again, and two
// variants of the top. Its numbers are made up. The page writes none of them:
// the writer reads them where they are declared.
package kettle;

source plate {
    how: "authored";
    cite: "The rating plate of the kettle, made up for this page";
}

source leaflet {
    how: "authored";
    cite: "The leaflet of the two other kettles, made up for this page";
}

/// An electric kettle as a person sees it: what it takes, what it holds.
system Kettle {
    params {
        /// What it takes from the mains while it heats.
        #[unit(W), source(plate)]
        power: Number = 2200;
        #[unit(m3), source(plate)]
        volume: Number = 0.0017;
        #[unit(A)]
        standby: Number = 0.0006;
        #[source(plate)]
        colour: String = "steel";
    }
    part heater: Heater { power: 2200, area: 0.012 };
    /// A small one for a journey.
    variant travel {
        params: {power: 1000, volume: 0.0005};
    }
    /// A large one for an office, of the same power.
    variant office {
        params: {volume: 0.003, colour: "white"};
    }
    scenario takes-its-power {
        expect { params.power == parts.heater.params.power; }
    }
}

/// The part that heats, as the kettle knows it: a power on an area.
system Heater {
    params {
        #[unit(W)]
        power: Number = 2000;
        #[unit(m2)]
        area: Number = 0.01;
    }
}

/// The heater as a coil below a plate.
#[extends(Heater)]
system Element {
    refines {
        system: Kettle;
        part: heater;
        level: 1;
        roll_up: {power: sum, area: own};
    }
    params {
        #[unit(m2), source(plate)]
        area: Number = 0.0118;
    }
    part coil: Coil { power: 2100 };
    part lead: Coil { power: 40 };
}

/// A length of wire, as the element knows it.
system Coil {
    params {
        #[unit(W)]
        power: Number = 2000;
    }
}

/// The wire of the coil: its resistance on the voltage of the mains gives the
/// power of the coil again.
#[extends(Coil)]
system Wire {
    refines {
        system: Element;
        part: coil;
        level: 2;
        abstracts: {
            power: {expr: params.volts * params.volts / params.resistance, error: 0.05},
        };
    }
    params {
        #[unit(V), source(plate)]
        volts: Number = 230;
        #[unit(ohm)]
        resistance: Number = 24.8;
    }
}
