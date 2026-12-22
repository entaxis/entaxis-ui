# Entaxis UI

**A specification for portable, verifiable user interfaces**

| Field | Value |
|---|---|
| Status | Product design · 13 December 2026 |
| Repository | [entaxis/entaxis-ui](https://github.com/entaxis/entaxis-ui) |
| Proposed logical identity | `entaxis:ui/1` |
| First consumer | [Entaxis tutorial](https://github.com/entaxis/tutorial) |
| Initial realizations | Static web and headless semantics |
| Portability test | One interactive view shared by the web and SwiftUI |
| Delivery | [Product roadmap and evidence requirements](.model/plan/roadmap.spec) |

A reader follows a chapter link on the web. A native app opens the same chapter in its navigation stack. A test asks which chapter the link opens. **One specification should answer all three questions.** The visual arrangement can adapt to each platform. The chapter identity, visible words, reading order and destination must survive every realization.

Entaxis UI gives a system an explicit interface. A view projects permitted state into content, layout and available interactions. A realization maps that projection onto a platform. Evidence records what the realization actually did.

Entaxis UI is the portable interface library. Entaxis Web combines the kit, the web target and application services. UI Studio provides inspection and scenario tools. The [delivery plan](.model/plan/roadmap.spec) tracks implementation and conformance. The examples below describe the design. See the [review](records/review.md) for verified behavior on each target.

## Contents

1. [Scope and starting point](#1-scope-and-starting-point)
2. [A chapter card from source to output](#2-a-chapter-card-from-source-to-output)
3. [Architecture and ownership](#3-architecture-and-ownership)
4. [Authoring and content](#4-authoring-and-content)
5. [Intermediate representation and identity](#5-intermediate-representation-and-identity)
6. [Layout semantics](#6-layout-semantics)
7. [Appearance, accessibility and adaptation](#7-appearance-accessibility-and-adaptation)
8. [State, operations and failure](#8-state-operations-and-failure)
9. [Realization contracts](#9-realization-contracts)
10. [Editing, diagnostics and evolution](#10-editing-diagnostics-and-evolution)
11. [Evidence and conformance](#11-evidence-and-conformance)
12. [Delivery and open decisions](#12-delivery-and-open-decisions)

## 1. Scope and starting point

The current tutorial already separates content, composition, rendering and inspection. Its chapter card mixes three decisions in one component. The chapter is a destination, its information appears in a certain order, and a browser represents it as an anchor inside a list item. Only the last decision requires HTML.

A chapter card shows how the library separates intent from presentation. The web target preserves the published link. The headless target checks the same content and destination without parsing HTML.

### Existing evidence

| Public source | Observation | Consequence for the design |
|---|---|---|
| [Organization profile](https://github.com/entaxis) and [graduation criteria](https://github.com/entaxis/.github/blob/main/GRADUATION.md) | Systems have explicit boundaries, dependencies and evidence. | Track maturity and conformance independently of repository location. |
| [Language distribution](https://github.com/entaxis/entaxis) | The release includes the language tool, realization tool and catalog. Implementation source is unpublished. | Verify compiler extension points before adding syntax or committing to a plugin interface. |
| [Tutorial pages](https://github.com/entaxis/tutorial/blob/main/spec/pages.spec) | Typed records supply JSX components. The file documents limitations in formatting and reference tracking. | Preserve the content model. Include tooling in the acceptance criteria. |
| [Tutorial design](https://github.com/entaxis/tutorial/blob/main/spec/design.spec) | The theme supplies color values and checks contrast. Stylesheet rules also live in CSS. | Reuse the token values and checks. Migrate individual layout decisions as fixtures cover them. |
| [Production](https://github.com/entaxis/tutorial/blob/main/spec/tutorial.spec) and [rendering](https://github.com/entaxis/tutorial/blob/main/spec/tutorial/render.spec) | Production composes typed pages. The renderer assembles document, stylesheet, icon and script files. | Introduce a UI component inside the existing renderer and preserve its file map. |

These links describe the public baseline. Implementation work begins by pinning a tutorial commit and matching tool release. The public examples establish observable behavior only. They leave the internal representation of JSX open.

### Scope boundaries

The portable core owns component contracts, layout intent, content order, styling tokens, accessibility semantics and interaction bindings. It also owns diagnostics and the observations a target must expose for tests.

The host system owns domain state, authorization, operations and durable effects. The application supplies routes, localized messages, approved assets and session policy. Targets own font measurement, drawing, native widgets and input delivery.

The first release excludes arbitrary embedded scripts in portable views, a general constraint solver, a new business-logic language, rich document pagination, a visual editor and full application generation. Existing HTML components can continue to serve prose and platform-specific features. A portable component must declare any dependence on a target extension.

**Success means behavioral portability.** Differences in font metrics, line breaks and native control appearance are expected. Losing a label, changing a destination, hiding a required action or placing siblings in a different reading order is a defect.

## 2. A chapter card from source to output

Keep the existing `ChapterCard` record. The tutorial adapter resolves its chapter ID through an application route table. The web entry for that ID points to the existing `href`. Reject an unmapped ID or a disagreement between the table and the supplied link at build time.

The following JSX illustrates the design vocabulary. All code in this document is design notation unless explicitly described as existing code.

```jsx
component ChapterLink(c: ChapterCard) {
    <Link id="open" destination={chapter(c.id)} label={c.title}>
        <Column width="fill" gap={space.sm} padding={space.lg}>
            <Text variant="label">{c.number}</Text>
            <Text variant="title">{c.title}</Text>
            <Text variant="body">{c.lead}</Text>
            <Text variant="secondary">{c.minutes}</Text>
        </Column>
    </Link>
}
```

The enclosing list owns list membership and gives each instance the key `c.id`. A standalone card can therefore appear outside a list. The visual title is text. A parent that needs a document heading supplies an explicit heading level. The link has one focus stop, a title as its accessible name and supplemental text available in reading order.

For an illustrative chapter with ID `state`, title “The state space” and destination `state.html`, the static target could emit this fragment.

```html
<li>
  <a class="ui-chapter" href="state.html" aria-label="The state space">
    <span class="ui-number">04</span>
    <span class="ui-title">The state space</span>
    <span class="ui-lead">Explore reachable states.</span>
    <span class="ui-meta">6 min</span>
  </a>
</li>
```

The target fused the column into the link. It may do this only if layout, focus, accessible relationships and source tracing are preserved. The surrounding list produced the list item. The static fragment requires no script.

The headless target produces a semantic observation. This example omits provenance fields for readability.

```json
{
  "instance": ["chapters", "state", "open"],
  "role": "link",
  "name": "The state space",
  "content": ["04", "The state space", "Explore reachable states.", "6 min"],
  "destination": {"route": "chapter", "id": "state"},
  "available": true
}
```

The first acceptance test compares both outputs against independently specified values. Activating the browser link must load the expected document. The headless observation alone cannot establish that the generated URL works.

## 3. Architecture and ownership

```mermaid
flowchart TD
    A["Entaxis components"] --> B["Resolve names and types"]
    B --> C["Portable view IR"]
    C --> D["Evaluate bindings"]
    S["Permitted state and environment"] --> D
    D --> E["Resolved view tree"]
    E --> F["Headless observations"]
    E --> G["Static web output"]
    C --> H["Interactive target compiler"]
    H --> I["Web or native application"]
    I --> J["Observed behavior"]
    F --> K["Conformance checks"]
    G --> K
    J --> K
```

The compiler keeps a **view definition** and a **resolved instance** separate. A definition retains loops, decisions and action references. An instance records the result for a particular input and state revision. Compiling only an instance would freeze an interactive screen at build time. Shipping a complete domain model to evaluate a single label would expose unnecessary state.

### Dependency rules

| Logical unit | Owns | Permitted dependencies |
|---|---|---|
| UI model | Vocabulary, identity, constraints, capability names | Shared Entaxis value and type facilities |
| Authoring adapter | Component resolution, type checks, source maps | UI model and host language interfaces |
| Projection | Pure binding evaluation and instance construction | UI model, bounded expression evaluator, supplied snapshot |
| Interaction adapter | Event validation and operation dispatch | Explicit host operation contracts and UI model |
| Target | Platform mapping, artifacts and observation adapter | UI model and platform facilities |
| Conformance suite | Inputs, expected observations and comparison rules | Public contracts and test drivers |

Use the smallest number of packages needed to enforce these boundaries. A target may depend on the portable model. The model must remain buildable without target packages. Cross-target tests must read expected results from fixtures independent of the target under test.

### Integration decision

1. Inspect how the host resolves component tags, types component results and represents JSX children before rendering. Check how source spans, formatting, references and package exports work.
2. If typed construction is available, implement the UI vocabulary as library constructors and a thin JSX adapter. Preserve existing HTML component behavior.
3. If JSX immediately produces strings, begin with typed constructors returning structured data. Demonstrate both initial targets through those constructors. Propose a separate host-language change for typed JSX only after that experiment.
4. Never recover the portable tree by parsing generated HTML. That step has already discarded component identity, abstract routes and unevaluated bindings.

The reference path must work without assuming a new command in `entaxis-realize`. A future integration can expose the same functions once its extension contract is established.

## 4. Authoring and content

The authoring rule is short. **The tag identifies the component. Attributes configure it. Its body supplies ordered content.** The host language owns expressions, names and types. JSX is one surface over the model.

| Form | Meaning |
|---|---|
| `<Text>Hello</Text>` | One literal text run |
| `<Text>{user.name}</Text>` | One typed text binding |
| `<Text>Hello, {user.name}!</Text>` | Ordered literal, binding and punctuation |
| `<Button onPress={save}>Save</Button>` | One text label and a typed action reference |
| `<Image source={cover} alt={title}/>` | A leaf with explicit alternative text |
| `<Row><Icon decorative={true}/><Text>Saved</Text></Row>` | Two visual children, one meaningful text element |

A component declares its props, allowed slots, cardinalities and result kind. A string in a label slot becomes a text run. A string directly inside a layout container is an error with a suggested `Text` wrapper. A text run cannot contain a layout container. A button or link cannot contain another interactive control. Editors should diagnose violations at the nearest invalid child.

Preserve deliberate spaces around inline bindings. Discard indentation-only lines between structural children. Normalize source line endings to LF. Require explicit whitespace expressions where a line break or leading space is significant. Localized messages preserve their own whitespace and use named typed arguments so translators can reorder phrases. User values enter targets as data and receive context-appropriate escaping.

### Named slots

```jsx
<Dialog label={messages.confirmTitle}>
    <Slot name="header"><Heading level={2}>{messages.confirmTitle}</Heading></Slot>
    <Slot name="body"><Text>{messages.confirmBody}</Text></Slot>
    <Slot name="actions">
        <Button onPress={cancel}>{messages.cancel}</Button>
        <Button onPress={confirm}>{messages.confirm}</Button>
    </Slot>
</Dialog>
```

Here the dialog declares one header, one body and an ordered sequence of actions. The component decides where slots appear. Slot expressions resolve in the caller's scope. Reject duplicate singleton slots, unknown slots and missing required content. An omitted optional slot consumes no space. Named slots are a later extension to the chapter-card subset.

### Dynamic composition

Conditionals and repetition lower to explicit branches and keyed collections. Evaluate only the chosen branch. A repeated stateful or actionable node requires a stable key unique among its siblings. Reject duplicate keys before committing the new tree. An absent branch contributes no item or gap. Bound recursion and collection expansion with declared resource limits. Report a limit violation with the source path and preserve the previous valid view.

## 5. Intermediate representation and identity

The intermediate representation (IR) is the typed contract between authoring and realization. Its logical schema is independent of serialization. Prefer existing Entaxis types and canonical encoding where they meet these requirements.

```text
Module       = { schema, features, imports, components, routes, themes }
Component    = { symbol, parameters, slots, resultKind, body }
Body         = Element | Call | TextRuns | Choose | Repeat | SlotRef
Element      = { nodeId, kind, props, layout, appearance, semantics,
                 events, children }
Call         = { nodeId, componentRef, arguments, slots }
TextRuns     = List<Literal | Binding | Message>
Choose       = { predicate, thenBody, elseBody }
Repeat       = { collection, itemSymbol, key, body }
Binding      = { expressionRef, resultType, dependencies }
EventBinding = { event, actionRef, arguments, concurrency }
Instance     = { path, kind, values, children, actions, stateRevision }
```

A reference resolves to a typed symbol or a validated expression in a declared environment. Portable expressions are pure, bounded and deterministic for their inputs. Calls to clocks, networks, random generators and ambient host code are excluded. Time, locale and other environmental values enter as named inputs. Types that cannot be represented on a requested target fail target validation.

### Three kinds of identity

| Identity | Lifetime | Use |
|---|---|---|
| Definition ID | Across source revisions | Editing, diagnostics, semantic differences |
| Instance path | Across updates while a keyed instance survives | Focus, local state, event routing |
| Platform handle | One target process or document | DOM, native widget or test-driver lookup |

Use a component-qualified local ID for addressable definitions. Require explicit IDs for editable anchors, action owners, focus targets and persistent local state. Anonymous static nodes may receive generated IDs with no cross-edit stability guarantee. A collection instance path contains the parent path, invocation ID, typed item key and local ID. Preserve typed segments to distinguish integer 1 from string “1”. Neither a translated title nor a sibling index is a stable key.

A reorder preserves keyed state. Removing an instance disposes its transient state and invalidates outstanding instance handles. Recreating the same path allocates a fresh generation so late responses cannot update a replacement. A focus target that disappears moves to a declared fallback, then to the nearest surviving focusable ancestor, then to the view entry point.

### Canonicalization and provenance

Resolve imports, expand defaults, normalize equivalent units and assign stable symbol references before computing a semantic digest. Preserve ordered children and text runs. Sort unordered maps by the host canonical ordering. Reject non-finite quantities, unresolved symbols and cyclic token dependencies. Keep source locations, comments, timestamps and machine paths outside the semantic digest.

Maintain a separate source map from definition IDs to source spans and from target artifacts back to instance paths. Record the schema version, dependency digests, selected feature set, compiler version, target profile and asset digests in the build manifest. Distinguish the definition digest from a build digest that includes target configuration. A formatting-only change may update the source map without changing the definition digest.

## 6. Layout semantics

A parent offers bounds on two axes. A child reports a preferred extent under those bounds. The parent allocates actual space and places children. Text may need measurement again after width allocation. A conforming target can use any algorithm that satisfies the observable rules below.

### Primitives

| Primitive | Contract |
|---|---|
| Row | Place children in source order along the inline axis, starting at logical start. |
| Column | Place children in source order along the block axis. |
| Stack | Share one content rectangle. Paint later children above earlier ones. |
| Grid | In a later profile, place items in declared tracks with explicit span and gap rules. |
| Flow | In a later profile, compose paragraphs and inline runs using host text conventions. |
| Scroll | Offer a bounded viewport with an explicitly scrollable axis. |

The initial profile supports horizontal writing with left-to-right and right-to-left inline direction. Source order remains the semantic reading order. An unsupported writing mode must produce a capability diagnostic.

### Sizing

All lengths use logical units. The baseline web mapping is one CSS pixel per unit at default scale. A native profile declares its mapping and font scaling policy. Declared sizes include padding and border. The inner extent is the outer extent minus padding and border, clamped to zero. Sibling spacing belongs to the parent. There are no collapsing margins.

| Request | Meaning |
|---|---|
| Fixed(n) | Reserve exactly n units, subject to explicit compatible bounds. |
| Hug | Use the preferred content extent under the offered constraints. |
| Fill(weight) | Share remaining bounded space in proportion to a positive weight. |
| Fraction(f) | Reserve f times the parent's definite inner extent before gaps. |
| Min and max | Clamp the request to inclusive nonnegative limits. |

Default size is Hug on both axes. Default minimum is zero, maximum unbounded, weight one, gap zero, alignment start and distribution start. Text wraps at permitted breaks by default. Fixed sizes cannot contradict explicit limits. Fractions lie in [0, 1]. Negative dimensions, invalid bounds and nonpositive weights are errors.

### Row and column allocation

For a definite main-axis extent, apply these steps in order.

1. Subtract padding, borders and one gap per adjacent pair of participating children.
2. Reserve fixed and fractional requests. Measure Hug children at preferred size under the available cross-axis constraints and honor their bounds. Baseline Hug children keep that size under contention. Authors select Fill for flexible text.
3. Reserve the minima of Fill children. If the remaining budget is negative, retain the reservations and report the deficit. Never silently overlap, clip or reduce a fixed control.
4. Divide the remaining budget by weight among active Fill children. Freeze any that reach a maximum. Repeat with the unallocated budget until no active children or no budget remains.
5. Apply distribution to unused space. Start, center and end offset the group. Space-between divides spare space among gaps and falls back to start for one child.
6. Measure wrapped text at its allocated width. Determine any content-sized cross extent. Cross-axis Fill stretches to the available inner extent subject to bounds. Align other children at start, center or end within their slots.
7. Keep fractional coordinates through layout. Snap shared edges together at paint time. Rounding must never add a spurious overflow.

In an indefinite main axis, Hug sums nonflexible contributions and gaps. Fill or Fraction against an unresolved extent is an error unless an enclosing constraint supplies a definite allocation. An unbounded scroll axis follows the same rule. A Hug cross axis takes the maximum intrinsic cross contribution before stretching. Reject a cycle with no independent measurement. Include the chain of dependencies in the diagnostic.

**Worked fixture.** A 1,000-unit Row has two 20-unit gaps, a fixed 200-unit child and Fill children of weights 1 and 2. Their shares are 253⅓ and 506⅔. Cap the first flexible child at 200 and the second receives 560. At width 220 the fixed child and gaps alone exceed the offer by 20. The diagnostic must identify the parent, reservations and deficit.

### Overflow and adaptation

The default overflow policy keeps content visible and emits a finding. Explicit policies include scroll, clip and text ellipsis. Clipping a required action or making it unreachable fails conformance even when clipping is explicit. Ellipsis retains the full accessible string. A later wrapping profile must specify line formation independently.

Responsive variants read the **offered** bounds of a named ancestor or the viewport before measuring the selected branch. A variant cannot depend on the size it creates. Choose the first matching predicate in source order and require an unconditional fallback. Test each threshold just below, at and just above its boundary. Preserve instance IDs across purely visual changes.

The web backend may use Flexbox, Grid or wrappers. A flex item whose Fill minimum is zero must be allowed to shrink on the correct logical axis. CSS flex growth with minimum constraints can allocate differently from the algorithm above. A target must demonstrate equivalence for its supported cases, use a measured implementation in an interactive profile or reject the combination. Approximate translation without a finding is forbidden.

## 7. Appearance, accessibility and adaptation

Tokens are typed values for color, spacing, typography, radius, elevation and motion. A theme supplies values for named modes. Resolve platform defaults, theme, component defaults, selected variant and explicit instance values in that order. Protected user preferences constrain the result. Only declared inherited values, such as text direction and typography, cross a component boundary.

Use the tutorial's existing light and dark values for the first fixture. Compute contrast on resolved foreground and background pairs. A translucent image or an unknown backdrop requires rendered evidence or an explicit unresolved finding. A token check alone cannot establish page accessibility.

| Requirement | Evidence |
|---|---|
| Every control has a role, localized name and valid action | Semantic tree plus platform accessibility inspection |
| Keyboard and assistive activation invoke the same operation | Target input scenarios |
| Focus remains visible and follows meaningful order | Tab traversal, reorder and removal scenarios |
| Large text preserves essential content | Rendered bounds and scroll reachability at increased scale |
| Direction changes preserve content and relationships | Right-to-left fixture with mixed-direction text |
| Motion preferences are honored | Reduced-motion run with equivalent final state |
| Errors identify the affected control | Relationship inspection and announcement test |

Prefer platform controls with built-in semantics. Decorative imagery is explicitly marked. Focus order follows semantic order unless a reviewed exception supplies an equivalent path. Dialogs require named entry, contained focus while modal, a dismissal policy and focus restoration. Exclude dialogs from target profiles until those behaviors are tested.

The application declares the accessibility standard and level it claims. The initial test plan uses [WCAG 2.2](https://www.w3.org/TR/WCAG22/) as a web reference. Automated checks provide partial evidence. Document manual keyboard, screen reader and zoom observations separately.

## 8. State, operations and failure

A projection receives the smallest permitted snapshot needed to render the view. Domain state remains authoritative in the host. Selection, disclosure state, focus and unsent form drafts can live in the view. A component cannot write domain fields through a binding.

```jsx
component BorrowControl(book: BookSummary, offer: BorrowOffer) {
    <Column gap={space.sm}>
        <Button id="borrow"
                enabled={offer.available}
                onPress={borrow(book.id)}>
            {messages.borrow}
        </Button>
        <Text id="status">{offer.publicMessage}</Text>
    </Column>
}
```

The example uses a host-provided offer. A future convenience expression such as `can borrow(book.id)` may lower to a safe availability query. It must never export private predicates or assume knowledge of remote state. Unavailable and unknown are distinct states. Unknown disables submission and offers a refresh path. The host chooses which reasons can be shown.

### Interaction protocol

1. Render an offer against a known state revision. Bind the action to the instance path, generation and declared argument types.
2. On activation, validate the event and live binding. Capture the typed arguments and a request ID. For borrowing, disable repeat submission while pending.
3. Dispatch through the authorized host adapter. The host derives the principal from the session, rechecks permission and preconditions, and applies its concurrency policy.
4. On success, project the new authoritative state. On a conflict, refresh and explain the current public state. On rejection, provide a permitted message. Preserve recoverable drafts.
5. On timeout, treat the outcome as unknown. Reconcile using the request ID before retrying an effect that may already have occurred. Automatic retry requires host-supported idempotency.
6. Ignore obsolete view responses after disposal or replacement. A committed domain change still reaches the rest of the application through its normal state feed.

**Race fixture.** Two readers see the same book as available. Reader A borrows it first. Reader B activates a stale offer. The host rejects B's request, B sees the updated availability, and exactly one loan exists. A disabled button alone cannot establish this property.

### Trust boundaries

Treat imported views, strings, route arguments and asset references as untrusted inputs. Resolve routes and asset schemes through allowlists. Escape output per context. Keep credentials, raw authorization predicates and confidential fields out of client artifacts, headless snapshots, diagnostics and source maps. Limit expression work, depth, text size and collection expansion.

Headless inspection is read-only by default. An agent requesting an action uses the same authorization and confirmation policy as the corresponding human interaction. Observing an action name grants no right to invoke it. Test drivers use isolated fixtures and effect adapters. Production dispatch requires an explicit application binding.

## 9. Realization contracts

A target declares a versioned capability profile. The compiler gathers the required features of all reachable branches, compares them with the requested profile and reports unsupported features before publication. A fallback is valid only when explicitly declared and tested against the same required behavior.

| Capability | Static web | Headless | Interactive web | SwiftUI target |
|---|---|---|---|---|
| Ordered text and links | HTML | Semantic observations | DOM | Native views |
| Layout | CSS subset | Requests only | CSS and measured cases | Native layout policy |
| Navigation | Resolved URL | Route intent | Route adapter | Navigation adapter |
| Domain operation | Reject | Simulated host | Host adapter | Host adapter |
| Geometry evidence | Browser driver | Unavailable | Browser driver | Native driver |
| Platform accessibility | Browser inspection | Intended semantics only | Browser inspection | Native inspection |

These are planned profiles. An unsupported feature cannot disappear silently. A target that cannot expose an observation must mark it unavailable. A missing required observation fails the relevant conformance claim.

### Logical API

```text
check(module, catalog, profiles)            -> CheckedModule | Diagnostics
project(checked, entry, snapshot, inputs)   -> InstanceTree | Diagnostics
render(tree, theme, target)                 -> Artifacts | Diagnostics
compile(checked, entry, target, adapters)   -> Program | Diagnostics
observe(realization, scenario)              -> Evidence
compare(expected, evidence, contract)       -> Findings
```

All build functions receive declared inputs. No build function may invoke a domain operation. Interactive compilation preserves live bindings and emits the minimal runtime support required by its profile. A static target accepts bindings only when their values can be resolved during production.

### Web integration

Keep the tutorial's existing `Doc(p, nav)` document shell, HTML list owner and site file map in the chapter integration. Replace the inside of the card with a typed view and render it through a trusted HTML fragment adapter. If the host only accepts escaped strings, lower to existing HTML constructors or integrate at a typed document boundary. Never disable escaping for arbitrary component values.

Collect generated styles once per site in stable order. Namespace generated selectors and bind tokens to the existing theme. Test the final combined stylesheet for global rule interference. Include the stylesheet entry in the existing production output. The static card adds no JavaScript and no external network dependency. The tutorial's current navigation and runner scripts remain independent.

### Native portability

The SwiftUI target consumes the same checked component definition, route table contract and operation bindings. It may use native text metrics, navigation presentation and input controls. Resolve the chapter route through a native registry. A missing registration is a target configuration error. Verify dynamic type, accessibility labels, keyboard or assistive activation and dismissal behavior on a declared OS version. Compose follows once the first native profile has exposed assumptions specific to the browser.

## 10. Editing, diagnostics and evolution

Human and agent authors share one authoritative component source. The checked IR is derived. A structured edit addresses stable IDs and an expected source revision. The editor resolves the source span, proposes a minimal change, reruns checks and returns a semantic diff. A stale revision or ambiguous mapping fails without modifying source. Never edit generated output as a substitute for source.

```json
{
  "baseRevision": "example-revision",
  "component": "ChapterLink",
  "edits": [
    {"op": "set", "node": "open", "property": "label", "binding": "c.title"}
  ]
}
```

This example is idempotent on the chapter card above. A real editor must report an empty diff for a no-op. Editing a single repeated instance requires a data change or an explicit keyed override. Updating its definition changes every instance. Show that scope before applying the edit.

Expose read-only inspection first through existing developer tooling where compatible. Useful operations include listing components, explaining a computed size, locating a binding, comparing two semantic revisions and retrieving findings. Keep mutation separate from inspection. A future MCP adapter can expose these operations without implementing a second validation path.

### Diagnostic contract

Each finding carries a stable code, severity, phase, component, node path, source span when available, target, observed values and a suggested correction. Include related spans for dependency cycles and conflicting requirements. Redact sensitive values before recording any finding.

| Proposed code | Condition | Remediation |
|---|---|---|
| UI001 | Illegal child or missing slot | Supply a compatible child or slot |
| UI012 | Duplicate key | Choose a stable unique domain key |
| UI101 | Unresolved Fill or Fraction | Bound the axis or use Hug |
| UI102 | Reserved space exceeds offer | Show the deficit and each reservation |
| UI201 | Missing accessible name | Bind a meaningful localized label |
| UI301 | Invalid operation arguments | Show expected and actual types |
| UI401 | Target capability missing | Select a supported profile or supply a tested alternative |
| UI501 | Stale edit | Reload and reapply against the new revision |

### Compatibility

Version the domain schema, target profiles and evidence format independently. A change to default sizing, identity, reading order or event semantics is breaking even if the source still parses. Additive features require capability declarations. Reject unknown required features. Preserve optional metadata on source round trips. Each migration includes before-and-after fixtures, semantic differences and a rollback path. Pin compiler and target versions in reproducible builds.

## 11. Evidence and conformance

A conformance claim names a profile, implementation version, fixture set, environment and result. Keep three classes of evidence separate.

- **Static checks** establish type, identity and contract properties for the checked module.
- **Scenario and bounded model checks** establish properties of the declared state model within recorded bounds and assumptions.
- **Target observations** establish behavior under the recorded platform, inputs, fonts and viewport.

A model that excludes stale offers cannot prove correct stale-offer handling. A headless role cannot prove what a screen reader announces. A screenshot cannot prove which operation a button invokes.

### Minimum fixture catalog

| ID | Input or event | Required observation |
|---|---|---|
| C01 | Chapter card from section 2 | One link, exact name, four text values in order, matching route |
| C02 | Title contains markup characters and quotes | Literal text and one link, no injected nodes or attributes |
| C03 | Missing route | Build fails before publishing files |
| C04 | Reorder three keyed chapters | Focus and local state stay with the same chapter |
| C05 | Duplicate chapter ID | UI012, previous valid tree preserved |
| L01 | Weighted Row from section 6 | Shares 253⅓ and 506⅔ before snapping |
| L02 | Same Row with first flexible maximum 200 | Shares 200 and 560 |
| L03 | Same Row at width 220 | UI102 with deficit 20 |
| L04 | Hug parent and unbounded main-axis Fill | UI101 with dependency chain |
| L05 | Long title at 320 units and enlarged text | Full title remains readable, no horizontal page overflow |
| A01 | Right-to-left locale, light and dark modes | Logical order, correct localized name, resolved contrast evidence |
| A02 | Keyboard traversal and activation | One focus stop per link, correct destination |
| I01 | Double activation while borrowing | One pending request under the declared policy |
| I02 | Two readers race | Exactly one loan, losing view reconciles |
| I03 | Timeout after host commit | Reconciliation prevents a duplicate loan |
| T01 | Interactive action requested in static profile | UI401, no inert control emitted |
| D01 | Format source and rebuild | Equal semantic digest, valid updated source map |

Run the card at widths 320, 768 and 1280 logical units, at default and doubled text scale, in both directions and both color modes. This gives 24 combinations per browser configuration. Include a long translated label and an unbroken token in separate stress fixtures. Declare a break policy for the token or report overflow. Use deterministic local assets.

Compare roles, routes, action signatures, content and order exactly. Compare analytic layout fixtures within one physical pixel per snapped edge at a recorded scale. For text across platforms, compare visibility, containment, order and reachability. Do not compare glyph positions across unrelated font engines.

### Evidence record

```json
{
  "format": "ui-evidence/1",
  "fixture": "L02",
  "target": "web-static",
  "environment": {"innerWidth": 1000, "scale": 1},
  "expected": {"widths": [200, 200, 560], "gap": 20},
  "observed": null,
  "result": "pending"
}
```

This is an unexecuted example. A completed record also identifies the source and build digests, toolchain, driver, platform, font set, locale, policy, timestamps, observations and related artifacts. Results distinguish pass, fail, unsupported, skipped and pending. Only pass counts toward required coverage.

### Continuous checks

On every change, type-check the module, verify package dependencies, run fixtures, build twice from pinned inputs and compare artifact digests. Run browser observations against the integrated tutorial with a local server. Compare generated links and document structure with the baseline. Record the generated CSS byte delta and fail if static output adds script. Measure compile time and output size before setting broader budgets. Require review of golden changes with their semantic diff. Publish artifacts only after required checks pass.

## 12. Delivery and open decisions

### Implementation layout

| Path | Contents |
|---|---|
| `entaxis-ui.md` | Design and decision history |
| `0-spec/` | Portable vocabulary, JSX, projection, composition and layout contracts |
| `1-kit/` | Reusable controls, themes and field policies |
| `2-headless/` | Semantic projection and isolated scenario driver |
| `2-web/` | Static HTML and code listings from the portable tree |
| `3-web/` | Entaxis Web publication, starter and theme choice |
| `studio/analysis/` | Target-independent discovery, exploration, KPI history and ranking |
| `studio/web/` | UI Studio presentation, offline packaging and browser journey adapter |
| `targets/` | Existing stylesheet emitters, browser bindings, Linux and SwiftUI adapters |
| `runner/` | Existing browser automation, assets and session-specific models |
| `ui-proof.spec` | Physical ownership, package dependencies and limits on remaining host code |
| `.model/plan/roadmap.spec` | Product dependencies, evidence, measurements and pending work |
| `fixtures/` | Versioned inputs, independent expectations and negative cases |
| `examples/` | Chapter card, tutorial integration and library interaction |
| `records/` | Evidence manifests and reviewed compatibility decisions |

The [product roadmap](.model/plan/roadmap.spec) assigns the library, kit, independent targets, Entaxis Web and UI Studio to projects in this repository. Keep large generated outputs in build artifacts. Track reproducible fixtures, reviewed records and manifests in source control.

### Milestones and exit criteria

| Stage | Deliverable | Exit criterion |
|---|---|---|
| 0 · Host investigation | Pin toolchain, inspect JSX result types, prototype one typed node | A component reaches two consumers without parsing markup. Record the chosen host integration. |
| 1 · Chapter card | Typed link, text, column, theme, route adapter, static and headless outputs | C01–C03, L05, A01–A02 and D01 pass. Existing tutorial checks pass. No added script. |
| 2 · Layout and composition | Row, Stack, keyed lists, slots, bounded responsive variants | C04–C05 and L01–L04 pass. Add independent Stack, slot and breakpoint fixtures before claiming support. |
| 3 · Interaction | Library borrowing, isolated host adapter, web controls | I01–I03 and T01 pass. Record authorization, stale state and failure evidence. |
| 4 · Portability | SwiftUI chapter and borrowing views | Shared semantic fixtures pass on web and native. Document target differences and close any gaps in required behavior. |
| 5 · Release review | Versioned profiles, ownership, support policy and conformance report | Review dependencies, licensing, security, migration and maintenance against Entaxis governance. |

During migration, retain the original card behind a build-time selection. Compare each branch in separate builds. Roll back by selecting the original component and omitting generated card styles. Keep the chapter records and routes unchanged. Remove the fallback only after integrated checks and manual review pass.

### Decisions deliberately deferred

| Question | Proposed default | Evidence that would change it |
|---|---|---|
| Does JSX need a host change? | Prototype typed constructors first. | Existing typed component results can express both consumers directly. |
| Where should target dispatch live? | Expose ordinary functions. | A supported realization extension contract covers the inputs and evidence model. |
| Should the UI have a separate source syntax? | Keep JSX as the sole initial surface. | An authoring study shows a material gap that typed JSX and structured edits cannot cover. |
| Should the browser run the interpreter? | Static pages ship no interpreter. | An interactive fixture demonstrates a benefit over generated bindings within an agreed budget. |
| Should every target share a layout engine? | Use platform facilities under shared tests. | Required geometry repeatedly diverges and cannot be fixed with bounded target adapters. |
| Is the proposed identity available? | Treat it as provisional. | Catalog and topology review confirm the final name and dependency boundary. |

### Alternatives considered

**Compile HTML and CSS back into a portable tree.** This would ease initial ingestion. It loses the distinction between navigation and an arbitrary click handler, and it cannot reliably reconstruct the original operation binding.

**Build a separate application language.** It would provide complete control over syntax and execution. It would also duplicate host types, name resolution, actions and tooling. Reconsider only if the host cannot represent the required semantics.

**Draw every target on a shared canvas.** It would tighten visual consistency. It would make the project responsible for text input, accessibility integration, selection and platform conventions. The first consumer benefits more from ordinary links and native controls.

### First implementation review

The [tutorial comparison](records/tutorial/README.md) checks that the same chapter definition produces a working link and an independently testable semantic observation while preserving the tutorial’s production pipeline.

Keep the pinned baseline, an original chapter, a hostile text fixture, an unresolved route, the checked representation, both outputs and the comparison results. Record any unmet language requirements and obtain the project owner’s approval before referring them to Core.
