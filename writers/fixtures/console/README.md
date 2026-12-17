# Expected units of the console screens

The seven `.spec` files here are the expected answer of the JSX reader `jsx` to the screens of `console/screens/` (records/console-design.md §1.2): one spec 0.1 unit per screen, in the lowering and naming of §3. They are the tests' expectations, not reader output in the product: `spec read jsx console/screens --with .model --with console/console.spec --with <the kit's units> --out <dir>` writes the product's units under `build/`, and nothing here is read by a build.

- `writers/ui-reader/tests/console.rs` sends the screens as `spec read` does (sorted, named `console/screens/<Screen>.jsx`) and requires these files byte for byte. A run also writes the reader's answer to `build/writers/console-units/` for review.
- The units were captured from the reader's answer and reviewed against §3.3, §3.4 and the excerpt of §2.6: its 24 instances are equal here, except `typeView_n0_children`, which lists all three collections where the excerpt shows the first, and `eventForm_n0_submit`, which states `concurrency = Exclusive` as §3.3 lowers it.
- Checked with the spec command line at d871e02: `spec check .model console/console.spec console/page.spec writers/fixtures/console writers/fixtures/kit` reports 0 errors, 0 warnings and 69 open obligations, those of `.model/` alone; `spec fmt --check` finds them canonical.

The kit components the screens call (`kitStack`, ...) are the reader's units of `kit/` (§3.6), whose expected answer is `writers/fixtures/kit/`; no stub stands in for them.

`writers/fixtures/jsx/refusals/` holds one input per refused construct and `expected.tsv`: file, coverage kind, class, byte range (half-open, UTF-8) and reason. `jsx-syntax` refuses each once at that range; the reader answers it as one refused coverage entry and one diagnostic `jsx-<class>`, an error but for out-of-scope, a note. The rows named `call` and `file` are the reader's: a tag no input or kit declares, an input that is not a component file.

`writers/fixtures/jsx/parameters/` holds three synthetic components, two without `args` and one with the plain-value parameter `title: Text` (D44). `writers/ui-reader/tests/parameters.rs` requires the reader's answer to be `writers/fixtures/parameters/` byte for byte and writes it to `build/writers/parameters-units/` for review. Those units were captured from the reader and reviewed against §3.3; `spec check .model writers/fixtures/kit writers/fixtures/parameters` reports 0 errors, 0 warnings and the 69 open obligations of `.model/`, and `spec fmt --check` finds them canonical.
