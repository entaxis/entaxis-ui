# Expected units of the kit

The twenty-nine `.spec` files here are the expected answer of the JSX reader `jsx` to the components of `kit/` (records/console-design.md §3.6, D19, D51 to D54, D57, D76): one spec 0.1 unit per component, the instance `kit<Name>` in the lowering and naming of §3 and D26 to D30. They declare the package `ui::kit` (D73). They are the tests' expectations and the kit the console's package installs (`console/.spec`, `spec install console`).

- `writers/ui-reader/tests/kit.rs` sends the kit as `spec read` does (sorted, named `kit/<Name>.jsx`) and requires these files byte for byte. A run also writes the reader's answer to `build/writers/kit-units/` for review.
- `writers/ui-web/tests/console.rs` and `writers/spec-ui/tests/protocol.rs` take them, beside the console's units of `writers/fixtures/console/`, as the kit of the console's build that the writer `ui-web` renders (records/console-design.md D36).
- The units were captured from the reader's answer and reviewed against the 0.6.x kit as records/ir-mapping.md maps it (root kind, role, control, variant, `label`), with the controls of IR-6 (`name`, `required`, `value`), NaturalField, and DecimalField and DurationField (D76).
- Checked with the spec command line at 0078078: `spec read jsx kit --with .model --option package=ui::kit` writes them unchanged (`read jsx: 29 units, 394 declarations; coverage 359 mapped, 29 as comments, 0 refused`); with `.model/` alone and with the console's units they check with 0 errors and the 66 open obligations of `.model/`; `spec fmt --check` finds them canonical.
