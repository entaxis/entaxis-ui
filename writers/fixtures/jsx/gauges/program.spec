systems 2

// The program behind the synthetic page Gauges.jsx, which a service built by
// Spec answers (records/console-design.md D227): what each gauge read, noted by
// an operation, and what follows from it. Without a gauge the shares are an empty
// list and the mean has no value, and while no gauge reads above 0 the division
// of the shares stops: the service then answers none for them.
package meters;

struct Reading { at: Int, value: Int }

struct Gauge { name: String, value: Int, points: List<Reading> }

struct Share { name: String, percent: Int }

system Station {
    state { readings: Map<String, List<Reading>> = {}; }

    let gauges: List<Gauge> = map(
        keys(state.readings),
        |name| Gauge {
            name: name,
            value: last(state.readings[name]).value,
            points: state.readings[name],
        },
    );
    let measured: Int = sum(map(let.gauges, |g| max(g.value, 0)));
    let shares: List<Share> = map(
        let.gauges,
        |g| Share {name: g.name, percent: idiv(max(g.value, 0) * 100, let.measured)},
    );
    let mean: Int = idiv(let.measured, len(let.gauges));
    let begun: Int? = if len(let.gauges) == 0 { null } else {
        min(map(let.gauges, |g| g.points[0].at))
    };

    operation note(gauge: String, at: Int, value: Int) {
        let before = if has(state.readings, gauge) { state.readings[gauge] } else { [] };
        update {
            readings: put(state.readings, gauge, append(before, Reading {at: at, value: value})),
        };
    }

    scenario measures {
        step note(gauge: "north", at: 1, value: 3);
        step note(gauge: "north", at: 2, value: -5);
        step note(gauge: "south", at: 2, value: 9007199254740993);
        expect {
            map(let.gauges, |g| g.value) == [-5, 9007199254740993];
            map(let.shares, |s| s.percent) == [0, 100];
            let.mean == 4503599627370496;
            let.begun == 1;
        }
    }
}

instance station { system: Station; }

Api api {}
