/// An intentional failure for the developer tool.
package counter;
layer world;

/// One press of a button.
domain counting;

/// Count clicks.
#[domain(counting)]
system Counter {
    state {
        clicks: Int = 0;
    }

    measure actions = state.clicks;

    operation press() {
        update {
            clicks: state.clicks + 1,
        }
    }

    /// Two clicks would be required.
    scenario needs-two {
        step press();
        expect {
            state.clicks == 2;
        }
    }

    /// One click suffices.
    scenario one {
        step press();
        expect {
            state.clicks == 1;
        }
    }
}
