spec 0.1

# The type the synthetic StateList.jsx takes for its parameter `machine`:
# the states of a machine and its initial one. Hand-written spec 0.1, as the
# trace page's transport is; the reader resolves the screen's names against
# it (`--with`, records/console-design.md D62).
type Machine {
    states : List<Text> = []
    initial : Text = ""
}
