# Generic service console and the first JSX reader slice

Design of the front end of the owner's golden path: a generic console for any Entaxis Spec service, written as entaxis-ui screens in JSX over the service model, read by the first slice of the JSX reader (org decision D-S1 A) and rendered by the writer `ui-web` to `index.html`, `app.css` and `app.js`. The service API is org decision ORG-20261217-62. Layout stays in Entaxis Spec (org adr-0017): the console uses browser flow only and computes no geometry. A missing capability is a gap (org adr-0010), listed in §6. The console is new, so it drops nothing of 0.6.x; it reuses the 0.6.x kit and form mappings. The reader slice of §3 is built (§7, D18 to D25), and its kit extension of §3.6 reads `kit/` (D26 to D30); the page is apart from the transport (D31); the ui-web writer of §4 is built as a generic renderer of the IR (§7, D32 to D43 and D46 to D48) and builds with the spec command line at spec batch 2b for spec's todo-docker service, in front of the service built from the same unit (D59 to D69); the console installs as a package a service's build depends on (D73); it renders the kinds of a document's blocks for static pages (D51 to D58); its forms take decimal, duration, optional, list and map inputs (D76 to D79).

What was checked, with the spec command line at 4d19124 in a scratch directory:

- The IR excerpt of §2.6: 57 instances for nodes 0 to 8 of `TypeView.jsx`, derived for this record by the rules of §3 (no reader exists; the golden records are captured from the reader, §5.2), with `.model/` and stubs of the five kit components they call: `spec check` 0 errors, 0 warnings, 48 open obligations (those of `.model/` alone).
- The proposed types of IR-1, IR-2 and IR-5 (§2.1, §2.2) with `.model/`: 0 errors. A field of an arbitrary value fails with `unknown-type` (S-2).
- An `HttpRoutePlan` with the path `api/{collection}` fails with `check-failed` on `startsWith(path, "/")` (IR-3).
- The byte ranges of §3.4 were taken from `TypeView.jsx` as listed in §1.2.

Checked after the IR gaps were closed (§6.1), with the spec command line at d871e02 in a scratch directory:

- `.model/`: 0 errors, 0 warnings, 69 open obligations; `spec fmt --check` passes.
- `console/console.spec` as listed in §1.3, with `.model/` and a unit of reader-shaped instances (the Console component, a Query node, the EventForm root with `as` and `onSubmit`, a NaturalField element, a service type, a trace line): 0 errors. Instances that break the new rules fail with `check-failed`: a path `//elsewhere` or `.entaxis/app`, a command with `after`, `refresh = 0ms`, a Query on a command, a page file `a/b.html`, an input of kind Other, a refused trace line that changes state, a required Checkbox.
- `spec sim` of a `FormScope` and a `Loaded` instance: an answer before a submission and after disposal is refused, a second submission is refused with Busy, a failed read keeps the data, and a failure without a reason is a violation.

## 1. Screens

### 1.1 Components

Seven components, one `.jsx` file each under `console/screens/` (corpus row 68, decision D10). The page and the transport are two hand-written spec units, `console/page.spec` and `console/console.spec` (§1.3). Nothing of the reader's output is written by hand.

| Component | Arguments | Shows | Gaps it needs |
|---|---|---|---|
| `Console` | `service: ui::Service` | the page: one `Tab` per service type | IR-1, IR-7, IR-8 |
| `TypeScreen` | `type: ui::ServiceType` | one screen per type: its declaration, then its instances, polled | IR-2 |
| `TypeView` | `type` | the type's declaration from the model: fields with their types, states, transitions (the machine view, lists only) | IR-8 |
| `InstanceView` | `type`, `instance: ui::ServiceInstance` | one instance: id, state, every field value, one form per event | IR-1, S-2 |
| `EventForm` | `type`, `instance`, `event: ui::ServiceEvent` | the form of one event: its possible refusals, every input, submit, the answer | IR-3, IR-4, IR-5 |
| `InputControl` | `input: ui::ServiceInput` | one input as the control of its kind: text, natural, decimal, duration (D76), bool, option (D77), list (D78), map (D79), closed set | IR-6 |
| `TraceLine` | `form: ui::FormScope<ui::TraceLine>` | the answer: the step's move, a refusal by name, another outcome, violations, or the failure | IR-5 |

Kit components used (records/jsx-corpus.md §2): Stack, Heading, Tabs, Tab, Subheading, Card, Inline, Collection, Paragraph, Badge, AccessNotice, TextField, Checkbox, SubmitButton, Choice, Option, DecimalField and DurationField since D76, OptionalField since D77, ListField since D78, MapField since D79. Portable kind: Column. Control tags: If, Else, Each. New, each a closed IR gap (§6.1): the control tag `Query` (IR-2), the kit component `NaturalField` and the attributes `name`, `required`, `value` on kit controls (IR-6, with the kit source of IR-8), `as` and `onSubmit` on a portable kind (IR-4, IR-5).

### 1.2 Listings

`console/screens/Console.jsx`

```jsx
---
summary: The console of a service model, one tab per service type.
args:
  service: ui::Service
---
<Stack id="console">
  <Heading id="title">Service console</Heading>
  <Tabs id="types" label="Service types">
    <Each of={service.types} as="type">
      <Tab id="type" key={type.name} label={type.name}>
        <TypeScreen type={type} />
      </Tab>
    </Each>
  </Tabs>
</Stack>
```

`console/screens/TypeScreen.jsx`: `Query` reads `GET api/<collection>` through the use `instances` of §1.3, which polls every 2 s and reloads after each answer of `fire`.

```jsx
---
summary: One service type, its declaration from the model and its instances from the service; the messages of a failed read name its status, code, reason or detail.
args:
  type: ui::ServiceType
---
<Stack id="screen">
  <Subheading id="name">{type.name}</Subheading>
  <TypeView type={type} />
  <Query source="instances" collection={type.collection} as="list" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="live">
      <If test={list.phase == Failed}>
        <AccessNotice id="read-error">Could not read {type.collection}: {list.error}</AccessNotice>
      </If>
      <Collection id="instances" label={type.collection}>
        <Each of={list.data} as="instance">
          <InstanceView key={instance.name} type={type} instance={instance} />
        </Each>
      </Collection>
    </Stack>
  </Query>
</Stack>
```

`console/screens/TypeView.jsx`: build-time only. States and transitions are lists in declaration order, with no graph geometry. A transition's `refusal` is optional: `move.refusal != ""` is unknown when it is absent, so the Choose takes its else branch (§4.3, step 4).

```jsx
---
summary: The declaration of a service type, read from the model at build time.
args:
  type: ui::ServiceType
---
<Stack id="declaration">
  <Collection id="fields" label="Fields">
    <Each of={type.fields} as="field">
      <Inline id="field" key={field.name}>
        <Paragraph id="field-type">{field.name}: {field.typeText}</Paragraph>
        <If test={field.scope}>
          <Badge id="scope">scope</Badge>
        </If>
        <If test={field.derived}>
          <Badge id="derived">derived</Badge>
        </If>
      </Inline>
    </Each>
  </Collection>
  <Collection id="states" label="States">
    <Each of={type.states} as="state">
      <Badge id="state" key={state}>{state}</Badge>
    </Each>
  </Collection>
  <Collection id="transitions" label="Transitions">
    <Each of={type.transitions} as="move">
      <Stack id="transition" key={move.index}>
        <If test={move.refusal != ""}>
          <Paragraph id="refused">{move.from} to {move.to} on {move.event}, refused {move.refusal}</Paragraph>
          <Else>
            <Paragraph id="move">{move.from} to {move.to} on {move.event}</Paragraph>
          </Else>
        </If>
      </Stack>
    </Each>
  </Collection>
</Stack>
```

`console/screens/InstanceView.jsx`: the values are the API's, in its order (decision D2). `{entry.value}` renders as the value's canonical text (§4.3). A derived field in error has no value and is listed with its run error (D43).

```jsx
---
summary: One instance, its state, every field value or the run error of a field in error, and one form per event.
args:
  type: ui::ServiceType
  instance: ui::ServiceInstance
---
<Card id="instance">
  <Inline id="head">
    <Subheading id="id">{instance.name}</Subheading>
    <Badge id="state">{instance.state}</Badge>
  </Inline>
  <Collection id="values" label="Values">
    <Each of={instance.values} as="entry">
      <Paragraph id="value" key={entry.field}>{entry.field} = {entry.value}</Paragraph>
    </Each>
    <Each of={instance.runErrors} as="failure">
      <Paragraph id="run-error" key={failure.field}>{failure.field}: run error {failure.runError}</Paragraph>
    </Each>
  </Collection>
  <Stack id="events">
    <Each of={type.events} as="event">
      <EventForm key={event.name} type={type} instance={instance} event={event} />
    </Each>
  </Stack>
</Card>
```

`console/screens/EventForm.jsx`: the form's root is the portable Column the kit Form renders (`1-kit/entaxis-ui-kit/forms.spec:4`), because an event binding cannot pass through a component's arguments, which are bindings. `as="form"` names the form's scope (IR-5). `onSubmit` binds the action with named arguments (IR-4). Every event shows its form in every state (D3).

```jsx
---
summary: The form of one event of one instance, every input as a typed control, then the answer; the messages of a failed submission name its status, code, reason or detail.
args:
  type: ui::ServiceType
  instance: ui::ServiceInstance
  event: ui::ServiceEvent
---
<Column id="event" role="group" control="Form" variant="kit-form" label={event.name} as="form" onSubmit={fireEvent(collection: type.collection, id: instance.name, event: event.name, args: form.draft)} httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}" timeoutMessage="no answer; the outcome is unknown">
  <Collection id="refusals" label="Refusals">
    <Each of={event.refusals} as="refusal">
      <Badge id="refusal" key={refusal}>{refusal}</Badge>
    </Each>
  </Collection>
  <Each of={event.inputs} as="input">
    <InputControl key={input.name} input={input} label={input.label} />
  </Each>
  <SubmitButton id="fire">{event.name}</SubmitButton>
  <TraceLine form={form} />
</Column>
```

`console/screens/InputControl.jsx`: the kinds are the model's (§2.1); nothing is inferred from input names. `name` is the key of the input in `args`, or a part's name in its entry; `label` the control's label (D77). An option, a list and a map call InputControl again for each part (D77 to D79).

```jsx
---
summary: One input of an event as the control its type takes, labelled label; a part of an option, a list or a map is labelled by the message valueLabel, itemLabel or keyLabel with the label of the input that holds it.
args:
  input: ui::ServiceInput
  label: Text
  itemLabel: Text = "{label} item"
  keyLabel: Text = "{label} key"
  valueLabel: Text = "{label} value"
---
<Stack id="input">
  <If test={input.kind == Text}>
    <TextField id="text" name={input.name} label={label} required={false}>Text</TextField>
    <Else>
      <If test={input.kind == Natural}>
        <NaturalField id="natural" name={input.name} label={label}>A natural number</NaturalField>
        <Else>
          <If test={input.kind == Decimal}>
            <DecimalField id="decimal" name={input.name} label={label}>A decimal number, such as 12.5</DecimalField>
            <Else>
              <If test={input.kind == Duration}>
                <DurationField id="duration" name={input.name} label={label}>A duration with its unit ms, s, m or h, such as 90m</DurationField>
                <Else>
                  <If test={input.kind == Bool}>
                    <Checkbox id="bool" name={input.name}>{label}</Checkbox>
                    <Else>
                      <If test={input.kind == Optional}>
                        <OptionalField id="optional" name={input.name} label={label}>
                          <Each of={input.parts} as="part">
                            <InputControl key={part.name} input={part} label={valueLabel(label: label)} />
                          </Each>
                        </OptionalField>
                        <Else>
                          <If test={input.kind == List}>
                            <ListField id="list" name={input.name} label={label}>
                              <Each of={input.parts} as="part">
                                <InputControl key={part.name} input={part} label={itemLabel(label: label)} />
                              </Each>
                            </ListField>
                            <Else>
                              <If test={input.kind == Map}>
                                <MapField id="map" name={input.name} label={label}>
                                  <Each of={input.parts} as="part">
                                    <Stack id="part" key={part.name}>
                                      <If test={part.name == "key"}>
                                        <InputControl input={part} label={keyLabel(label: label)} />
                                        <Else>
                                          <InputControl input={part} label={valueLabel(label: label)} />
                                        </Else>
                                      </If>
                                    </Stack>
                                  </Each>
                                </MapField>
                                <Else>
                                  <Choice id="member" name={input.name} label={label}>
                                    <Each of={input.members} as="member">
                                      <Option id="option" key={member} value={member}>{member}</Option>
                                    </Each>
                                  </Choice>
                                </Else>
                              </If>
                            </Else>
                          </If>
                        </Else>
                      </If>
                    </Else>
                  </If>
                </Else>
              </If>
            </Else>
          </If>
        </Else>
      </If>
    </Else>
  </If>
</Stack>
```

`console/screens/TraceLine.jsx`: a refusal is shown by its member name, a run error that stopped the step by its code (D43); outcome `refused` (no transition), `unknown` and `ambiguous` are shown with the state they left. The outcome is a member of `ui::StepOutcome`, decoded from the wire's lowercase text.

```jsx
---
summary: The answer to the last submission of an event form, a refusal by name, or the failure, with a run error by name.
args:
  form: ui::FormScope<ui::TraceLine>
---
<Stack id="answer">
  <If test={form.phase == Pending}>
    <AccessNotice id="pending">Sending</AccessNotice>
  </If>
  <If test={form.phase == Failed}>
    <If test={form.runError != ""}>
      <AccessNotice id="run-error">Run error {form.runError}: {form.error}</AccessNotice>
      <Else>
        <AccessNotice id="failed">Request failed: {form.error}</AccessNotice>
      </Else>
    </If>
  </If>
  <If test={form.phase == Answered}>
    <Stack id="line">
      <If test={form.answer.refusal != ""}>
        <AccessNotice id="refusal">Step {form.answer.step}: refusal {form.answer.refusal}</AccessNotice>
        <Else>
          <If test={form.answer.outcome == Moved}>
            <AccessNotice id="moved">Step {form.answer.step}: {form.answer.from} to {form.answer.to}</AccessNotice>
            <Else>
              <AccessNotice id="outcome">Step {form.answer.step}: {form.answer.outcome} in state {form.answer.from}</AccessNotice>
            </Else>
          </If>
        </Else>
      </If>
      <Each of={form.answer.violations} as="violation">
        <Paragraph id="violation" key={violation}>Violates {violation}</Paragraph>
      </Each>
    </Stack>
  </If>
</Stack>
```

### 1.3 Page and transport

`console/page.spec` and `console/console.spec` are library source in spec 0.1, written once for every service; they are not reader output. The page names the entry component `console`, which the reader writes, and takes the default theme, `kitTheme` until D86 and `nightTheme` in the mode System since (IR-7, IR-8 closed). The transport checks with `.model/` alone (IR-2, IR-3 closed), so a read checked `--with .model --with console/console.spec` has a model of its own sources once the request carries one (S-4, D31). The route of a use is named as the use, as `http_use_problems` matches them.

`console/page.spec`:

```spec
spec 0.1

use ui::{Page}

consolePage : Page {
    file = "index.html"
    title = "Service console"
    entry = console
}
```

`console/console.spec`:

```spec
spec 0.1

use ui::{Action, HttpRoutePlan, HttpUse, Parameter}

listRoute : HttpRoutePlan {
    name = "instances"
    method = "GET"
    path = "api/{collection}"
}

fireRoute : HttpRoutePlan {
    name = "fire"
    method = "POST"
    path = "api/{collection}/{id}/{event}"
    body = ["facts", "args", "out"]
    emptyRecords = ["facts", "out"]
    records = ["args"]
}

instances : HttpUse {
    name = "instances"
    query = true
    fields = ["collection"]
    opening = false
    route = listRoute
    answer = "List<ui::ServiceInstance>"
    refresh = 2s
    after = [fire]
}

fire : HttpUse {
    name = "fire"
    query = false
    fields = ["collection", "id", "event", "args"]
    opening = false
    route = fireRoute
    answer = "ui::TraceLine"
    timeout = 10s
}

fireEvent : Action {
    name = "fireEvent"
    parameters = [collectionInput, idInput, eventInput, argsInput]
    transport = fire
}

collectionInput : Parameter {
    name = "collection"
    valueType = "Text"
}

idInput : Parameter {
    name = "id"
    valueType = "Text"
}

eventInput : Parameter {
    name = "event"
    valueType = "Text"
}

argsInput : Parameter {
    name = "args"
    valueType = "ui::FormDraft"                      # S-2
}
```

### 1.4 Layout, identity, text

- Browser flow only. No element carries a layout request; the kit variants (`kit-stack`, `kit-card`, `kit-inline`, ...) give block flow, wrapping rows, gaps and padding from the theme's tokens in `app.css`. Tabs are native radio groups with CSS, as 0.6.x renders them (`2-web/entaxis-ui-document/tabs.spec`). No size, position or graph is computed.
- IDs are local and literal (`id="event"`); a page-unique DOM ID comes from the instance path (entaxis-ui.md §5: parent path, typed item key, local ID), so the repeated forms of every instance and event stay distinct without computed IDs.
- The console's own texts are English literals in the JSX ("Service console", "Sending", "refusal"). Service names (types, fields, events, inputs, refusals, states) are shown as the model spells them.

## 2. Generic over any service model

### 2.1 Build-time parameters

The console's only production input is the entry component's argument `service`. `ui-model` derives it from `model.types` of the writer request, as started in commit 0036f27 (`ServiceView`). The binding is directed by type: the entry argument of type `ui::Service` receives the view. No unit holds a `Service` instance, so nothing can drift from the model.

| Parameter | Read from the model | Proposed IR (IR-1) | Used by |
|---|---|---|---|
| service types | every record type that declares a collection (S-1); a machine alone does not qualify, as `ui::Offer`, `ui::Panel` and `ui::Menu` have machines too (D13) | `Service.types` | Console: Repeat → one Tab and TypeScreen each |
| name | `TypeDecl.name` | `ServiceType.name` | tab label, headings |
| collection | the type's collection declaration (S-1; ui-model gap G5) | `ServiceType.collection` | Query argument → `api/<collection>`, action argument |
| state field, states | `Machine.field`, `Machine.states` | `stateField`, `states` | TypeView |
| transitions | `Machine.transitions` with their declaration index | `transitions: List<ServiceTransition>` | TypeView |
| fields | the non-signature fields except the machine field, in declaration order, with `scope`, `derived` and the type's canonical text | `fields: List<ServiceField>` | TypeView |
| events | the signature fields, in declaration order | `events: List<ServiceEvent>` | InstanceView: one EventForm each |
| inputs | each signature's parameters; kind `Text`, `Natural`, `Decimal`, `Duration` (D76), `Bool`, `Optional` with the input of its value as its part `value` (D77), `List` with the input of each item as its part `item` (D78), `Map` with the inputs of each entry's key and value as its parts `key` and `value` (D79), or `Member` for a closed set or inline enum with its members | `ServiceEvent.inputs` | InputControl |
| refusals | the members of the closed set a signature `refuses` | `ServiceEvent.refusals`, `ServiceType.refusals` | EventForm list; TypeView transitions |

An input of any other type (Set, a record, an Option inside another value, D77) is refused at build time: `ui-web` answers an error diagnostic `ui-web-unsupported` naming type, event, input and type, and writes nothing (D7). Signature results are not inputs: the console sends `"out":{}` (D8). The types are in `.model/service.spec` (IR-1 closed). They differ from the proposal of this design where the model's value is optional: `ServiceTransition.refusal` and `ServiceType.stateField` are `Option<Text>`, and a type without a machine has no states.

### 2.2 Runtime data

| Data | API call | Scope and type |
|---|---|---|
| instances | `GET api/<collection>`, every 2 s and after each answer of `fire` | `Query as="list"`: `Loaded<List<ServiceInstance>>` (IR-2) |
| an instance's name, state, values, fields in error | the items of that answer (shape: A-1, run.md rev 5) | `ServiceInstance {name, state, values: List<ValueEntry>, runErrors: List<RunErrorEntry>}`; `RunErrorEntry {field, runError}` (D43); `ValueEntry {field, value}` with `value` an arbitrary spec value (S-2), decoded as contracts.md §1 encodes it |
| the draft of a form | the controls of the form | `FormScope.draft` (IR-5, typed by S-2) |
| the trace line | the answer of `POST api/<collection>/<id>/<event>` | `FormScope<TraceLine>.answer` (IR-5) |
| a step stopped with a run error | the 500 `{code: "run-error", error, runError}` of that POST | `FormScope.runError`, beside `error` (D43) |

The types are in `.model/service.spec` (`ServiceInstance`, `ValueEntry`, `RunErrorEntry`, `StepOutcome`, `TraceLine`) and `.model/live.spec` (`Loaded<T>`, `FormScope<A>`). Against the proposal of this design: `TraceLine.refusal` is `Option<Text>`, `outcome` the closed set `StepOutcome` and `set` the trace's updated values (contracts.md §4); `Loaded.data` is absent until the first answer; both scopes are machines that the runtime drives through the steps of §4.3, with a phase Disposed that refuses late answers, and `error` is empty in every phase but Failed. `ValueEntry.value` and `FormScope.draft` stay undeclared: spec 0.1 has no type for an arbitrary value (S-2). An absent `violations` decodes to the empty list; an absent `refusal` makes `refusal != ""` unknown, so a Choose on it takes its else branch.

`GET api/<collection>/<id>` is not used: the instance view is inline in the type screen, and one source per type keeps one truth per instance (D1).

### 2.3 Staging

A binding is **live** when its root is a `Query` scope, a form scope (`as`) or the item of a live Repeat; otherwise it is **production**: a component argument bound at production or the item of a production Repeat. `ui-web` expands every production Repeat and resolves every production Choose at build time, also inside a live template; a live Repeat, Choose, text run or attribute becomes a template that `app.js` fills. The rule needs no new IR field: the writer resolves each binding's root through the enclosing scopes. A root that resolves nowhere is an error diagnostic `ui-web-invalid`.

| Concern | Stage | IR construct |
|---|---|---|
| one tab per type | production | Repeat (`service.types`, item `type`, key `type.name`) over a Call of Tab |
| fields, states, transitions | production | Repeat over `type.fields`, `type.states`, `type.transitions`; Choose on `field.scope`, `field.derived`, `move.refusal != ""` |
| refusals of an event | production | Repeat over `event.refusals` |
| control per input kind | production | Choose chain on `input.kind == Text`, `== Natural`, `== Decimal`, `== Duration`, `== Bool`, `== Optional`, `== List`, `== Map`, else Member; Repeat over `input.members`, and over `input.parts` with a call of InputControl each (D77 to D79) |
| instances | live | Query (IR-2) on HttpUse `instances`; Repeat over `list.data` keyed by `instance.name` |
| values | live | Repeat over `instance.values` keyed by `entry.field`; Run of form Binding on `entry.value` |
| one form per event | production inside live | Repeat over `type.events` keyed by `event.name`, inside the live instance template |
| submit | live | `Element.events`: EventBinding {event Submit, action `fireEvent`, arguments `collection` (production), `id` (live), `event` (production), `args` (live draft), concurrency Exclusive} |
| transport | data | Action `fireEvent` → HttpUse `fire` → HttpRoutePlan `POST api/{collection}/{id}/{event}`; HttpUse `instances` → `GET api/{collection}`, `refresh = 2s`, `after = [fire]` |
| answer | live | `Element.as` (IR-5) → `FormScope<TraceLine>`; Choose on `form.phase`, `form.answer.refusal != ""`, `form.answer.outcome == Moved`; Repeat over `form.answer.violations` |
| texts | both | TextRuns of Literal and Binding runs; a live run inside production text is one hole |

### 2.4 The four services

The same seven screens and `console/console.spec` must serve each service unchanged. All four type the machine field `state`, use one refusal set for all events and assign their instances in the model; the console takes every name from the model.

| Service | Type | Fields | States | Events (inputs) | Refusals | Instances, transitions, scenarios |
|---|---|---|---|---|---|---|
| `examples/todo/specs/todo.spec` of the demo (port 18080) | `Todo` | scope `members : List<Text>`; `title : Text`, `done : Bool`, `changes : Natural` | Absent, Active, Deleted | `create(actor : Text, title : Text)`, `edit(actor : Text, title : Text)`, `complete(actor : Text, done : Bool)`, `delete(actor : Text)` | `TodoRefusal`: NotMember, EmptyTitle | milk, bread; 10; shared-todo, refusals |
| `examples/expenses/specs/expenses.spec` of the demo (port 18081) | `ExpenseClaim` | `submitter`, `firstApprover`, `secondApprover`, `rejecter`, `payer : Text`; `amount : Natural` | Absent, Submitted, FirstApproved, Approved, Rejected, Paid | `submit(actor : Text, amount : Natural)`, `approve(actor : Text)`, `reject(actor : Text)`, `pay(actor : Text)` | `ClaimRefusal`: SelfApproval, SameApprover, NotApproved, ZeroAmount | taxi, laptop (no values assigned); 17; small-claim, large-claim |
| `examples/callbacks/specs/callback.spec` of the demo (port 18082) | `CallbackRequest` | scope `agents : List<Text>`; `customer`, `phone`, `holder : Text`; `misses : Natural` | Absent, Open, Held, Done, Failed | `request(customer : Text, phone : Text)`, `claim(agent : Text)`, `attempt(agent : Text, reached : Bool)` | `CallbackRefusal`: NotAgent, AlreadyHeld, NotHolder, Closed | r1, r2; 13; reached, failed |
| `examples/e2e/todo-docker/todo.spec` of the spec repository | `TodoTask` | scope `members : List<Text>`; `title : Text`, `version : Natural`; derived `done : Bool = state == Done` | Absent, Open, Done, Deleted | `add(actor : Text, title : Text)`, `rename(actor : Text, expectedVersion : Natural, title : Text)`; `complete`, `reopen` and `delete`, each `(actor : Text, expectedVersion : Natural)` | `EditRefusal`: NotMember, Stale, EmptyTitle | milk, bread, eggs, carolNotes; 19; lifecycle, conflicts |

What one service needs and the others do not:

| Construct | todo demo | expenses | callbacks | todo-docker | Console part |
|---|---|---|---|---|---|
| `List<Text>` scope field (a list value, the `scope` badge) | yes | no | yes | yes | canonical text `["ann", "ben"]`; TypeView badge |
| derived field | no | no | no | `done` | TypeView badge; whether the API lists it is A-1 |
| Natural input | no | `submit.amount` | no | `expectedVersion` in 4 events | NaturalField (IR-6) |
| Bool input | `complete.done` | no | `attempt.reached` | no | Checkbox |
| three inputs in one event | no | no | no | `rename` | Repeat over inputs |
| no field assigned by any instance | no | yes | no | no | values are the defaults |
| no input named like an actor | no | no | `request(customer, phone)`, `claim(agent)` | no | none; no name is read |
| terminal state without transitions | Deleted | Paid | none (Done and Failed refuse with Closed) | Deleted | outcome `refused` shown |
| unguarded transition | no | `pay` | `request` | no | none |
| six states | no | yes | no | no | TypeView list |

None of the four has a closed-set input, two service types in one model, an input of an unsupported type, event results or facts. A synthetic fixture covers each (§5.1).

### 2.5 Build path

1. `spec read jsx kit --with .model --option package=ui::kit --out build/kit/units`, then `spec read jsx console/screens --with .model --with console/console.spec --with build/kit/units --option package=ui::console --out build/console/units`: once, independent of any service. `console/page.spec` is no `--with` source: it names `console`, which the second read writes (D31). The units are the reviewed `writers/fixtures/kit/` and `writers/fixtures/console/`, and `spec install console` installs them with the IR, the transport and the page as the package `entaxis-ui-console` (D73).
2. `spec build --target ui-web` of a Build whose sources are the service's spec and whose `deps` hold the console's package: `<out>/ui-web/index.html`, `app.css`, `app.js`.
3. Serve `<out>/ui-web/` at `/` on the origin of `api/` (A-4).

### 2.6 IR excerpt

What the reader writes into `TypeView.spec` for the root and the fields collection of `TypeView.jsx` (nodes 0 to 8 in preorder), derived by the rules of §3. The kit instance names come with the reader's kit extension (IR-8, records/ir-mapping.md); the check used stubs named `kitStack`, `kitCollection`, `kitInline`, `kitParagraph`, `kitBadge`. Nodes 5 to 8 (the two Choose nodes) repeat the shape of node 4.

```spec
spec 0.1

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

typeView : Component {
    symbol = "TypeView"
    parameters = [typeView_p_type]
    body = typeView_n0
}

typeView_p_type : Parameter {
    name = "type"
    valueType = "ui::ServiceType"
}

typeView_n0 : Body {
    form = Call
    call = typeView_n0_call
}

typeView_n0_call : Call {
    component = kitStack
    arguments = [typeView_n0_a_id]
    slots = [typeView_n0_children]
}

typeView_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "declaration"
}

typeView_n0_children : SlotFill {
    slot = "children"
    content = [typeView_n1]
}

typeView_n1 : Body {
    form = Call
    call = typeView_n1_call
}

typeView_n1_call : Call {
    component = kitCollection
    arguments = [typeView_n1_a_id, typeView_n1_a_label]
    slots = [typeView_n1_children]
}

typeView_n1_children : SlotFill {
    slot = "children"
    content = [typeView_n2]
}

typeView_n2 : Body {
    form = Repeat
    repeat = typeView_n2_repeat
}

typeView_n2_repeat : Repeat {
    collection = typeView_n2_of
    item = "field"
    key = typeView_n3_key
    body = typeView_n3
}

typeView_n2_of : Binding {
    expression = "type.fields"
    resultType = "List"
    dependencies = ["type.fields"]
}

typeView_n3_key : Binding {
    expression = "field.name"
    dependencies = ["field.name"]
}

typeView_n3_children : SlotFill {
    slot = "children"
    content = [typeView_n4, typeView_n5, typeView_n7]
}

typeView_n4_runs : TextRuns {
    runs = [typeView_n4_r0, typeView_n4_r1, typeView_n4_r2]
}

typeView_n4_r0 : Run {
    form = Binding
    binding = typeView_n4_r0_v
}

typeView_n4_r0_v : Binding {
    expression = "field.name"
    dependencies = ["field.name"]
}

typeView_n4_r1 : Run {
    form = Literal
    literal = ": "
}

typeView_n5_choose : Choose {
    predicate = typeView_n5_test
    thenBody = typeView_n6
}

typeView_n5_test : Binding {
    expression = "field.scope"
    resultType = "Bool"
    dependencies = ["field.scope"]
}
```

Instances left out above: the label argument of node 1, the Inline call of node 3, the Paragraph call of node 4 and its third run, the Badge calls of nodes 6 and 8, the Choose of node 7. A binding outside a test and an `of` has no `resultType` (IR-9). The live part uses the fields of IR-4 and IR-5; `EventForm.jsx` node 0 reads as:

```spec
eventForm_n0_el : Element {
    id = "event"
    kind = Column
    as = "form"
    appearance = eventForm_n0_app
    semantics = eventForm_n0_sem
    events = [eventForm_n0_submit]
    children = [eventForm_n1, eventForm_n4, eventForm_n6, eventForm_n7]
}

eventForm_n0_sem : Semantics {
    role = Group
    control = Form
    label = eventForm_n0_label
}

eventForm_n0_submit : EventBinding {
    event = Submit
    action = fireEvent
    arguments = [eventForm_n0_x_collection, eventForm_n0_x_id, eventForm_n0_x_event, eventForm_n0_x_args]
}

eventForm_n0_x_id : Argument {
    parameter = "id"
    form = Binding
    value = eventForm_n0_x_id_v
}

eventForm_n0_x_id_v : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}
```

## 3. The reader slice

### 3.1 Contract

- **Plugin.** `jsx : Plugin { contributes = [Reader], program = <the built spec-ui> }` in the manifest `.spec` of the project that runs `spec read jsx`, the console project's. This repository commits no such manifest yet: the tests call `ui_reader::read` and the program directly, and the `spec read` runs of §3.6 and D18 declared the plugin in a scratch project. When spec's plugin declarations take `protocol = 1|2` (spec batch 2b, not on the pinned d871e02), that declaration states it: 1 today, 2 with the pin move of S-3 and S-4. `spec-ui` serves the reader by name beside the writers (records/headless-writer.md §7, 6.1). One option is read, `package`, the package every unit declares, and a request without it is refused (D73); any other option is refused with an error diagnostic `jsx-invalid`.
- **Request** (`spec_protocol::ReaderRequest`, spec repository `docs/plugins.md` §6.2 and §6.5): `protocol` `spec-plugin/2` (another is refused by `Request::from_json_as`, D59), `contribution` `reader`, `plugin`, `options`, `inputs`: the `.jsx` files as `spec read` names them, with their UTF-8 text. The request carries no model (S-4): the reader resolves only names of its own inputs, the portable kinds, the control tags and the kit (corpus §2).
- **Answer** (`ReaderAnswer`): `units`: one `.spec` unit per input, `<Stem>.spec`, starting with `spec 0.1`, `package <the option package>` (D73), `use ui::{...}` of the IR types it names; `provenance`: one entry per declaration (`instance:<package>::<name>`, qualified as the model's spans name it) and one per literal attribute that lands in a plain field (`instance:<package>::<name>/value:<field>`, S-3), §3.4; `coverage.entries`: one per construct of every input (`CoverageEntry`: `source`, `kind`, `status`, `class`, `reason`); `diagnostics`.
- **Checking.** `spec read` formats the units, checks them as one unit with `--with .model --with console/console.spec` and the kit's units (§2.5), holds every declaration to its provenance, and writes nothing on any error. The reader answers exit 0 whenever it writes an answer.
- **Fail closed (D9).** A refused construct of class `unsupported`, `inexpressible` or `invalid` is a coverage entry and an error diagnostic, so nothing is written. Class `out-of-scope` is a coverage entry and a note.
- **Names.** Component `X.jsx` is the instance `x` (first letter lowered) with symbol `X`; a stem that is not `[A-Z][A-Za-z0-9]*` is `jsx-invalid`. Every other instance is `<component>_<role>`: `_p_<arg>` a parameter, `_n<k>` the Body of the k-th node in preorder, `_n<k>_call`, `_repeat`, `_choose`, `_query`, `_el`, `_sem`, `_app`, `_children`, `_a_<attr>` an argument and `_v` its binding, `_x_<name>` an action argument, `_r<i>` the i-th run, `_test`, `_of`, `_key`. The names are stable under formatting and change only when the node order changes.
- **Determinism.** The answer is a function of the inputs' paths and texts, the option `package` and the request's model.

### 3.2 Constructs

The screens use 24 rows of corpus §1, three expression forms of §1b and five constructs that exist in neither the corpus nor the IR (gaps). Composition of accepted constructs is accepted at any depth (an If in an Else, an Each in a forwarding body).

| Row | Construct | Where | IR |
|---|---|---|---|
| 1 | element tag with attributes | every element | Element or Call |
| 3 | portable kind | `Column` in EventForm | Element `kind` |
| 7 | self-closing tag | `<TypeView type={type} />` | Call without slots |
| 12 | string attribute | `id="console"`, `label="Fields"`, `role`, `control`, `variant` | plain field, Semantics member, TextRuns literal, or literal argument |
| 17 | expression attribute | `label={type.name}`, `of`, `test` | Binding |
| 23 | `key` on the Each child | `key={type.name}`, `key={move.index}` | `Repeat.key` (also on a call: the Include precedent) |
| 25 | event binding | `onSubmit={fireEvent(...)}` | `Element.events`, EventBinding; form with named arguments: IR-4 |
| 27 | text child | `Service console` | Run Literal |
| 28 | text and `{expr}` in one run | `Could not read {type.collection}: {list.error}` | TextRuns of Literal and Binding runs |
| 29 | space beside an interpolation | `{move.from} to {move.to}` | kept in the Literal run |
| 31 | expression child | `{type.name}` | Run Binding |
| 36 | indentation-only whitespace between nodes | every listing | dropped |
| 42 | `<If test={path}>` | `field.scope` | Choose |
| 43 | If with Else | TypeView, InputControl, TraceLine | `Choose.elseBody` |
| 45 | If directly inside Else | InputControl, TraceLine | nested Choose |
| 47 | If test other than a field path | `list.phase == Failed`, `move.refusal != ""` | Binding with an operator expression |
| 48 | `<Each of as>` | every list | Repeat |
| 49 | Each with one keyed child | every list | `Repeat.key`, `Repeat.body` |
| 56 | component call | kit and console components | Call |
| 57 | call with no body | `<InputControl key={input.name} input={input} />` | Call without slots |
| 58 | call with a text body | `<Heading id="title">Service console</Heading>` | SlotFill `children` of TextRuns |
| 59 | call with an element body | `<Stack id="console">` | SlotFill `children` of Bodies |
| 60 | call inside a call's body | `<Tab>` in `<Tabs>` | nested Call |
| 68 | `.jsx` file with a YAML field block | every file: keys `summary` (a comment) and `args` | Component, Parameters |

Expression forms (§1b), all parsed into spec 0.1 expressions and written in canonical spec text (decision 6 of the corpus):

| Form | Example | Notes |
|---|---|---|
| field path | `type.collection`, `form.answer.refusal` | dependencies: the path |
| operator expression `==`, `!=` | `input.kind == Natural`, `form.answer.outcome == Moved` | operands: a field path, a text literal, or a bare name: a field path when it names a name in scope, else a member the writer resolves (`Failed`, `Text`; D45) |
| `true` / `false` | `required={false}` | a component argument |

Not in the corpus, and in the IR since the gaps were closed (§6.1). The slice maps the first three by §3.3. The last two come with the kit source of IR-8: `kit/` has NaturalField and declares `name`, `required` and `value` (D19), and the kit extension reads it (§3.6):

| Construct | Example | Gap |
|---|---|---|
| control tag `Query` | `<Query source="instances" collection={type.collection} as="list">` | IR-2 |
| named arguments in an action call | `fireEvent(collection: type.collection, ...)` | IR-4 |
| `as` on a portable kind | `as="form"` | IR-5 |
| kit `NaturalField` | `<NaturalField id="natural" ...>` | IR-6, IR-8 |
| `name`, `required`, `value` on kit controls | `name={input.name}`, `value={member}` | IR-6, IR-8 |

The reader writes the attributes of a kit call as arguments and does not check them against the kit's parameters (corpus decision 2: the vocabulary check is the checker's). Until the checker decides `argumentsMatch`, `ui-web` refuses an argument the called component does not declare with `ui-web-invalid`.

### 3.3 Lowering

| JSX | IR |
|---|---|
| file `X.jsx` | Component `x` {symbol `X`, parameters, body = the root's Body}; `summary` becomes a `#` comment above it |
| `args: name: Type` | Parameter {name, valueType `Type`}, the type as written (D44) |
| no `args` | Component without `parameters` (row 72, D44) |
| portable kind | Body {form Element} and Element {id, kind}; `role`, `control` the Role and Control members (`group` → Group); `label` Semantics.label; `variant` Appearance.variant; `as` Element.as (IR-5); `onSubmit` Element.events (IR-4); `name`, `required`, `value` Element.field, .required, .value (IR-6) |
| kit or console component | Body {form Call} and Call {component, arguments, slots}; a literal attribute is an Argument of form Literal, an expression attribute one of form Binding (IR-9); the body is the SlotFill `children` |
| `<If test>` with optional `<Else>` | Body {form Choose} and Choose {predicate, thenBody, elseBody}; one child per branch, else `jsx-unsupported` |
| `<Each of as>` with one keyed child | Body {form Repeat} and Repeat {collection, item, key, body} |
| `<Each of as keyBy="index">` with one child without `key` | Body {form Repeat} and Repeat {collection, item, keyBy Index, body}, no key (D49) |
| `<Query source as ...>` | Body {form Query} and Query {source: the HttpUse that `source` names, arguments, as, body} (IR-2) |
| `onSubmit={a(n: e, ...)}` | EventBinding {event Submit, action `a`, arguments [Argument {parameter n, form Binding, value Binding e}]}, concurrency Exclusive |
| `{expr}` | Binding {expression, resultType where the position fixes it: `Bool` for a test, `List` for `of`, else absent (IR-9), dependencies: the field paths} |
| text body | TextRuns of Literal and Binding runs, line endings normalized to LF |

### 3.4 Spans per node

Byte ranges are half-open UTF-8 offsets into the input; `spec read` prints them as `file:line:col`. Every declaration has one provenance entry, and so has every literal attribute that lands in a plain field (below); every construct, also one that lands in a plain field, has one coverage entry.

| Instance or construct | Range |
|---|---|
| Component | the whole file |
| Parameter | the `name: Type` entry of `args` |
| Body with its Element, Call, Choose, Repeat or Query | from `<` of the start tag to `>` of the end tag or of `/>` |
| Semantics, Appearance | the start tag |
| Argument, EventBinding | the attribute, name through the closing quote or brace |
| Binding | the expression between the braces |
| value of a plain field (`instance:<n>/value:<f>`) | the literal attribute's text between the quotes |
| TextRuns | the text body, or the attribute value |
| Run | a Literal run's bytes; a Binding run's `{...}` |
| SlotFill | from the end of the start tag to the start of the end tag |
| coverage: attribute, text run, expression, tag, field-block key | its bytes |

Provenance taken from `TypeView.jsx` as listed in §1.2 (`read.json`, compact):

```json
{"unit":"TypeView.spec","node":"instance:typeView","source":{"file":"console/screens/TypeView.jsx","start":0,"end":1210}}
{"unit":"TypeView.spec","node":"instance:typeView_p_type","source":{"file":"console/screens/TypeView.jsx","start":91,"end":112}}
{"unit":"TypeView.spec","node":"instance:typeView_n0","source":{"file":"console/screens/TypeView.jsx","start":117,"end":1209}}
{"unit":"TypeView.spec","node":"instance:typeView_n0_a_id","source":{"file":"console/screens/TypeView.jsx","start":124,"end":140}}
{"unit":"TypeView.spec","node":"instance:typeView_n2_of","source":{"file":"console/screens/TypeView.jsx","start":198,"end":209}}
{"unit":"TypeView.spec","node":"instance:typeView_n2_repeat/value:item","source":{"file":"console/screens/TypeView.jsx","start":215,"end":220}}
{"unit":"TypeView.spec","node":"instance:typeView_n4_r0","source":{"file":"console/screens/TypeView.jsx","start":301,"end":313}}
{"unit":"TypeView.spec","node":"instance:typeView_n4_r0_v","source":{"file":"console/screens/TypeView.jsx","start":302,"end":312}}
{"unit":"TypeView.spec","node":"instance:typeView_n4_r1","source":{"file":"console/screens/TypeView.jsx","start":313,"end":315}}
{"unit":"TypeView.spec","node":"instance:typeView_n5","source":{"file":"console/screens/TypeView.jsx","start":352,"end":431}}
{"unit":"TypeView.spec","node":"instance:typeView_n5_test","source":{"file":"console/screens/TypeView.jsx","start":362,"end":373}}
```

A literal attribute that lands in a plain field has a coverage entry with its range, the text between the quotes, and, on protocol 2 (spec batch 2b, S-3 closed, D63), a provenance entry of its own for the value it gives, `instance:<n>/value:<f>` at the same range: an element's literal `id` (`<c>_n<k>_el/value:id`) and its `as` (`/value:as`), an Each's `as` (`<c>_n<k>_repeat/value:item`), a Query's `source` and `as` (`<c>_n<k>_query/value:source`, `/value:as`). `spec read` holds each to a node of the units' spans, counts them as other nodes (`read jsx: 7 units, 522 declarations, 16 other nodes; …` for the screens), and maps a diagnostic of such a value to the attribute rather than to the enclosing declaration. An id bound to an anchor has none: its local ID `n<k>` is no text of the input. The `literal` of an Argument of form Literal keeps the provenance of its Argument, whose range is the whole attribute.

### 3.5 Refusals

Code `jsx-<class>`, severity error (note for `out-of-scope`), message `<construct>: <reason>`, span the construct's range; the coverage entry has `kind` (below), `status` `refused`, the class and the reason. `spec read` prints `refused <file>:<line>:<col>: <class>: <reason>` and exits 1.

| Rows of corpus §1 and §1b | Kind | Class | Reason |
|---|---|---|---|
| 4, 5, 6 (HTML, SVG and undeclared kinds, `doctype`) | `element:html` | unsupported | the slice reads portable kinds, the kit and its own components |
| 2 (a portable kind without `id`) | `element:portable` | invalid | a portable kind needs an `id` |
| 8, 9, 11 (`<x></x>`, qualified tags, fragments) | `element:form` | unsupported | not in the slice |
| 10, 44, 74 (mismatched closing tag, Else outside If, a lone `{expr}` template) and malformed JSX or YAML | `syntax` | invalid | the construct is malformed |
| 13, 14, 15, 16, 18, 19, 20, 21, 22 (other attribute forms) | `attribute:form` | unsupported | the slice reads `a="text"` and `a={expr}` |
| `key` not on the child of an Each | `attribute:key` | unsupported | a key belongs to the repeated child |
| `keyBy="index"` with a `key` on the repeated child; `keyBy` of another value (D49) | `attribute:key` | invalid | a key by position takes no key; keyBy takes `"index"` only |
| 32, 33, 34, 35, 37, 38, 39, 40 (other children and whitespace) | `text:form` | unsupported | the slice reads one-line text runs and expression children |
| 41 (comments) | `comment` | unsupported | not in the slice |
| 46, 50, 51, 53 (If as root, Each without a keyed child, several children, an Each over a non-path) | `control:form` | unsupported | not in the slice |
| 54, 55, 70, 71, `let.x`, indexed paths, closures, template literals, division, `null` | `expression:inexpressible` | inexpressible | spec 0.1 has no conditional expression, local binding, index, closure, template literal, division or null (`docs/grammar.md`) |
| other operators (`!`, `and`, `<`), function calls, string or number literals as a whole expression, list literals | `expression:form` | unsupported | spec 0.1 has the form; the slice does not read it |
| 61, 62, 63, 64, 65, 66 (`children`, slots, Include, Host) | `composition` | unsupported | not in the slice |
| 67, 69, 73 (`component` in `.spec`, several roots, view or state); an `args` entry without a parameter (D44) | `declaration` | unsupported | not in the slice |
| YAML keys other than `summary` and `args` | `field-block:<key>` | unsupported | not in the slice |
| a tag naming no input component and no kit component | `call` | invalid | no component of that name |
| an input that is not a `.jsx` file | `file` | out-of-scope | the reader reads `.jsx` files |

The full reader of phase 4 replaces each `unsupported` row by a mapping; rows refused as `inexpressible` go to the spec session as language requests (corpus decision 6).

### 3.6 Kit extension

The slice extended by exactly the constructs of the 17 components of `kit/` (D19), so the reader writes the kit (IR-8, D26 to D30). `spec read jsx kit --with .model` with the release `spec-ui` writes the 17 units of `writers/fixtures/kit/`: `read jsx: 17 units, 257 declarations; coverage 241 mapped, 17 as comments, 0 refused`. With the spec command line at d871e02, `spec check .model console/console.spec console/page.spec writers/fixtures/console writers/fixtures/kit` reports 0 errors, 0 warnings and the 69 open obligations of `.model/`, no stub among them; `spec read jsx console/screens --with .model --with console/console.spec` and the read kit writes the seven console units unchanged.

| Row | Construct | Kit use | IR |
|---|---|---|---|
| 62 | `children: html` in `args` | all 17 | SlotDecl `children`: content Inline when a Text shows it, Block when a Column or a Row does |
| 61 | `{children}` as the one child of a Column or a Row | Card, Choice, Collection, Inline, Stack, Tab, Tabs; OptionalField since D77, ListField since D78, MapField since D79 | Body of form SlotRef |
| 31 | `{children}` as the one run of a Text | AccessNotice, Badge, Checkbox, Heading, NaturalField, Option, Paragraph, Subheading, SubmitButton, TextField; DecimalField and DurationField since D76 | `Element.text`: TextRuns of one Run of form SlotRef |
| 3 | portable kinds Row and Text | Inline; the ten Text roots | `Element.kind`; a Text holds no children |
| 17 | `id={expr}` on a portable kind; `label`, `name`, `value`, `required` bound on a Text; `addLabel`, `removeLabel` bound on a Column (D80); `<code>Message` bound on a Text or a Column (D83) | all 17; ListField and MapField for the buttons' texts; the six entry controls for their messages | `Element.anchor` beside the local ID `n<k>` (D26); `Semantics.label`, `Element.field`, `.value`, `.required`; `Semantics.addLabel`, `.removeLabel`; a `MessageText` of `Semantics.messages` per message attribute, its code the attribute's name without `Message` |
| 68 | a Text parameter's default in `args`: `name: Text = "text"` (D80), which may hold placeholders `{name}` (D83) and any character a literal attribute's text holds, `: ` and ` #` too (D84) | ListField, MapField; NaturalField, DecimalField, DurationField, ListField, MapField and OptionalField for their messages | `Parameter.default`, its value's provenance and a `literal` coverage entry |
| 12 | `role` values status, paragraph, heading, subheading, field, checkbox, button, option, choice, collection, group | all 17 | Role members |

Rows 67 (`component` in a `.spec` file) and 46 (If as the root) of records/ir-mapping.md IR-8 are not read: the new line's kit is `.jsx` (D10, D19) and has no Access; both stay refused (`declaration`, `control:form`). The nine 0.6.x components `kit/` does not hold (Code, TextLink, LinkButton, InfoCard, Form, ActionButton, Dialog, Tiles, Access) join it when a screen calls them, with Link and Grid, `href`, a bound variant, `{children}` in a call's text body and If as the root.

Lowering, beyond §3.3: `kit/X.jsx` is the Component `kitX` with symbol `X`, `slots = [kitX_s_children]`; a Text root is an Element {id `n0`, kind Text, anchor `_id`, text `_runs`, ...} whose run `_r0` has form SlotRef and the SlotRef `_r0_slot`; a Column or Row root lists `_n1`, a Body of form SlotRef with the SlotRef `_n1_slot`. Spans, beyond §3.4: a SlotDecl is the `children: html` entry; the Body, Run, TextRuns and SlotRef of an insertion are `{children}`; an anchor is its expression. Coverage kinds, beyond D24: `slot`, `insertion` and `text:insertion`.

Refusals of the near misses, beyond §3.5 and D23 (`writers/fixtures/jsx/refusals/expected.tsv`):

| Construct | Kind | Class | Reason |
|---|---|---|---|
| Grid, Link | `element:portable` | unsupported | the portable kind Grid, or Link (D52) |
| a Text with text, elements or no body | `text:form` | unsupported | a Text holds `{children}` |
| `{children}` in a call's body, an If, an Each or a Query, or beside text or elements | `composition` | unsupported | `{children}` is the one child of a portable kind (D52) |
| a second `{children}` | `composition` | unsupported | a second `{children}` |
| `{children}` without the slot | `composition` | invalid | `{children}` needs the slot `children: html` in args |
| a slot no `{children}` shows | `composition` | unsupported | a `children` slot that no `{children}` shows |
| `children` of another type; another parameter of type `html` | `composition` | unsupported | `children` is the slot `children: html`; a slot other than `children` |
| `as` on a Row or a Text; `name`, `value`, `required` on a Row; `addLabel`, `removeLabel` on a Row or a Text (D80); a message attribute on a Row (D83) | `attribute:portable` | invalid | `<Kind> declares no attribute <name>` |
| a default of a parameter that is no Text, not a text in double quotes, empty, or holding an entity or braces outside the placeholders of a message (D80, D83) | `field-block:default` | unsupported | only a Text parameter takes one; a default is a text in double quotes; an empty default; braces outside the placeholders of a message, `{name}` |
| a literal message attribute with a brace outside its placeholders (D83) | `attribute:form` | unsupported | not a `{` without its `}` |
| a call with positional arguments as an attribute value; a message call names its arguments, `{key(name: value)}` (D83) | `expression:form` | unsupported | a function call |
| an event on a Row or a Text | `attribute:event` | unsupported | the slice binds events on a Column |
| `kit/X.jsx` with `X` no kit component | `file` | invalid | the kit has no component named X |

## 4. ui-web runtime contract

### 4.1 Files

- **`index.html`**: the production part of every `ui::Page` (IR-7): the HTML of each element whose bindings are production, production Repeats expanded and production Chooses resolved; one `<template>` per live node with its production-resolved markup; one `<script type="application/json" id="ui-live">` holding the live program (§4.2); `app.css` and `app.js` linked. It holds no instance data. Controls map as 0.6.x maps them (`2-web/entaxis-ui-document/forms.spec:92-120`): Form → `<form aria-label>`, TextField → `<label>` and `<input type="text">`, NaturalField → `<input type="text" inputmode="numeric" pattern="[0-9]+" required>`, DecimalField → `<input type="text" data-value="decimal" inputmode="decimal" aria-required="true">` and DurationField → `<input type="text" data-value="duration" aria-required="true">`, each naming the empty `<p class="ui-error" role="alert">` of its error message by `aria-errormessage` (D76), Checkbox → `<input type="checkbox">`, Choice → `<fieldset data-value="member">` named by its form key, of `required` radio inputs whose values are the members, one group named by the Choice's instance path (D78), OptionalField → `<fieldset data-value="option">` named by its form key, whose legend's checkbox shows the `<template>` of its entry, `<div data-entry>` with its children, while it is checked (D77), ListField → `<fieldset data-value="list">` named by its form key: an `<ol>` with the `<template>` of one entry, `<li data-entry>` with its children and a Remove button, then an Add button, the buttons showing `Semantics.removeLabel` and `.addLabel` (D78, D80), MapField → such a list whose entries hold a key and a value and whose fieldset names the `<p class="ui-error" role="alert">` of its message after the Add button (D79), SubmitButton → `<button type="submit">`, AccessNotice → `<p role="status">`.
- **`app.css`**: the tokens of the page's theme as custom properties, then the kit variants, which read only those properties (IR-8, D85), flow layout only.
- **`app.js`**: one fixed runtime, the same bytes for every page and service (D12). It interprets the live program; no code is generated per page.

### 4.2 Live program

Generated from the IR after production expansion: per source (each Query instance) its scope, `GET` path with production placeholders filled (`api/todos`), refresh interval, the actions after which it reloads and the answer type; per action (each EventBinding) its form, `POST` path as literal segments and live bindings (`api/todos/` + `instance.name` + `/create`), body (`facts` `{}`, `args` the draft, `out` `{}`), answer type, timeout and concurrency; per live node its template, Repeat key, Choose branches and bindings as expression trees (path, `==`, `!=`, literal); the declared fields of each answer type and of every record type and closed set they reach, by which the runtime decodes every answer (D42); per entry control, form and Query the messages of the cases it meets, each code's text as parts, a literal text or a placeholder `{"ph": name}`, and per entry control its label (schema `ui-web/4`, D83).

### 4.3 Behaviour

1. **Boot.** Each source starts in phase `Loading`, fetches at once, then every `refresh` (2 s for the console, from `HttpUse.refresh`).
2. **Fetch.** `GET` the relative path its route plan names (any path, none assumed under `api/`, D67), from a page below the site's root up first, `Accept: application/json`, same-origin credentials, no cache. A 200 answer that decodes sets phase `Ready`, `data`, `error` "". Anything else sets phase `Failed` and `error`, and keeps the last `data` (entaxis-ui.md §4: preserve the previous valid view).
3. **Order.** At most one fetch per source is in flight; a tick during one is skipped; a reload requested during one runs once after it. Each fetch has a sequence number and a response older than the last applied one is dropped (§8, step 6).
4. **Render.** Bindings are evaluated as contracts.md §3 evaluates expressions (three-valued; values of different kinds are unequal). A Choose takes its then branch only on true. A live Repeat is reconciled by its key (typed segments): a surviving item keeps its DOM nodes, focus and form draft; a new item is instantiated from its template; a removed one is disposed and its pending answers are ignored.
5. **Submit.** The browser's constraint validation runs first (natural digits, a selected member), then the runtime's check of each decimal and duration entry, which names an entry it does not take beside its field, by the control's message of its case (D76, D83), and stops the submission. The draft is encoded as the tagged values of contracts.md §1, which the service takes for `args`, `out` and `values` (A-8; a plain JSON argument is refused with 400): Text as `text`, Natural as `nat` with its digits verbatim, Decimal as the `member` named by its canonical numeral, Duration as `duration` with its milliseconds (D76), Bool as `bool`, a member as `member`, a given Option as its value and an absent one as no member of `args` (D77), a List as `list` of its items in their order (D78), a Map as `list` of its entries, each the `list` of its key and value, keys distinct (D79). Before the draft is read, the runtime also names a key two entries of a map hold, beside the map, by its message `duplicate`, and stops the submission (D79, D83). Body `{"facts":{},"args":{...},"out":{}}`; path segments from live bindings are percent-encoded. Concurrency Exclusive: while pending, the form's submit button is disabled, the form is `aria-busy` and further submits are ignored; phase `Pending`.
6. **Answer.** A 200 answer that decodes as a trace line sets phase `Answered` and `answer`; anything else sets `Failed` and `error`. No answer within `timeout` (10 s) sets `Failed` with the form's message `timeout` (§8, step 5; D83). In every case each source whose `after` names the action reloads at once; that reconciles a timed-out request. No request is retried.
7. **Trace line.** The runtime renders no trace line itself: `TraceLine.jsx` does, from `answer` (step, from, to, outcome, refusal by name, violations). `set` is not shown; the reload shows the new values (D5).
8. **Errors.** `error` is the form's or the Query's message of the failure's case, filled with its machine values (D83): `http` (`status`, the API's `code` and `error`), `httpText` (`status`, the answer's text, at most 200 characters), `httpEmpty` (`status`), `network` (`reason`), `answer` (`detail`, what did not decode), `input` (`detail`, a request the page cannot build), `timeout`; the screens show it in an AccessNotice (a polite live region). The console's English texts are its own, in `TypeScreen.jsx` and `EventForm.jsx`: `HTTP {status}: {code}: {error}`, `network: {reason}`, `bad answer: {detail}`, `no answer; the outcome is unknown`. A scope whose element names no message shows the case's code.
9. **Values.** A value is decoded from the tagged form of contracts.md §1 and rendered as its canonical text (`spec_model::Value::canonical`: a text quoted and escaped, a member bare, a natural as digits, a duration as `<n>ms`, a list as `[a, b]`, a reference by name, a decimal as its numeral), the form of the trace's `set` (D4). Naturals keep their digits end to end: they are read from the JSON source text, never through a JavaScript number (D16).
10. **Safety.** Text through `textContent`, attributes through `setAttribute` from a closed list, no `innerHTML`, no `eval`, no storage, no cookies; requests only to the program's relative paths; compatible with `script-src 'self'`.

## 5. Tests

### 5.1 Fixtures

| Fixture | Source | Purpose |
|---|---|---|
| `writers/fixtures/todo-demo/todo.spec` | the todo demo (exists since 0036f27) | service |
| `writers/fixtures/todo-docker/todo.spec` | the spec repository (exists since 0036f27) | service |
| `writers/fixtures/expenses-demo/expenses.spec` | `examples/expenses/specs/expenses.spec` of the demo | service |
| `writers/fixtures/callbacks-demo/callback.spec` | `examples/callbacks/specs/callback.spec` of the demo | service |
| each service's `scenarios/*.json` and `*.expected.jsonl` | the same sources (8 scenarios, 50 steps) | browser oracle |
| `writers/fixtures/console-kinds/kinds.spec` | synthetic | two service types, a closed-set input, a Decimal and a Duration input (D76), an `Option<Text>` and an `Option<Decimal>` input (D77), a `List<Text>`, a `List<List<Decimal>>` and a `List<Priority>` input (D78), a `Map<Text, Natural>` and a `Map<Priority, Decimal>` input (D79), an event without inputs, a Decimal and a Duration field |
| `writers/fixtures/console-unsupported/*.spec` | synthetic | an input of type `Set<Text>` (a Duration input until D76, a `Map<Text, Natural>` input until D79); a type without collection |
| `writers/fixtures/jsx/refusals/<row>-<name>.jsx` | synthetic | one input per refusal row of §3.5, with its expected code, class and range |
| `writers/fixtures/jsx/parameters/*.jsx` | synthetic | components without `args` and with a plain-value parameter (D44) |
| `writers/fixtures/jsx/scope/*.jsx` | synthetic | one-name operands in scope and in no scope (D45) |
| `writers/fixtures/jsx/trace/Trace.jsx`, `page.spec`, `transport.spec` | synthetic | a trace screen with entry arguments, query parameters and lines keyed by position, its page and its transport (D50); its read unit is `writers/fixtures/trace/` |
| `writers/fixtures/jsx/studio/Studio.jsx`, `page.spec`, `transport.spec` | synthetic | a studio screen whose routes lie under `_/studio`, one with a placeholder, its page and its transport (D67); its read unit is `writers/fixtures/studio/` |
| `writers/fixtures/jsx/labels/Steps.jsx`, `page.spec` | synthetic | a list and a map whose calls name the texts of their buttons, a list whose call names none, and an entry parameter with a default its page leaves (D80); its read unit is `writers/fixtures/labels/` |
| `writers/fixtures/jsx/messages/Messages.jsx`, `page.spec`, `transport.spec` | synthetic | a screen that names every message of the runtime in German: a natural, a decimal and a duration field, a list of decimals whose item's label is a message filled when the page is built, a map, an option, a form and a Query (D83); its read unit is `writers/fixtures/messages/`, its page `writers/ui-web/tests/golden/messages-page/` |
| `spec/contracts/scenarios/document.spec` of the pinned spec checkout | the spec repository at the pin d0572a4 (0078078 until D81), read where Cargo fetched it, never copied | a document of `contracts::document` with a block and a run of each kind and a captioned table (D81), lowered to `writers/ui-web/tests/golden/document-lowered/` (D70); with the phase `test` active, also the table and the list of its `test` block, to `writers/ui-web/tests/golden/document-expanded/` (D82) |
| `writers/fixtures/documents/handbook.spec` | synthetic, authored contract instances | two documents below the root that link each other, an anchor, sections down to level 6, a block shown twice, lowered to `writers/ui-web/tests/golden/documents/` (D70) |
| `writers/fixtures/documents/catalog.spec` | synthetic, authored contract instances | a document whose build block implements Tabled and Listed four times in two sections, over fields of every kind the expansion gives a text, lowered to `writers/ui-web/tests/golden/documents/shop/catalog.html` (D82) |
| `writers/fixtures/documents/report.spec` | synthetic, authored contract instances | a document whose paragraph's Code run, authored table and Tabled and Listed implementations hold `*`, `_`, a backquote, `[`, `<`, `\`, `&`, `>` and quotes, lowered to `writers/ui-web/tests/golden/documents/report/data.html` (D97) |
| `console/.spec` | the console project | the package `entaxis-ui-console`: the IR, the transport and page, the reader's units of the kit and the screens (D73) |

The services' collections come from the model (S-1, closed by spec batch 2b, D60): `console-kinds` and `todo-docker` declare an `Api`, and a console of a model that serves no type is refused (`todo-demo`).

### 5.2 Reader

- **Golden IR per screen.** `spec read jsx console/screens ...` writes seven units; `diff -r` against the reviewed `records/console/units/`, and `read.json` (provenance and coverage) against `records/console/read.json`. The records are captured from the reader and reviewed, never written by hand.
- **Coverage.** The summary line is `read jsx: 7 units, <n> declarations; coverage <m> mapped, 7 as comments, 0 refused`.
- **Spans.** For every provenance and coverage entry, the bytes of its range are what its kind says: a Literal run equals its `literal`, a Binding's range equals its source expression, a Body's range starts with `<` and ends with `>`.
- **Refusals.** Each fixture of `jsx/refusals/` exits 1, writes nothing and prints its expected `refused <file>:<line>:<col>: <class>: <reason>`.
- **Determinism.** Two reads into separate directories, `diff -r`.

### 5.3 ui-web

- **Golden output.** For each service fixture and `console-kinds`, `spec build --target ui-web` twice; `diff -r` between the two and against `records/console/web/<fixture>/`. `app.js` is one record for all fixtures (byte-equal). `index.html` contains no instance name of its model (`milk`, `taxi`, `r1` absent): instances are runtime data.
- **Refusals.** `console-unsupported` gives `ui-web-unsupported` for the Set input and `missing-collection` for the type without one; nothing is written.

### 5.4 Browser

One parametrized Playwright suite, two workers. Per service fixture and scenario: a fresh service, the console output served at `/` beside its `api/` (A-4), two browser contexts A and B, the page clock installed in both.

- **Two actors.** Step i of the scenario is acted in A when i is odd and in B when even: the driver finds the card of `instance`, the form of `event`, fills each `args` entry in the control labelled with the input's name, and submits. The acting page's answer must equal the expected trace line: `refusal <name>` for a refusal, `<from> to <to>` for a move, `<outcome> in state <from>` otherwise. The other page, after its clock runs 2000 ms, shows the instance in state `to`. The expected lines come from `*.expected.jsonl`, the spec interpreter's traces, so the driver has no per-service data or code. Together the scenarios reach every refusal member of the four services by name (2 + 4 + 4 + 3), each acted in one page while the other watches.
- **Drafts survive polls.** A types into a field; B's step makes A's list reload; A's text is unchanged and keeps focus.
- **Polling.** With the clock, one `GET` per 2000 ms per type, none while one is in flight, one at once after each answer.
- **Failures.** The service stops: the list shows `Could not read <collection>: ...` and keeps its last values; a submit shows `Request failed: ...`.
- **Network.** Only `GET api/<collection>` and `POST api/<collection>/<id>/<event>` leave the page.
- **Accessibility.** Every control has an accessible name (its input's name); answers and errors are announced through `role="status"`.

### 5.5 Same screens on every service

The console's JSX, `console/console.spec` and `console/page.spec` are read once and built against every service fixture; the units' digest and `app.js` are equal across builds, and the browser suite is the same file for every service. A change to the console that needs a service-specific branch fails this rule by construction: no service name appears in `console/`.

## 6. Gaps

Each goes to entaxis-org for triage. "Blocks" names what cannot be built or checked until it is closed. What can start now: the reader slice on the seven screens, read with `--with .model --with console/console.spec` and the kit's units, which the kit extension reads from `kit/` (§3.6).

### 6.1 entaxis-ui IR (`.model/`)

Closed on 2026-12-17 except where the status says open; records/ir-mapping.md maps each new type to its 0.6.x source and lists the 21 obligations the types add.

| ID | Gap | Blocks | Status |
|---|---|---|---|
| IR-1 | No types for the service view (`Service`, `ServiceType`, `ServiceField`, `ServiceInput`, `ServiceEvent`, `ServiceTransition`, `ValueKind`) or the API's values (`ServiceInstance`, `ValueEntry`, `TraceLine`); proposal §2.1, §2.2 | the writer's type-directed binding of the service view; decoding the API's answers | closed: `service.spec` `ValueKind`, `ServiceField`, `ServiceInput`, `ServiceEvent`, `ServiceTransition`, `ServiceType`, `Service`, `ValueEntry`, `ServiceInstance`, `StepOutcome`, `TraceLine`. Open: `ValueEntry.value` (S-2) |
| IR-2 | No live data source: Body form `Query` and its JSX control tag, `HttpUse.route`, `answer`, `refresh`, `after`, the scope type `Loaded<T>` | the instance list, values, polling, the reload after a POST | closed: `ir.spec` `BodyForm` Query, `Body.query`, `Query`; `http.spec` `HttpUse.route`, `.answer`, `.refresh`, `.after`; `live.spec` `Loaded<T>`. The control tag is the reader's (§3.3) |
| IR-3 | An action has no transport: `Action.transport`, `HttpUse.timeout`; `HttpRoutePlan` requires an absolute path (`check startsWith(path, "/")` fails on `api/{collection}`); its `body` is a flat list of field names, with no constant `{}` members (`facts`, `out`) and no record member (`args`) | firing events; checking `console/console.spec` | closed: `interaction.spec` `Action.transport`; `http.spec` `HttpUse.timeout`, `HttpRoutePlan.path` absolute or relative, `HttpRoutePlan.emptyRecords`, `.records`. §1.3 checks |
| IR-4 | No event attribute in the JSX vocabulary or the kit (corpus row 25 is refused by the 0.6.x projection); the IR's `Element.events` exists. Proposal: `onSubmit={action(name: expr, ...)}` on a portable kind, with named arguments, since the reader sees no action declaration (S-4) | submitting a form | closed: `interaction.spec` `UiEvent` names the attributes `onPress`, `onSubmit`, `onChange` with named arguments into `Element.events`; `ir.spec` `Element` rule `raisedEvents` (an open obligation) |
| IR-5 | No form scope: `as` on an element (`Element.as`) binding `FormScope<A>` {draft, phase, answer, error}; the draft as an action argument | sending inputs; the answer, refusal, pending and failure displays | closed: `ir.spec` `Element.as` and rule `formScope`; `live.spec` `FormScope<A>`. Open: `FormScope.draft` and the type of the `args` parameter (S-2) |
| IR-6 | No typed form controls: no `name` (the key in `args`) on TextField, Checkbox, Choice; TextField is required by definition, while an empty text is a valid input (EmptyTitle must be reachable); no natural-number control (no Control member, `IntegerRange` limits open); no `value` on Option (the member, not the page ID) | every event form; NaturalField blocks `submit` of expenses and four events of todo-docker | closed in the IR: `semantics.spec` `Control` member NaturalField; `ir.spec` `Element.field` (JSX `name`), `.required`, `.value` and `Instance.field`, `.required`, `.value`. The kit components that pass them, and NaturalField, come with the kit source of IR-8 |
| IR-7 | No page: `ui::Page {file, title, entry, theme}` | `ui-web` knowing the entry component and title of `index.html` | closed: `page.spec` `Page` {file, title, entry, theme = `kitTheme`}, the 0.6.x publication `Document` |
| IR-8 | The kit components and the default theme are not instances (records/ir-mapping.md: expressible, not written in phase 1) | the reader's units checking without stubs; `ui-web` rendering kit calls and `app.css` | closed: `theme.spec` `kitTheme`, `kitDarkTheme`; the 17 components of `kit/` (D19), the new line's kit source with the controls of IR-6, which the kit extension reads into units (§3.6, rows 62, 61, 31, 3, 17, 12; records/ir-mapping.md, IR-8: the kit through the reader). `1-kit/` stays as 0.6.x reads it |
| IR-9 | IR fields a reader without a model cannot fill: `Binding.resultType` is required, but only a test (`Bool`) or `of` (`List`) has a type by position; `Argument.value` is a Binding only, so a literal attribute of a call becomes a text-literal expression, against corpus decision 4 | exact result types in the units (the writer types bindings itself); spans of literal call arguments point into an expression | closed: `ir.spec` `Binding.resultType` is `Option<Text>`; `ArgumentForm` and `Argument` {form, literal, value} |
| IR-10 | No text for the controls a writer adds to an entry control: the Add and Remove buttons of a list and a map (D78, D79) take the writer's English texts `Add` and `Remove`; no field of `ui::Element` names them | a page in another language; Studio's own wording of the buttons | closed: `semantics.spec` `Semantics.addLabel`, `.removeLabel`; `ir.spec` `Parameter.default`; the kit's ListField and MapField take the texts with the English defaults in their JSX (D80) |
| IR-11 | No text for the messages the runtime shows and the labels the service view gives a part: ui-web's runtime names an entry it does not take, an item by position, a value an entry lacks, a key two entries hold and a failure in English (`"-1" is negative; …`, `no value given`, `HTTP <status>`, `network: …`, `bad answer: …`, `no answer; the outcome is unknown`), and its service view labels a part `<input> value`, `<input> item`, `<input> key` (D80) | a page in another language; Studio's own wording of its messages | closed: `ir.spec` `MessageText`, `Query.messages`, `ArgumentForm` Message and `Argument.message`; `semantics.spec` `Semantics.messages`; the kit's entry controls take their messages with English defaults in their JSX, the console's InputControl names a part, and its EventForm and TypeScreen name their failures (D83) |

### 6.2 spec 0.1 (language, model, protocol)

| ID | Gap | Blocks |
|---|---|---|
| S-1 | The model carries no collection per type (ui-model gap G5); the owner decided it comes from the model | every API path; telling service types from the IR's own machine types in one build model; every `ui-web` build of the console today Closed by spec batch 2b (D60). |
| S-2 | No type for an arbitrary value (`Any` is `unknown-type`; also records/ir-mapping.md) | typing `ValueEntry.value`, `FormScope.draft` and the `args` parameter Closed by spec batch 2b (D64). |
| S-3 | `ReaderAnswer.provenance` accepts declarations only; a value (`instance:<n>/value:<f>`) is refused by `provenance_problems` | the source span of a literal attribute that lands in a plain field (`id`, `as`, `source`) for Studio's revision-checked edits and diagnostics; coverage keeps the range but not the target Closed by spec batch 2b (D63). |
| S-4 | `ReaderRequest` carries no model, and `spec read` prints the units' check errors at the unwritten unit, not through the provenance at the input | resolving names and types in the reader (hence IR-4's named arguments, IR-9); authoring diagnostics (an unknown use, a misspelled field) at the JSX position Closed by spec batch 2b (D62). |
| S-5 | A manifest names sources by path relative to its project; there is no dependency on installed units | adding the console to a service project (the demo) without copying entaxis-ui's units or naming a machine path Closed: a Build depends on installed packages (manifest.md §11, spec batch 2b), and the console installs as the package `entaxis-ui-console`, the reader's units declaring the package of its option (D73). |
| S-6 | No lookup by a computed key in expressions (feature M of records/ir-mapping.md) | values in the model's field order with an absent value shown; the console iterates the API's values instead (D2) |
| S-7 | An update from an absent value: `<E>.in.<x>` of a parameter the step does not give is unknown, and an update to an unknown value makes the field unknown (contracts.md §3 at the pin 0078078, l. 803 and firing rule 7, l. 956-958); no update keeps a field as it is, or makes it absent, when an `Option<X>` argument is absent | an event that sets a field from an optional input; the synthetic `comment` moves without setting a field (D77) |
| S-8 | A record is held by reference: contracts.md §1 gives a record value the kind `ref` (l. 83, l. 92), and `argument-type` takes for a parameter of a record type only a `ref`, the name of an instance (§2, l. 773); a record value as the list of its entries `[field, value]` is "a design, not built" (§1, l. 99-101) | a record input with one control per field: no tagged value of its fields reaches the service (found for D76; the record group waits on it) |
| S-9 | No crate expands the `Tabled` and `Listed` implementations of `contracts::document` into their tables and lists (docs/library.md §2.8, planned beside the contract) | the tables and lists of instances in a lowered document; ui-web refused them by name (D71) Closed: spec-document expands them at the pin d0572a4, and ui-web depends on it (D82). |
| S-11 | A writer's answer holds text files only (spec-plugin/2 `File {path, text}`, spec docs/plugins.md §6.2) | a raster logo (PNG, JPEG, WebP, GIF) of a branding overlay: ui-web refuses one by name and writes an SVG logo as a text file (D99) |
| S-12 | No negative decimal: spec 0.1's `Decimal` is 0 or above (spec docs/numbers.md §3, signed decimals, design, not built) | a token of negative letter spacing: the default theme's headings and figures run at 0, not tighter (D86) |
| S-10 | An installed package checks alone: the dependencies of a dependency are not built (manifest.md §11), so a package cannot depend on another installed package; the console's units as a package of their own beside the IR are refused with `install-dependencies` when the project depends on the IR, and with `bad-sources` when it does not | the console as a package of its own that depends on the IR's package `entaxis-ui`; the console's package holds the IR instead, so a service depends on `entaxis-ui-console` alone (D73) |

### 6.3 Service API

| ID | Gap | Blocks |
|---|---|---|
| A-1 | The list item's shape is not fixed: the member names of id and state, `values` as a list of `{field, value}` (as the model's `Instance.values`) or an object, their order, and whether scope fields, derived fields (todo-docker `done`) and the machine field appear | decoding the list; the values display; the test's expected fields Decided by run.md rev 5 and docs/e2e.md §4: `values` an object of tagged values (D60). |
| A-2 | The encoding of `args`: plain JSON as contracts.md §2, which the services decode today, has no closed-set member; the tagged values of §1 have one | closed-set inputs (no service of the four has one; `console-kinds` does) |
| A-8 | Decided (run.md rev 3): the service takes the tagged values of contracts.md §1 in both directions, for `args`, `out` and `values`; this closes A-2. The ui-web runtime sends tagged arguments | nothing |
| A-3 | The decided answer line omits `violations`, which contracts.md §4 has | nothing; it fixes the decoder and the violation display Decided: the answer line has `violations` (D60). |
| A-4 | Who serves the page at `/` on the origin of `api/` (the service from the `ui-web` output, or a host) is not decided | the golden path's deployment; the browser test's same-origin setup |
| A-5 | The API cannot create an instance; the demo's services have `POST /instances` | a new todo, claim or request beyond the model's instances |
| A-6 | Error answers (status and body for an unknown instance or event, a missing or mistyped input) are not specified | nothing; it fixes the error test Decided: `{code, error}` bodies; the router's 404 and 405 texts for a path no route has (D60). |
| A-7 | Prerequisite: the services generated today answer `/instances/{name}/events/{event}`, not `api/<collection>/...` | running the console against the demo Closed: spec's service answers `api/<collection>/…` at the pin (D68). |
| A-9 | The Go service at the pin handles no Idempotency-Key, sends no `Spec-Service` header and ends a run error in a panic without an answer (D65) | a console against it shows a run error as a network failure; a repeated POST is not recognized Decided by org: the key and `Spec-Service` are the runner's alone, and the console requires neither of the Go service (D75); the panic is spec's to end, after which a run error arrives as 500 `run-error` and shows by name (D43). |

## 7. Decisions taken

Taken by this repository's session on 2026-12-17 for the design.

- **D1 One page.** One Tab per service type is the screen per type; the instance view is inline in the type screen; no client routing; `GET api/<collection>/<id>` is not used.
- **D2 Values from the API.** InstanceView iterates the answer's `values`; the model's fields are the declaration list of TypeView. Model-ordered display waits on S-6.
- **D3 Every form always.** Each event's form shows in every state; the answer tells `refused`. Filtering by the machine would mix stages.
- **D4 Canonical text.** Values render as `spec_model::Value::canonical`, the form of the trace's `set`.
- **D5 Trace display.** Step, from and to, outcome, refusal by name, violations; not `set`.
- **D6 Polling.** 2 s, declared in `console/console.spec`; reload after each answer; stale answers dropped; one fetch in flight; no POST retry; POST timeout 10 s, then reconcile by reload.
- **D7 Input kinds.** Text (empty allowed), Natural (digits, native constraint), Bool (unchecked at first), closed set (no preselection, required). Any other input type refuses the build. Decimal and Duration since D76, an Option of one of these since D77, a List since D78, a Map since D79.
- **D8 No results.** Signature results get no control; `out` is `{}`.
- **D9 Fail closed.** Every refused construct is an error diagnostic and a coverage entry; nothing is written; `out-of-scope` is a note.
- **D10 Source format.** `.jsx` files with a YAML field block (row 68), one component per file, keys `summary` and `args`; spec 0.1 units cannot hold `component` declarations.
- **D11 Named action arguments.** Proposed in IR-4 instead of positional arguments, which the reader cannot name without the action's declaration.
- **D12 One runtime.** `app.js` is the same bytes for every page; the per-page part is JSON data in `index.html` generated from the IR.
- **D13 Service types.** Types with a declared collection (S-1), not every type with a machine.
- **D14 Unit names.** `<component>_<role>` by preorder position (§3.1).
- **D15 Library units.** Page and transport in the hand-written `console/page.spec` and `console/console.spec` (split by D31); `console/` gets a file set in `ui-proof` that leaves its `.spec` out of the count, as `.model/` and `writers/` do.
- **D16 Naturals.** Digits kept end to end, never a JavaScript number.
- **D17 Reloads.** An answer of `fire` reloads every source whose `after` names it, that is every type's list.

Taken while building the reader slice on 2026-12-17 (`writers/jsx-syntax`, `writers/ui-reader`, served by `spec-ui` as the reader `jsx`). `spec read jsx console/screens --with .model --with console/console.spec` and the kit's units (§3.6) with the release `spec-ui` writes the seven units of `writers/fixtures/console/`: `read jsx: 7 units, 492 declarations; coverage 446 mapped, 7 as comments, 0 refused`. They check with 0 errors, 0 warnings and the 69 open obligations of `.model/`.

- **D18 Kit names.** A tag names an input component or a kit component; the kit is the stems of `kit/*.jsx`, written as the instance `kit<Name>`. An input named like a kit component outside `kit/` is refused; `kit/<Name>.jsx` is the kit component itself (D27).
- **D19 Kit source.** `kit/` holds the new line's kit as `.jsx`, only what the console calls: the 0.6.x bodies with `String` as `Text`, `name` on TextField, Checkbox and Choice, `required` on TextField, `value` on Option, and NaturalField. `1-kit/` stays as 0.6.x reads it. The first slice read no kit component: each declares `children: html` and inserts `{children}` (rows 62, 61), the Text and Row roots are other kinds (row 3) and the Column roots bind `id`; the kit extension reads all of them (§3.6). Its ownership set is `jsx_kit`: `kit` names the set of `1-kit/` that places the layer kit.
- **D20 Names.** Beyond §3.1: `_text` is the Body of a call's text body, whose TextRuns is `_runs`; a Column attribute is `_<attr>` (the TextRuns of `label`, `variant`, `name`, `value`, the Binding of `required`) with runs `_<attr>_r<i>`; an event binding is `_<event>` (`_submit`). An element binds one event, so `_x_<name>` stays unique.
- **D21 Bare names.** A one-name operand of `==` or `!=` is a member (`Failed`) and no dependency, unless it names a name in scope (D45); a one-name expression alone is a field path (`{type}`, `key={refusal}`).
- **D22 Defaults.** An EventBinding states `concurrency = Exclusive` (§3.3); empty lists and absent options are left out.
- **D23 Refusal kinds.** Beyond §3.5: `attribute:portable` (a Column attribute outside the slice, undeclared, or bound where it takes a literal), `attribute:event` (an event on a call, another event than onPress, onSubmit or onChange, positional arguments, a second event), `field-block:form` (a YAML value other than a plain one-line scalar), `file` invalid (a stem, a kit name, a component read twice). `writers/fixtures/jsx/refusals/expected.tsv` gives every kind with its reason and range.
- **D24 Coverage kinds.** A tag by its kind (`call`, `element:portable`, `control:if`, `control:else`, `control:each`, `control:query`); an attribute as `attribute:text`, `attribute:expression`, `attribute:key` or `attribute:event` over its range, and its value as `literal` (between the quotes) or `expression:<path|operator|text|bool|call>`; `argument:named`, `text:literal`, `text:expression`, `parameter`, `field-block:args`; `field-block:summary` as a comment.
- **D25 Expected units.** The tests' expected units are `writers/fixtures/console/`, captured from the reader and reviewed, beside the crates that read them; §5.2's `records/console/units/` is not used.

Taken while extending the reader to the kit on 2026-12-17 (§3.6, D26 to D30) and splitting the page from the transport (D31):

- **D26 Bound ID.** `id={expr}` on a portable kind is `Element.anchor`, the Binding `_id`. The local ID beside it is the node's own name `n<k>` (D14): unique in the definition and as stable as the instance names. entaxis-ui.md §5 (Three kinds of identity) allows generated local IDs; the page-unique ID is the anchor the caller supplies.
- **D27 Kit files.** An input `kit/<Name>.jsx` whose stem is a kit name is that kit component: the instance `kit<Name>`, the unit `<Name>.spec`. A file under `kit/` that names no kit component is refused (`file`, invalid), so the reader's kit list and `kit/` cannot drift apart. `spec read jsx kit` writes the kit; screens read alone still resolve kit calls by name.
- **D28 One slot.** `children: html` is the only slot (row 62). Its SlotDecl states `content`: Inline where a Text shows it as a run, Block where a Column or a Row shows it as a body. `cardinality` stays One, the default: 0.6.x requires a body for a callee with `children` (corpus row 57, A:285). Names: `_s_children` the SlotDecl, `_slot` a SlotRef, `_runs` a Text's TextRuns.
- **D29 Exactly the kit's constructs.** A Row and a Text take the attributes of a Column except `as` and the events: the IR puts `as` on a Column (`Element` rule `present(as) implies kind == Column`) and no kit component binds an event. A Row takes neither `name`, `value` nor `required`, which belong to controls on a Text or a Column. A Text holds exactly `{children}`. Otherwise the constructs compose with the slice (a Row in an Each, a bound id in a screen).
- **D30 Expected kit units.** The tests' expected kit units are `writers/fixtures/kit/`, captured from the reader and reviewed as D25. `writers/fixtures/kit-stubs/` is deleted; every test and check takes the kit's units from the reader.
- **D31 Page apart from transport.** The page instance, whose `entry` is the reader's `console`, is `console/page.spec`; the transport stays `console/console.spec`, which checks with `.model/` alone (test `the_transport_checks_without_the_units`). spec batch 2b, not on the pinned d871e02, gives a protocol-2 request the model of the `--with` sources checked alone, and none when they do not check alone; the split keeps `--with .model --with console/console.spec` a model for that read. The pin stays d871e02 and protocol 1.

Taken while building the writer `ui-web` on 2026-12-17 (`writers/ui-web`, served by `spec-ui` as the writer `ui-web`; org decision D-C1 = B, adr-0015). Over `.model/`, `console/page.spec`, `console/console.spec`, the seven units of `writers/fixtures/console/`, the kit's units of `writers/fixtures/kit/` (D36) and the synthetic service `writers/fixtures/console-kinds/kinds.spec` with its test collections (D35), the writer writes `index.html` (34444 bytes), `app.css` (4950) and `app.js` (46080, the runtime); `tests/golden/console-kinds/` holds the first two, and the browser suite of D40 passes against them.

- **D32 Generic renderer.** The writer renders whatever the model's IR holds: every `ui::Page` (its file, title, entry and theme), the Body forms Element, Call, TextRuns, Choose, Repeat, SlotRef and Query, bindings, arguments, slots, event bindings Submit and Press with their action's HttpUse and route, form scopes (`Element.as`) and Query scopes. It holds no screen and no kit. A form it does not render is `ui-web-unsupported` and an IR that breaks a rule it relies on is `ui-web-invalid`, each naming the instance and its form, with the instance's span; nothing is written then. Refused today: a layout request (D39), the kinds Image and Host, the control Dialog, the event Change, a localized message, a route destination, an href outside the site (the IR had no external destination until D56: by the Destination rule `localPageLink` an href is a document of the site's root directory or an anchor of the page; a known one outside it is `ui-web-invalid` naming the Destination and the href, a live one fails in the runtime with a `ValueError` naming the href, and neither is left out of the page silently), an action without a transport, a use without a route of its own, a path outside relative `api/…`, an answer type the runtime does not decode by its declared fields (D42), an expression outside D33's forms, an argument or slot the called component does not declare, a key that is neither a declared identity nor a position (D46), an option of the plugin, and an entry parameter of a type other than `ui::Service`, Text, Natural and Bool, or a page argument that names no parameter, is not of its parameter's type, is missing, given twice or given for a `ui::Service` (D47), and a query parameter of another type than Text, Natural and Bool, or one its use does not bind once by its type (D48).
- **D33 Production HTML and templates.** Org decision adr-0015 B. The writer stages the page (§2.3): calls are inlined, every production Repeat expanded and every production Choose resolved, also inside a live template. It then writes the files of §4.1 by the page's one mapping of elements to HTML, in Rust: `writers/ui-web/src/compile.rs` maps each element to its tag and attributes, `html.rs` writes them. `index.html` holds everything production as HTML, instance paths included, which the browser shows without script, and one `<template>` per live node in its place: a Query, a live Repeat and a live Choose, whose else branch is a second template that shows while the test is not true. The live program in `<script type="application/json" id="ui-live">` (schema `ui-web/3`) holds the HTTP uses, the declared types of their answers (D42) and the bindings that `data-ui` attributes and `ui:<n>` comments name: a template's test, list and key, or Query; an element's live attributes, form scope and the action it submits or presses; a live text. `app.js` holds no mapping of elements and creates no element: it clones a template's content for a Query, for each item and while a test holds, and fills the marked attributes and texts. Why B: the page shows its production content without script (accessibility), and static documents, such as org's offline `index.html`, move to ui-web (adr-0020). It replaces the writer's first program, a JSON tree that `app.js` turned into the DOM, with which the page showed nothing without script. Bindings are parsed from their canonical text: field paths, text, natural and Boolean literals, members (D21), `==`, `!=`, `and`, `or`, `not`.
- **D34 Instance paths.** A page-unique ID is the instance path: the IDs of the enclosing elements (an anchor's value where the element binds one) and the key of each enclosing repetition item, joined by `.`, every byte outside `[A-Za-z0-9-]` of a segment written `_XX`. The writer writes it where every segment is production; inside a live repetition the runtime binds each item's path once and fills the IDs below it from it. A field's input, a tab's radio and a hint take the path of their element with a suffix.
- **D35 Service types and S-1.** The entry argument of type `ui::Service` takes the service types of ui-model's view that carry a collection. spec 0.1 carries none, so `spec build --target ui-web` of a page that binds a `ui::Service` answers ui-model's `missing-collection`, naming the first record type outside the IR's package `ui` and gap S-1; a page without such an argument needs no collection. The tests give the synthetic types their collections through `ui_web::render_with_view` (`COLLECTIONS_UNTIL_S1` in `writers/ui-web/tests/console.rs`); nothing derives one from a name. ui-model's view also lists the model's closed sets, so a closed-set input has its members.
- **D36 Kit units.** The writer takes the kit's units as the reader writes them from `kit/` (§3.6, D30), whose expected answer is `writers/fixtures/kit/`; no hand-written unit stands in for them, and the writer holds nothing of the kit. The hand-written stand-in of the writer's first tests is deleted; over the reader's units the golden `index.html` and `app.css` stayed byte for byte as they were, since every kit root binds its anchor and its local ID (`n0`, D26) is in no page-unique ID (D34). A call that passes an argument the called component does not declare, as the deleted check stubs' Stack did not declare `id`, is `ui-web-invalid`.
- **D37 Answers.** Replaced by D42, which decodes every answer by its declared fields. Before it, the runtime decoded the IR-1 answer types and lists of them only. An instance of `GET api/<collection>` is `{name, type, state, values}` (run.md rev 3) with `values` keyed by field; it becomes a `ui::ServiceInstance` with `id` the name and `values` the entries in the answer's order, each value shown as its canonical text (S-2). A trace line's `outcome` becomes a `StepOutcome` member, an absent `violations` the empty list.
- **D38 Requests.** A form's draft is read from its controls when it is submitted: a TextField's text, a NaturalField's digits as a natural kept exact, a Checkbox's state, the checked Option's value as a member; it is sent as tagged values. Every POST carries an `Idempotency-Key` `<ms>:<nonce>` (run.md rev 3), a new nonce per submission, and is never retried. A failed request shows `HTTP <status>: <code>: <error>` for the API's error body `{code, error}`, and its run error by name when the step stopped with one (D43), else at most 200 characters of the answer, `network: …`, `bad answer: …`, or `no answer; the outcome is unknown` after the use's timeout. The page never calls `api/_dev/`.
- **D39 Layout and theme.** An element with a layout request is refused until the layout library's built-ins exist (org adr-0040); the page flows in the browser. `app.css` is the page theme's tokens as custom properties, the theme of the same name for the other scheme under `prefers-color-scheme`, then the fixed style sheet `writers/ui-web/runtime/app.css`: the kit's variants and the structure classes `ui-*` of the controls, with tabs as native radio groups. All pages of a model share one theme.
- **D40 Browser test.** `writers/ui-web/tests/browser/` is test code only: a server that serves the golden `index.html` and `app.css` with the runtime at `/` and answers `api/…` from a fixture whose rules stand in for the service's machine, and a Playwright suite with two browser contexts and the page clock: one actor sees the other's move after its poll, a refusal shows by name, a draft keeps its text and focus through a poll, failures keep the last values, a field in error and a step stopped with a run error show the run error by name (D43), only the list and event paths leave the page, every ID is unique; and a context with JavaScript disabled sees the title, the types and their declarations, no live part, and reads nothing from the API.
- **D41 Golden output.** The expected output is `writers/ui-web/tests/golden/console-kinds/`, beside the crate, as D25 placed the reader's units; §5.3's `records/console/web/` is not used. The service fixtures of the demo (expenses, callbacks) and `console-unsupported` are not added: the synthetic model covers their constructs, and the unsupported input is a unit of the test (a Duration input until D76, a `Map<Text, Natural>` input until D79, a `Set<Text>` input since).

Taken with org while replacing the runtime's decoders on 2026-12-17:

- **D42 Answers by their declared types.** The writer emits into the live program (`types`, schema `ui-web/3`) each answer type of the page's uses and every record type and closed set its fields reach, with what the model declares: a record's fields in declaration order, each with its name, its spec-model/1 type, whether it is required (no default and no `Option`) and its default; a closed set's members (`writers/ui-web/src/answer.rs`). `app.js` decodes any record type, and a list of one, by those fields alone (`decodeAnswer`, `decodeJson`); the two decoders of `ServiceInstance` and `TraceLine` are gone. Keys the declared type does not name are ignored, such as an instance's `type`: the type states what the page reads, and the API may carry more. A missing required field, or one whose value is not of its type, fails by its name (`ui::TraceLine field outcome: "jumped" is none of Moved, …`), shown as `bad answer: …`. Wire forms: Text a JSON string, Natural a JSON integer kept exact, Bool a Boolean, a member its name or its name with the first letter lowered (`moved`), `Map<Text, V>` an object, `List<T>` an array; a List of a record type of a Text key and at most one more field may also be an object keyed by that key, which is how the API gives an instance's `values` (its key-only `ValueEntry` keeps the entry's value as the untyped value of S-2). So the declared type names the API's members: `ServiceInstance` names the instance `name`, as run.md rev 3 does, where D37 renamed it `id`; the screens bind `instance.name`. The writer compiles each answer type's `check` clauses within the expressions the runtime evaluates (field paths, text, natural and Boolean literals, members, `==`, `!=`, `and`, `or`, `not`, `implies`, `present`, `absent`, `unique` and `identity`) into the type's `checks` (`{clause, test}`), and the decoder holds every decoded record to them, also an entry of a keyed object, three-valued as the checker holds them: a clause that is false fails the answer by the type and the clause (`ui::ServiceInstance: the check name != "" of ui::ServiceInstance fails`, shown as `bad answer: …`), one that is unknown holds. So an empty name or a refusal on another outcome than `moved`, which the old decoders refused and the first generic decoder let through, is refused again. The decoder decides what the checker leaves open where a decoded record settles it, and no IR rule is bent to fit it (the phase 1 precedent): a decoded field is decoded or absent, never unknown, so `present(x)` and `absent(x)` are true or false there, and `TraceLine`'s `present(refusal) implies outcome == Moved` is checked as the model states it; `unique(l)` holds when no two items of `l` are equal, records and maps part by part (`equal`); `identity(f)` holds on a record where `f` is present and across each list of records of the type, as an array or as a keyed object, where no two items share `f` (`holdIdentities`: `List<ui::ServiceInstance>: the check identity(name) of ui::ServiceInstance fails: items 1 and 2 share "t1"`). A clause outside those expressions is not skipped silently: the writer lists it by its canonical text in the type's `unchecked`, and the decoder does not hold it. Every clause of the console's answer types is checked; a probe's `total > 0` and `count(lines) <= 9` stay unchecked (`<` and `count` are outside the expressions). The writer refuses an answer type that is no record type of the model, and a field the runtime cannot decode (an event, a derived field, Decimal, Duration and the other types outside the forms above) with `ui-web-unsupported` naming the use, the type and the field.
- **D43 Run errors.** run.md rev 5 (adr-0044): a step whose guard, update or `require`, or a derived field one of them reads, stops with a named run error (an `Integer` or `Natural` overflow, a division by zero) answers 500 `{code: "run-error", error, runError, effect}`, `runError` the run error's own code (`number-overflow`); a read stays 200, leaves a derived field in error out of `values` and names it in `runErrors`, an object from field to code, absent when empty. The model declares both: `ui::ServiceInstance.runErrors : List<RunErrorEntry> = []` with `RunErrorEntry {field, runError}`, decoded from the API's object by D42's keyed form as `values` is, and `ui::FormScope.runError : Text = ""`, the run error's code of a failure that is one, set by `failed (error, runError)` and cleared by the next submission (`.model/live.spec`). The runtime takes the code from the 500's body (`runErrorOf`); the error text stays `HTTP 500: run-error: <error>`. The screens show both by name: InstanceView lists a field in error among the values as `<field>: run error <code>`, and TraceLine's failure display shows `Run error <code>: <error>` in place of `Request failed: <error>`. Neither is dropped: a field in error is never shown with an old value, and a run error is never shown as an anonymous failure.

Taken while closing org gap G2 on the reader side on 2026-12-17 (D44), and on the bare-name misread the reading of a consumer's screens showed (D45):

- **D44 Components without args, plain-value parameters.** A consumer whose data is all live has screens that take only plain values and an entry component that takes none. A field block without `args`, with or without `summary`, also an empty one, is a component without parameters (corpus row 72, accepted by 0.6.x): its Component states neither `parameters` nor `slots`, and no `field-block:args` is covered. A parameter's type is written as authored, `Text` as well as `ui::Service`; the reader infers no parameter and checks no type (S-4). Still refused, each with a fixture in `writers/fixtures/jsx/refusals/`: an `args` entry without a parameter, empty or holding the slot `children: html` alone (`declaration`); `args` with an inline value and a parameter type that is no plain scalar (`field-block:form`); parameter lines without the `args` key, as part of the entry above them (`field-block:form`); `{children}` without `args` (`composition`, invalid); a file without a field block (`declaration`, whose reason no longer says the block holds args). The expected units are `writers/fixtures/parameters/`, the reader's answer to the synthetic `writers/fixtures/jsx/parameters/` (Overview without `args`, Footer with an empty field block, Section with `title: Text`), captured from the reader and reviewed as D25: `spec read jsx writers/fixtures/jsx/parameters --with .model --with writers/fixtures/kit` writes them unchanged (`read jsx: 3 units, 55 declarations; coverage 37 mapped, 2 as comments, 0 refused`), and with `.model/` and the kit's units they check with 0 errors, 0 warnings and the 69 open obligations of `.model/`. The IR is unchanged: `Component.parameters` defaults to the empty list. The writer's side stayed with D32, which refused an entry parameter of a type other than `ui::Service` until D47 bound plain values from the page's arguments.
- **D45 Bare names in scope.** D21 read every one-name operand of `==` or `!=` as a member, so `<If test={state == machine.initial}>` inside `<Each … as="state">` compared the member `state`, not the item, and the writer, which takes a one-name operand that no dependency lists as a member, never showed its branch: a silent misread, a defect of the reader (org adr-0010). Now a one-name operand that names a name in scope is a field path of that name and a dependency; only a bare name in no scope is a closed-set member, as D21 reads it. In scope where a binding stands: the component's parameters and its slot, then each enclosing Each item (in the repeated child and its `key`, not in `of`), Query scope (in its body, not in its arguments) and form scope `as` (in its element's own attributes, whose events submit it, and in its body). The scope comes first: a name in scope is a path even where only a member makes sense, such as an item named `Failed` compared with a field whose type the reader cannot know; once the request carries the model (S-4), the reader checks a member operand against the closed set of the other side and a name in scope against its type. The expressions' canonical text is unchanged, a path of one name prints as the member did; the units differ only in the dependencies. The console's and the kit's units are unchanged: none of their operands names a name in scope. The expected units are `writers/fixtures/scope/`, read from the synthetic `writers/fixtures/jsx/scope/` (StateList: the item `state` compared with `machine.initial`; NaturalHint: `input.kind == Natural`, a member in no scope; KindBadge: the parameter `kind` compared with the member `Member`), captured from the reader and reviewed as D25: `spec read jsx` writes them unchanged (`read jsx: 3 units, 65 declarations; coverage 53 mapped, 3 as comments, 0 refused`), and with `.model/` and the kit's units they check with 0 errors, 0 warnings and the 69 open obligations of `.model/`. `writers/ui-reader/tests/scope.rs` also reads the boundaries: an item after its Each, a Query and a form scope outside theirs, a name shadowing a member, the slot.

Taken while closing the consumers' gaps of the writer (entaxis-studio's G3 and its screens' titles, spec batch 2b, the D42 follow-up) on 2026-12-17:

- **D46 Keys by identity or by position.** A repetition keys its items by a declared identity or by their position: `ui::Repeat.keyBy` is `Identity`, the default, with the field path `key`, or `Index`, without one, the item's index from 0 (`.model/ir.spec` RepeatKey, records/ir-mapping.md, after the console). Studio's diagnostics and trace lines have no member that identifies them, and step 0 repeats per instance. A screen never keys on a value that can repeat: a record type declares the field that identifies its items with `check identity(<field>)`, an open obligation, as `.model/service.spec` does for the name of a service type, field, event, input and instance, the index of a transition and the field of a value or run error entry; the item itself is a key in a list its owner declares `unique`, as `ServiceType.states`, `ServiceEvent.refusals`, `ServiceInput.members` and now `TraceLine.violations`. The writer types each key through the model (the parameter types of a component, `Loaded<T>` of a Query, `FormScope<A>` of a form, the item type of a list) and refuses with `ui-web-invalid`, naming the Repeat, the key and the type, a key path that is neither the item nor a field of it, a field its type does not declare `identity`, the item of a list no type declares `unique`, a key by position with a key path and a key by identity without one; every key of the seven screens passes. A live list keyed by position binds the index to the variable `pos`, its key and the segment of its instance path (`trace.lines.0.line`): a surviving position keeps its nodes and takes the new item. A position is no stable key (entaxis-ui.md §5), so such a list holds no form scope, event binding, value control or tabs, refused by name. The runtime refuses an item without a key or with the key of another (`itemKeys`), where it dropped the item before: the read or the submission fails with `bad answer: the key name "t1" occurs twice in the list` and keeps the previous view. A list that repeats a declared identity or breaks a declared `unique` fails earlier, in the decoder, by its type and clause (D42); `itemKeys` guards the keys of every other list. The reader writes a key by position from `keyBy="index"` on an Each (D49). The synthetic trace page of D50, its golden `writers/ui-web/tests/golden/trace-page/trace.html` and the browser test cover a trace whose step 0 repeats.
- **D47 Entry arguments.** Studio's screens take `title: Text`, which the reader writes since D44, where D32 bound a `ui::Service` alone. `ui::Page.arguments` (`.model/page.spec`, records/ir-mapping.md, after the console) are `ui::Argument`s that bind the entry's parameters of plain values when the page is built: Text by a literal or a binding of a text, Natural and Bool by a binding of a constant (`50`, `true`); a parameter of type `ui::Service` takes the service view of the model as before (D35), and an entry may declare no parameter. The writer shows the bound values as production HTML, as any build-time value. It refuses with `ui-web-invalid`, at the argument or the page and naming both, an argument that names no parameter of the entry, a value not of its parameter's type (`the text "50" is no Natural, the type of the parameter limit`), a binding that names anything, a missing argument, one given twice and one for a `ui::Service`; a parameter of another type (a record, a list, a closed set) is `ui-web-unsupported`. Each rule is the writer's; the `Page` rule `entryArguments` that states them is one more open obligation of `.model/`. The trace page of D46 takes its title so.
- **D48 Query parameters.** spec batch 2b (A-8) gives GET routes query parameters: each URL parameter is the percent-encoded JSON text of one tagged value (contracts §1), and a parameter given twice is `bad-input`. `ui::HttpRoutePlan.queryParameters` declares their names and types (`ui::Parameter`s, on a GET only), and `ui::HttpUse.queryArguments` binds their values: a literal text, a binding of a constant (`true`, `50`) or a binding of one of the use's `fields`, which the Query's arguments give as they give a path placeholder (`.model/http.spec`, records/ir-mapping.md, after the console). The writer puts them in the use's `query` of the live program, `[name, kind, value]` in the route's order with `kind` the tagged value's (`text`, `nat`, `bool`), and refuses by name a parameter of another type (`ui-web-unsupported`), an argument that names no parameter, a missing one, one given twice, a value not of the parameter's type, a binding that is neither a constant nor a field of the use, a field the Query does not give, and query parameters on a command (`ui-web-invalid`). The runtime sends each parameter once, in that order, as `name=` and `encodeURIComponent(<the JSON text of its tagged value>)`, naturals exact (`queryString`), and fails the request by name on a value that is absent or of another kind; a change of a bound value reloads the source, as a path does. The trace page of D46 reads `GET api/trace?limit=…&initial=…`, `limit` the page's argument through a field and `initial` a constant; the browser test's server decodes and checks each parameter as the service does and answers a repeated, missing, untagged or mistyped one with `bad-input`. The open `HttpRoutePlan` and `HttpUse` rules are two more obligations of `.model/`.
- **D49 A key by position in JSX.** `<Each of={list} as="item" keyBy="index">` and one repeated child without `key` is a Repeat keyed by position: the reader writes `keyBy = Index` and no key, the IR of D46. An Each attribute rather than a key expression, since the position is no value of the item and spec 0.1 has no index expression (`indexed-path.jsx` stays refused as inexpressible); `index` names the IR's member and the 0-based index the writer binds. Without `keyBy` the child needs its `key` as before (row 50). Refused with `attribute:key`, invalid: `keyBy="index"` beside a `key` on the repeated child, at the key (`a key by position (keyBy="index") takes no key on the repeated child`), and `keyBy` of another value or bound, at the attribute; `writers/fixtures/jsx/refusals/49-each-key-by-*.jsx` and `expected.tsv` hold both. The attribute is covered as `attribute:text` and its value as `literal`. Studio's diagnostics and trace lines can key so; the units of the console, the kit and the reader's other fixtures are unchanged.
- **D50 The trace page through the reader.** The synthetic trace page of D46 to D48 is the screen `writers/fixtures/jsx/trace/Trace.jsx`, read by the reader into `writers/fixtures/trace/Trace.spec` (captured from the reader and reviewed as D25: `writers/ui-reader/tests/trace.rs` requires it byte for byte, `read jsx: 1 units, 52 declarations; coverage 49 mapped, 1 as comments, 0 refused`), where it was hand-written IR. It calls the kit (Stack, Heading, Paragraph, Collection), so the writer test builds it from `.model/`, the read unit, the kit's units of `writers/fixtures/kit/` and the screen's page and transport, and the golden `trace.html` and the browser test take that output. Its page (`writers/fixtures/jsx/trace/page.spec`: the Page with its arguments) and transport (`transport.spec`: the route and the use with their query parameters) stay hand-written spec 0.1, as `console/page.spec` and `console/console.spec` do, since no JSX form writes a page, a route or a use. No hand-written component unit remains in a fixture: `writers/fixtures/console/`, `kit/`, `parameters/`, `scope/` and `trace/` are the reader's answers, which its tests hold byte for byte; `console-kinds/`, `todo-demo/` and `todo-docker/` are service models and the top-level `fixtures/` holds 0.6.x sources, none of them IR. The writer's tests still state small IR probes inline (`writers/ui-web/tests/console.rs`), one form each, to render or to refuse.

Taken for the document kinds on 2026-12-17 (D51 to D58). Org decided that ui-web renders the catalog contract `contracts::document` as static pages (decision B: static HTML and templates), through a lowering of a document into the IR and the writer's one mapping of elements to HTML (D33). The lowering waits for the spec pin move (protocol 2) and the contract on spec main; what follows needs neither. records/ir-mapping.md, document kinds, maps each change. The synthetic guide page `writers/fixtures/jsx/document/Guide.jsx`, read by the reader into `writers/fixtures/document/Guide.spec` (captured from the reader and reviewed as D25; `writers/ui-reader/tests/document.rs` holds it byte for byte), with its page beside it (hand-written spec 0.1, as D50's), renders to the golden `writers/ui-web/tests/golden/document-page/`, which the browser test reads with JavaScript disabled and holds to an accessibility smoke check.

- **D51 Heading levels.** `ui::Semantics.level` binds the level of a heading, a Natural from 1 to 6 known when the page is built (`.model/semantics.spec`); the resolved `Instance.level` carries it, `check level >= 1 and level <= 6`. ui-web writes a Text of role Heading, and a Heading, as `h<level>`, `h1` without a level, and a Subheading as `h2` as before. It refuses with `ui-web-invalid`, at the Semantics and naming the value, a level outside 1 to 6 or of another type (`the level the text "2"`), and a level on any role but Heading; a level known only at run time is `ui-web-unsupported`, since the level is the tag, written when the page is built. JSX: `level` on a Text, bound (`level={level}`), and the kit component `SectionHeading` (`id`, `level: Natural`, `children`), a Text of role heading, which a screen calls with `level={2}`: the slice reads a natural number in canonical digits as the whole value of an attribute (coverage `expression:natural`), a constant as D47's `50` is. A number in another form or place stays refused (`47-number-literal.jsx` now holds `{1.5}`), and so are `level` on another kind and `level` as a text (`attribute-portable-column-level.jsx`, `attribute-portable-level-text.jsx`). `spec read jsx kit` writes 18 units (`read jsx: 18 units, 269 declarations; coverage 253 mapped, 18 as comments, 0 refused`), the guide 1 (`read jsx: 1 units, 66 declarations; coverage 43 mapped, 1 as comments, 0 refused`); the console's units are unchanged. Open obligations: `present(level) implies role == Heading` joins the `present` rules of Semantics and Instance, and `headingLevel(level)` is one more (the value of a binding at check time). The guide shows a heading of every level, and the browser test holds one h1 and no skipped level. The lowering gives a document's title level 1 and each section one more than the section that holds it; a section below level 6 is its refusal.
- **D52 Lists.** The element kinds OrderedList, UnorderedList and ListItem (`.model/ir.spec`, also kinds of a resolved Instance): a list holds list items, a list item holds runs as a Text does, not children (the contract's items are texts). ui-web writes `ol`, `ul` and `li`, with the variant as the class, and the style sheet keeps their markers (`ol, ul:not(.Column)`); a Collection stays a control, a `ul` without markers. The writer holds the structure, which the checker leaves open (`listItems`, quantifiers): a list holds only list items, and calls, slots, repetitions and choices between them are transparent, so a live item is a template inside the list; an element of another kind or text runs in a list, and a list item outside one, are `ui-web-invalid` by name; a role or a label on a document's block is `ui-web-unsupported`, since its kind is its semantics and nothing of it may be dropped. JSX: the portable kinds OrderedList, UnorderedList and ListItem, each taking `id`, `variant` and `key` only (any other attribute is `attribute:portable`, invalid); a list holds nodes or `{children}`, an item exactly `{children}`, as a Text does (D29). The refusals' reasons follow: `{children}` is the one child of a portable kind, and Grid and Link are refused as `the portable kind Grid` (`03-grid-kind.jsx`). The kit gains `BulletList`, `NumberedList` and `Item`, without variants: `read jsx: 21 units, 294 declarations; coverage 274 mapped, 21 as comments, 0 refused`, the guide `read jsx: 1 units, 109 declarations; coverage 69 mapped, 1 as comments, 0 refused`. One more open obligation, `listItems`. The guide shows a bullet list and a numbered list, and the browser test holds two lists of list items with their markers, disc and decimal. The lowering writes a Bullets block as an UnorderedList and a Numbered block as an OrderedList, one ListItem per item, and the trait Listed as an UnorderedList of the instances' names.
- **D53 Quote.** The element kind Quote holds runs, as a list item does (the contract's Quote reads `text`); ui-web writes it as `blockquote`, the variant as the class, set apart by a rule at its start in the style sheet. It is a document's block as D52 says: no role, no label, and not a child of a list. JSX: the portable kind Quote with `id`, `variant` and `key`, holding exactly `{children}`; the kit component `Quotation`: `read jsx: 22 units, 303 declarations; coverage 281 mapped, 22 as comments, 0 refused`, the guide `read jsx: 1 units, 116 declarations; coverage 73 mapped, 1 as comments, 0 refused`. No obligation. The guide shows a quote, which the browser test finds by its role blockquote. The lowering writes a Quote block as a Quote of its runs.
- **D54 Table.** The element kinds Table, TableRow, HeaderCell, Cell and Caption: a table holds at most one caption, its first child, then rows; a row holds header cells and cells; cells and the caption hold runs (the contract's cells are texts). ui-web writes `table` with the `caption` first, the leading rows of header cells known when the page is built as `thead` and every other row, live template or expanded item as `tbody`, and `tr`, `th` and `td`. A header cell's scope is its position, not a field: `scope="col"` in a row whose cells are all header cells, `scope="row"` in any other row, also in a template. The writer refuses by name, at the Table, a caption that is not its first child, a second one, or one inside a repetition or choice; and, as D52, an element of another kind or text runs in a table or a row and a caption, row or cell outside its parent. JSX: the portable kinds Table, TableRow, HeaderCell, Cell and Caption with `id`, `variant` and `key`; the kit components `DataTable`, `TableCaption`, `TableHeader` and `TableCell` (a kit component may not share a portable kind's name, so a screen writes the portable TableRow itself, as EventForm writes a Column): `read jsx: 26 units, 338 declarations; coverage 309 mapped, 26 as comments, 0 refused`, the guide `read jsx: 1 units, 175 declarations; coverage 113 mapped, 1 as comments, 0 refused`. One more open obligation, `tableParts`. The guide shows a captioned table with a header row and two rows headed by their product, and the browser test holds the table's name, two column headers of scope col in `thead`, two row headers of scope row in `tbody`, and two cells. The lowering writes a Table block as a Table whose header row holds a HeaderCell per column and whose rows hold a Cell per value, and the trait Tabled as a Table captioned by its `title`, one column per field and one row per instance.
- **D55 Inline runs.** A run shows Plain, or as Emphasis, Strong, Code or a Link to its destination: `ui::InlineForm` and `Run.inline` (default Plain), apart from `Run.form`, which says where the text comes from, so a binding or a slot's content may be emphasized; `Run.destination` is a Link run's `ui::Destination` (`.model/ir.spec`; the resolved `ResolvedRun.inline` and `.href`). Org decided the contract carries structured runs, not CommonMark: Plain, Emphasis, Strong, Code and Link{href}. ui-web writes an element's text as staged nodes, plain runs as text and every other run as `em`, `strong`, `code` or `a` around its text (a live run is a live text inside its element, an `a` with a live href the runtime holds to `localPageLink`); adjacent plain runs stay one text, so every page written before is byte for byte the same. Bare text runs (a TextRuns body) stay one node, a `span` when they hold an inline form. Where a text is plain, in an attribute's value, an accessible name, a variant, an href, a form key or a value, an inline form is `ui-web-unsupported`; a Link run inside a link or a button (its text or below it), a Link run without a destination and a destination on another run are `ui-web-invalid`. A literal is never read as markup: until the lowering exists, a literal holding `*`, `_`, a backquote, `[`, `<` or `\` stays text with those characters, escaped as any text, and the lowering will refuse such a text rather than guess its markup; no Markdown is parsed. No JSX form: the slice reads one-line text runs and refuses text beside elements (rows 34, 37), and the runs come from the contract through the lowering; the guide page, read from JSX, holds none, and the writer's tests hold their HTML. Two more open obligations, both of ResolvedRun (`present`, and `localPageLink`, a text pattern); Run's rule joins its `present` rules. The lowering writes a contract run as a Run of form Literal with its inline form, and a Link{href} as a Link run whose destination holds the href.
- **D56 External destinations.** `ui::Destination.external` holds an external address, an absolute http or https URL (`^https?://`, a host of dot-separated labels of letters, digits and `-`, an optional port, then a path, query or fragment of URL characters; no user name and no other scheme), literal or bound; a destination is a route with its argument, an href or an external address, one of them, and `externalLink` is the open text-pattern rule (`.model/ir.spec`; the resolved `Instance.external` and `ResolvedRun.external`). D32 refused every href outside the site because the IR had no external destination; now ui-web writes an external address, of a Link or of a Link run (D55), as `a` with `href` and `rel="noopener"` and no `target`, and keeps the refusal for everything else: a known href outside the site (`localPageLink`), a known external address that is no absolute http or https URL (`javascript:`, `//host`, `ftp:`, a user name, a space), and a destination with both, are `ui-web-invalid` by name. A live address is marked `ext` in its element's binding, and the runtime holds it to the same pattern (`EXTERNAL_LINK`, `liveAttribute(name, value, {external})`), failing by name as a live href does; the node test holds both patterns, and the writer's unit test the Rust one (`external_link`) on the same cases. No JSX form: the contract's links are runs (D55), which have none. Five more open obligations: `externalLink` of Destination, Instance and ResolvedRun (a text pattern) and `absent` of Instance and ResolvedRun. The lowering writes a Link{href} whose href is an absolute http or https URL as a Link run to an external destination, one to a document of the site as one to an href, and refuses any other.
- **D57 Code language.** `ui::Element.language` names the language of a code block, a Text of role Code, literal or bound (`.model/ir.spec`; the resolved `Instance.language`). ui-web writes the block as before, `pre` and `code`, now with the class `language-<x>` on `code`, the convention highlighters read; the language must be known when the page is built and be safe in a class, `^[A-Za-z0-9][A-Za-z0-9_+#.-]{0,31}$` (`c++`, `c#`, `objective-c`, `vb.net`), else it is `ui-web-invalid` by name (`ui-web-unsupported` when live), as is a language on anything but a code block. Nothing is highlighted and no token is colored: the code is its text, escaped (0.6.x `CodeView` colored the reader's copy at publication, which belongs to a highlighter of the target). The style sheet frames a code block. JSX: `language` on a Text, literal or bound, refused elsewhere (`attribute-portable-column-language.jsx`); the 0.6.x kit component Code joins `kit/` with a new body, a Text of role code with `language={language}`, and without the 0.6.x `filename` label and the variant bound to the language: the contract's Code block has no file name, and a language is no presentation variant. `read jsx: 27 units, 352 declarations; coverage 321 mapped, 27 as comments, 0 refused`, the guide `read jsx: 1 units, 190 declarations; coverage 123 mapped, 1 as comments, 0 refused`. A code block of the slice holds one line, as every call's text body does; a code block of several lines comes from the contract through the lowering, and the writer keeps its line breaks (`pre`). Two more open obligations: `codeLanguage` of Element (a path through `Option` and a text pattern) and of Instance (a text pattern). The guide ends with a shell command, which the browser test reads in `pre > code.language-shell`. The lowering writes a Code block as a Text of role Code whose language is the block's, and refuses a language that is not safe.
- **D58 Pages below the site's root directory.** `ui::Page.file` is page-safe segments joined by `/`, the last a document name (`guide/start.html`): `.model/page.spec` drops the decided `count(split(file, "/")) == 1`, and the open `pageFile` holds `^([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html$`; the contract will allow such paths, checked by a clause. A local href names a document of the site from the site's root directory, as `Page.file` does (`localPageLink`, `^(([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html)?(#[a-zA-Z0-9_.-]*)?$`). ui-web writes each page to its file and `app.css` and `app.js` once, in the root directory; a page `d` directories deep links them as `../` `d` times, writes every known local document link from its directory the same way (`../index.html`; an anchor of the page as it is), and puts that way up in its live program as `root` (absent at the root, so every page written before is byte for byte the same), from which the runtime writes a live local href (`liveAttribute(name, value, {root})`) after holding it to the same pattern (`LOCAL_LINK`); a program whose `root` is no way up is refused before anything is bound. An external address is written as it is. A file that is no such path is `ui-web-invalid` by name (`a.b/c.html`, `a/.html`, `a b/c.html`, and `spec_protocol::path_problem`'s empty, `.` and `..` components). The guide page moves to `docs/guide.html`; the browser test reads it there, with its style applied from `../app.css` and, with JavaScript, the runtime from `../app.js` without an error; the writer's tests hold the links of a page two directories deep, and the node test the runtime's. No new obligation: both rules were open. The lowering writes a document's `path`, which has no extension, as the page file `<path>.html`, and refuses a path that is no such file.

What the lowering of `contracts::document` writes, per D51 to D58, once the spec pin moves to protocol 2 and the contract is on spec main: a `ui::Page` per Document (`path` + `.html`, `title`), whose entry component holds the title as a heading of level 1, its blocks, then each section's title as a heading one level deeper and its blocks and subsections in order; Paragraph as a Text of role Paragraph, Bullets and Numbered as lists of items, Code as a code block with its language, Quote as a Quote, Table as a Table with a header row of its columns and a row per Row, Tabled as a captioned Table of the instances' fields, Listed as a list of the instances' names; every text as structured runs, Link{href} to an href or an external destination. It refuses what the IR cannot hold rather than guess: a section deeper than level 6, a literal holding markup characters, an unsafe language, a path or href outside the patterns, a row whose cells do not match its columns. Its read units and pages come with their own fixtures and golden pages beside the guide's.

Taken for the spec pin move to batch 2b on 2026-12-17 (D59 to D69). The writers pin spec main at 0078078 (spec batch 2b, spec-plugin/2), the only revision on spec main that has the features the console waited on; records/ir-mapping.md maps each IR change. The spec command line at that commit checks every unit set of the tests with 0 errors.

- **D59 spec-plugin/2.** spec-ui speaks spec-plugin/2 only (`spec_ui::PROTOCOL`, `Version::V2`): it parses every request as /2 (`Request::from_json_as`) and refuses a request of /1, and each answer names /2. A plugin declaration says `protocol = 2`; spec refuses a writer of /1 on a model /1 cannot carry, which is every console model now: `FAIL todo-console ui-web write-plugin ui-web: unsupported-protocol: plugin ui-web speaks spec-plugin/1, which cannot carry this unit: the model holds the expression `index`, … `quant`, … `var`, which no model of spec-plugin/1 has; declare `protocol = 2` once its program reads it` (D68). The protocol test sends a unit with a query and a quantifier over /2 and holds both to reach the writer. ui-web's answer types read the new expressions (quantifier, variable, `instances`, index) as clauses it does not decode, as before for any rule the runtime cannot evaluate.
- **D60 Collections from the model (S-1 closed).** ui-model reads `TypeDecl.collection`, which spec batch 2b sets on every type a unit's `std::build::Api` serves (contracts.md §1, Service collections); `MissingCollection`, the fixture stand-in `COLLECTIONS_UNTIL_S1` and the missing-collection stop are gone, and nothing derives a collection from a name. The console's build joins the service with the IR, so the IR's own record types get collections too; the writer takes the types outside the IR's package `ui` and refuses, with `ui-web-invalid`, a `ui::Service` argument in a model that serves no other type (no `std::build::Api`, or one that serves only the IR's types). `writers/fixtures/console-kinds` declares `kindsApi : Api`, and `writers/fixtures/todo-docker` is spec's `examples/e2e/todo-docker/todo.spec` at the pin, unchanged (its README names path and commit). The runtime calls the routes of run.md rev 5 and docs/e2e.md §4: `GET api/<c>` with `values` as an object of tagged values (A-1), `POST api/<c>/{id}/{event}` with tagged `args` and `out` and boolean `facts`, the answer line with `violations` (A-3), errors `{code, error}` (A-6), and an Idempotency-Key whose time follows the service's after a `key-expired` answer (`keySkew`). The browser harness answers a path no route has with the router's 404 text and another method with 405, and refuses facts that are not booleans and arguments that are not tagged. A gap for spec: an IR type whose derived collection equals a service type's (`Page`, `Element`, `Service`, `Action`) fails the console's build with `duplicate-collection`.
- **D61 Query parameter names.** A live source's query parameter is an identifier, `^[A-Za-z_][A-Za-z0-9_]*$`: `fact.done` is `ui-web-invalid` (the service reads `fact.<n>` as a fact). The runtime writes each parameter once as `<name>=` and the percent-encoded JSON text of one tagged value, in the route's order, exactly as queries.md §4.3 gives the URL (`GET api/<c>/{id}/queries/{query}?…`); a repeated one is `bad-input`, which the harness holds.
- **D62 Names against the request's model (S-4 closed).** The reader takes `ReaderRequest.model`, the `--with` sources checked alone (`spec read jsx console/screens --with .model --with console/console.spec --with <kit units>`), and resolves every name of a screen against it (`writers/ui-reader/src/resolve.rs`): each path field by field through `Option` and `Map` with generic arguments, a member against the enum or closed set of the other side of a comparison (D45 against the closed set), a test as a Bool and `of` as a list or set, a Query's source as a query `ui::HttpUse` with its fields and the scope `ui::Loaded<answer>`, a form scope `ui::FormScope<answer>`, an action's parameters, a call's component and its parameters with their kinds. A problem is `jsx-invalid` at the JSX position (`bad/TypeView.jsx:8:15: error[jsx-invalid]: path: …`) with a refused coverage entry, and nothing is written. A construct that needs the model in a request without one is `jsx-model`, naming plugins.md §6.5 and the `--with` sources. The kit's names (`KIT`) no longer stand in for the model.
- **D63 Value provenance (S-3 closed).** A literal attribute that lands in a plain field has the provenance `instance:<n>/value:<f>` at the text between its quotes: `id` and `as` of an element, `item` of a repetition, `source` and `as` of a query (§3.4). spec-plugin/2 accepts value nodes; spec holds each to the field it names. The console's read is `read jsx: 7 units, 522 declarations, 16 other nodes; coverage 474 mapped, 7 as comments, 0 refused`.
- **D64 Value types (S-2 closed).** spec 0.1's built-in `Value` (contracts.md §1, the tagged sum of bool, nat, duration, text, member, ref and list) types the service's values and the draft: `ValueEntry.value : Value`, `FormScope.draft : Map<Text, Value>`, `Term.value : Option<Value>`, `RecordPrecondition.input : Map<Text, Value>`, and the console's `args` parameter `Map<Text, Value>`, where host types stood. The runtime decodes a `Value` as the tagged value it is, and a keyed entry has exactly its two fields; the golden console changes only in the `value` field of ValueEntry in the live program. The reader types every path it resolves and refuses one that reads into a Value (`a Value has no field `kind``) and an argument of another kind than its parameter.
- **D65 Run errors at the pin.** Re-verified against run.md rev 5 (a design on spec's branches, not on spec main) and docs/e2e.md §4 at the pin: the runner's service answers a step stopped by a named run error with 500 `{code: "run-error", error, runError, effect}` and lists a derived field in error in an item's `runErrors`; the runtime and the screens name both as D43 says, unchanged. The service spec builds at the pin is the Go service, which ends a run error in a panic that closes the connection without an answer (adr-0022): it sends neither, so the console shows the failure as one (`network: …`) and keeps the last values. The harness's `failing.panic` and a browser case hold that. The Go service also handles no Idempotency-Key and sends no `Spec-Service` header (a gap of spec's Go service, A-9).
- **D66 Obligations the checker now decides.** `spec check` of `.model` with the console's and the kit's units at the pin: 94 open obligations before, 66 after, 0 errors. Every obligation whose comment named a feature batch 2b has (quantifiers, projections, `matches` and the text built-ins, keys and the map index) is the rule its comment names, as a check: 28 closed (FormLayout.distinctKeys, FormRequirements.disjointInputs, RecordStore.targetSymbols, HttpRoutePlan.distinctQueryParameters, .safePath, .bodyMembers, HttpBinding.fieldsMapped, HttpUse.afterCommands, EventBinding.actionArgumentsMatch, Module.distinctSymbols, .distinctRouteNames, Component.distinctNames, Element.noBareRuns, Call.argumentsMatch, .slotsMatch, Query.queryArgumentsMatch, ResolvedRun.localPageLink, .externalLink, Instance.safeId, .localPageLink, .externalLink, .codeLanguage, Frame.showsTrack, Variants.selectorName, Page.pageFile, ServiceEvent.distinctInputs, ServiceType.collectionSegment, Service.distinctTypes) and 5 split into a check and the part still open (RecordStore.policiesWritable, HttpSession.validSession, Page.entryArguments, ServiceType.declaredMembers, Surface.validSurface). A pattern with groups or anchors is written as the equivalent `matches`, `startsWith`, `contains`, `split` and `replace`. The 66 left open each name what spec still lacks: `present` and `absent` at check time, paths through `Option`, recursion, indexed list access, an element's parent, division and powers, a rule over each list (`identity`; a rule over all instances of a type is another rule), a term's place in its view. No unit of the repository breaks a restored rule. The writer's tests that built IR breaking a rule the checker now decides assert the checker's `check-failed`, naming the rule, and keep the writer's own refusal on an IR no checker gave.
- **D67 Any path for a route.** Org (adr-0046, the owner's "Any path", spec `docs/routes.md` rev 2 at 138a886 on branch `w14-routes-rev2`, not on spec main at the pin or at main a051c86): a route may lie anywhere; `/api` is the default table's prefix, no rule. entaxis-studio's routes lie under `/_/studio`, which ui-web refused (`the service API is relative api/<collection>/…`). ui-web now assumes no `api/`: `writers/ui-web/src/routes.rs` reads a plan's path as any relative template of routes.md §3's grammar, segments of ASCII letters, digits and `-._~` other than `.` and `..`, or a whole placeholder naming a field of the use once; the console keeps its service's types under `api/{collection}` because `console/console.spec` says so, the collection the model's (S-1). The writer refuses, at the route and by routes.md's names, only what routes.md refuses: `invalid-route` for a path that is no template (an absolute URL, another host, a rooted path, an empty segment, `.` or `..`, a query or a fragment, a character outside the grammar, a placeholder twice); and, holding each call's path with its placeholders filled by the values the call gives when the page is built and any segment for a value known only at run time, `reserved-route` for `/health`, `/livez`, `/readyz` and below (so a path whose first segment is known only at run time), `dev-route` for `/api/_dev` and below (also `api/{x}` with `x` known only at run time), and `front-end-route` for the path of a file or a directory it writes (each page's file and directories, `app.css`, `app.js`). The console's `api/{collection}` passes since each call fills `collection` with a constant. One divergence, by the order: routes.md's names begin with a letter or a digit, which a spec service's table obeys; the studio's own `_` does not, so ui-web does not hold a plan to that, and `_dev` under `api` is `dev-route` as routes.md reports it. `.model/http.spec` drops the `api/{collection}` reading and the reserved `.entaxis`, which routes.md does not hold; it keeps the grammar as checks, and leaves the held paths to the writer, since they depend on the origin and on the files written, and a placeholder takes one only through its value. The runtime drops `apiPath`; its client calls any relative path, refuses a rooted path, another host's or one with a scheme, and puts the page's way up before it (routes.md §8.4: a page below the root goes up first), which a page below the root lacked. Tests: the synthetic studio screen `writers/fixtures/jsx/studio/Studio.jsx` (routes `_/studio/types` and `_/studio/sim/{type}`, read by the reader into `writers/fixtures/studio/`, captured and reviewed as D25: `read jsx: 1 units, 90 declarations, 5 other nodes; coverage 80 mapped, 1 as comments, 0 refused`), its golden `writers/ui-web/tests/golden/studio-page/studio.html`, refusals of every class (`writers/ui-web/tests/studio.rs`; the IR's check-failed beside the writer's `invalid-route` where the IR holds the grammar), the node test of the client's paths, and a browser case served under `/_/studio` that calls nothing under `api/`. One more open obligation in the studio fixture's own check, `identity(name)` of its `StudioType`, as of every keyed record type.

- **D68 The real console build.** The console builds with the spec command line at the pin: `spec build --target ui-web` of a service project whose Build has the service's spec and the console's units as sources and the IR as a dependency (manifest.md §11), with a plugin `ui-web` of `protocol = 2`, writes for spec's todo-docker `ui-web/index.html` (42560 bytes), `app.css` (5905) and `app.js` (62319), the first byte for byte the golden `writers/ui-web/tests/golden/todo-docker/index.html`, which the writer's test holds. The dependency path works as far as the IR: the IR's package files install (`spec install`, the package `ui`), but `.model` as a project does not, since `chapter.spec` declares no package (`root-package: `.model/chapter.spec` declares no package`), and the console's own units cannot be a package at all: page, transport, kit and screens are root-package units (`root-package: `units/AccessNotice.spec` declares no package`), and a project of them that depends on the IR is refused (`install-dependencies: … an installed package checks alone`). So a service project still names the console's units by path (S-5 open for them). The service of the same unit, `spec build --model <model> --name todo --target go --entry service`, is a static binary that answers the 2b routes; `task writers:service` builds it and runs the browser test's two-actor case against it: each test starts the service as its own process on a free loopback port and stops it, and a harness proxy serves the golden page and forwards `/api` to the service, as the deployment's proxy maps it (`writers/ui-web/tests/browser/service.spec.mjs`, its own Playwright configuration; without `UI_WEB_SERVICE` it fails, never skips). spec's examples at the pin hold one service, todo-docker (texts and naturals as inputs, a boolean derived field); a service whose events take naturals throughout or booleans (the shapes of the expenses and callbacks services of §2.4), or a closed set as an input, is no example of spec's (a gap of spec's examples; `console-kinds` covers the kinds synthetically).
- **D69 Routes as a deployment binding (planned, spec batch 2c).** adr-0046 makes a service's routes a table of the deployment (spec `docs/routes.md` rev 2), which reaches a writer as `WriterRequest.routes` in spec-plugin/3, whose model has no `TypeDecl.collection`. What changes then: ui-model reads the table instead of the collection; the service view gives each served type the path of its first `list` route and each event the path of the first route that fires it, written relative without its leading `/` (routes.md §8.4), and a served type without a `list` route or an event no route fires is ui-web's diagnostic, which writes nothing; the console reads its routes from that table, not from the fixed `api/{collection}` plans of `console/console.spec`, which become plans the writer fills per type from the table when the page is built (a route's path may hold several segments where a placeholder holds one, so they are filled at build time, not by a run-time placeholder); ui-web writes the table it was built with as `routes.json` at its root, which deploy compares (`stale-front-end`), and keeps D67's `front-end-route` at the build; spec-ui declares `protocol = 3` once it reads the table. How a front end's own Build gets the served build's table is routes.md's open question 10 (recommended: `Build.routesOf`). Nothing of this is built.

Taken for the lowering of documents on 2026-12-17 (D70 to D72), at the pin 0078078, which holds the contract `spec/contracts/document/document.spec` (runs, path segments checked by a clause) and its scenario `spec/contracts/scenarios/document.spec`.

- **D70 The lowering of documents.** Org (decision B): ui-web renders `contracts::document` as static pages through a lowering into the IR and its one mapping of elements to HTML (D33). `writers/ui-web/src/lowering.rs` runs in `ui_web::render` before the compile step: each Document of the model becomes instances of the IR, added to a copy of the model, a `ui::Page` with its file `<path>.html` (D58) and its title, an entry Component named after the document, and Elements; the compile step and `html.rs` render them as any IR, so there is no second HTML mapping and no instance of the contract is rendered directly. ui-web accepts a model that holds documents and no `ui::Page`; the model must hold the IR, the package `ui`, whose types the compile step reads and whose `kitTheme` the pages take (so app.css is the console's), else `ui-web-invalid` at the first document. The entry is one Column whose ID is the document's name, holding the title as a heading of level 1, the document's blocks, then each section's title as a heading one level deeper than the section around it, its blocks and its subsections, in order (D51); a Paragraph is a Text of role Paragraph, Bullets an UnorderedList and Numbered an OrderedList of a ListItem per item (D52), Code a Text of role Code with its language (D57), Quote a Quote (D53), Table a Table of a header row, a HeaderCell per column, and a TableRow of a Cell per cell for each Row (D54); an item, a cell or a column without runs is an empty `li`, `td` or `th`. Each run is a Run of form Literal whose inline form is its kind (D55); a Link's href is an external destination when it is an absolute http or https URL (`externalLink`), else an href when it is a document of the site or an anchor of the page (`localPageLink`), written from the page's directory (D56, D58). IDs: a block, a section's heading and a row take their instance's name, the title's heading `title`, the header row `head`, an item and a cell their position from 1, and a name its siblings hold already takes `-2`, `-3` (no instance name holds a `-`), so `guides/getting-started.html` holds `guide.install`, `guide.steps.2` and `guide.support.linuxRow.2`, and a block shown twice is `contact` and `contact-2`. Every lowered instance carries the span of the contract instance it comes from. Refused by name at the instance's span, and nothing written: `ui-web-unsupported` for a section below level 6, a literal of prose holding `*`, `_`, a backquote, `[`, `<` or `\` (the text of a paragraph, a list item, a quote or a table cell, of every run kind, a title, a column: never read as markup; a code block's text is verbatim, D72), a block or run kind the lowering does not know, and Tabled and Listed (D71); `ui-web-invalid` for a path that is not the contract's segments, a blank title (a page and a heading are named by it), an href outside both rules, a code language outside `codeLanguage`, a row whose cells do not match the columns, a field a block's kind does not read, a run of another kind than Plain in a code block, an href on a run that is no Link, a Link without one, an empty run, and a Paragraph, Quote, list or Table without its text, items or columns. The contract's checks decide the path, the cells, the fields per kind, a code block's runs and a run's href at the pin; the lowering holds them too on a model no checker gave (D66). Tests: `writers/ui-web/tests/lowering.rs` reads the contract and the scenario from the checkout of the pinned spec revision that Cargo fetched (`cargo metadata`, the package `spec-model`), never a copy, and checks them with `.model/` and the phase `build` active, as `spec build` does; the scenario renders to the golden `writers/ui-web/tests/golden/document-lowered/guides/getting-started.html` and the authored fixture `writers/fixtures/documents/handbook.spec` (two documents one and two directories deep that link each other, an anchor of the page, an external link, sections down to level 6, a block shown twice) to `tests/golden/documents/`, each written by the writer (`UI_WEB_BLESS=1`) and reviewed; every refusal class has its case, at its span. The browser test `writers/ui-web/tests/browser/lowered.spec.mjs` reads both with JavaScript disabled: heading order with one h1 and no skipped level, the lists and their markers, column headers and cells, the code block's text and language, the external link with `rel="noopener"` and no target, the links up `../` and `../../` and the anchor, followed, and the style sheet from the root; with JavaScript the runtime mounts the page two directories deep without an error. The real build: with the spec command line at 0078078, a scratch project whose Build has the scenario as its source and as dependencies the catalog (`spec install spec/contracts` at the pin) and the IR's package files installed as `ui` (D68), with a plugin `ui-web` of `protocol = 2`, checks with 0 errors and `spec build --target ui-web` writes `ui-web/guides/getting-started.html` (1597 bytes), `app.css` (5905) and `app.js` (62319), 69821 bytes, each byte for byte the golden (app.css the console's, app.js the runtime); the handbook writes `handbook/index.html` (810) and `handbook/shop/returns.html` (2379), 71413 bytes, byte for byte its golden pages. No IR change and no new obligation. Revised by D97: a table's cells are data, written as they are.
- **D71 Tabled and Listed wait on the shared expansion crate.** Org: the expansion of `impl Tabled` and `impl Listed` into the rows, cells and items they stand for, and its cell-text rules, are one crate in spec beside the contract (docs/library.md §2.8, "Not built", planned), used by every renderer as a dependency and never copied. The pin 0078078 has no such crate (its tree holds the contract and its scenario only, and no crate of spec reads either trait). So ui-web refuses an active implementation of either trait whose section a lowered document shows, `ui-web-unsupported` at the implementation's span (`impl:contracts::document::Tabled for Product`), naming the trait, the type, the section and the document and saying it waits on the shared expansion crate; nothing of the page is written. An implementation in a block that is not active (the scenario's `test` block under `spec build`) is not in the model and changes nothing; the scenario with its block renamed `build` fails the real build with `plugin-error`, the refusal at `docs/tabled.spec:140:5`. Once the crate is at a pin, ui-web depends on it and writes a Tabled table as a Table captioned by its `title` (the Caption its first child, D54) with a header row of the fields and a row per instance, and a Listed list as an UnorderedList of the names, after the section's blocks in the order of the implementations. Gap S-9. Closed by D82: ui-web expands them through spec-document at the pin d0572a4, and the refusal is gone.
- **D72 A code block's text is verbatim code.** Org: the refusal of a literal holding `*`, `_`, a backquote, `[`, `<` or `\` (D55, D70) is for prose, where those characters could be CommonMark; a Code block's text is code, and refusing `<` or `_` there refuses most code. The lowering writes a code block's runs (Plain, by the contract's check) as they are, in `pre > code`, each character escaped as any text (`<div>` as `&lt;div&gt;`; `_`, backquotes and backslashes unchanged), and keeps the refusal for the text of a paragraph, a list item, a quote and a table cell, in runs of every kind (a Code run in a paragraph is prose), for the titles of the document and its sections, which are its headings, and for a table's columns. The refusal now ends `only a code block's text is verbatim`. Tests: `writers/ui-web/tests/lowering.rs` renders a code block of `` <div class="a_b">*x* [`y`] \ z</div> `` escaped, and refuses the same run in a paragraph, a list item, a quote and a table cell. The golden pages do not change. Revised by D97: a table's cells are data and a Code run in prose is code, both written as they are.

Taken while making the console installable on 2026-12-17 (D73; S-5).

- **D73 Installable units (S-5 closed).** `spec install` refuses a file without a `package` line (`root-package`, spec manifest.md §11). The reader reads one option, `package`, and every unit it writes declares that package after `spec 0.1`: `spec read jsx kit --with .model --option package=ui::kit`, and `--option package=ui::console` for the console's screens. The rule is an option rather than the directory, so the package is an input of the read as the files are: the console's directory `screens` names no package, and the same screens read from another place keep theirs; the answer stays a function of the inputs' paths and texts, the option and the model. A request without the option is refused with `jsx-invalid` and writes nothing, since the reader writes no root-package unit; so is a name that is no package of the units: not identifiers joined by `::`, a package of spec's standard library, or `ui`, the IR's own package, which holds the IR alone. Any other option is refused as before. The units name a component of their own package bare and one of another package of the model by its qualified name (`component = ui::kit::kitStack`); an action and a use stay as written (`fireEvent`, `instances`), which spec resolves in the units' package, then in the root package, and the reader resolves them the same way (`writers/ui-reader/src/resolve.rs`); the provenance names each declaration as the model's spans do, qualified (`instance:ui::kit::kitStack`). Packages: the kit `ui::kit`; the console's screens, `console/console.spec` and `console/page.spec` `ui::console`; each reader fixture the name of its directory (`parameters`, `scope`, `trace`, `studio`, `document`), its page in the screen's package and its transport and types in the root package, which a unit of a package sees. `.model/chapter.spec` declares `package ui`: its instances are the library's own, as 0.6.x `eui_chapter_definition` is one of the package `entaxis-ui`, beside the kit's theme and the 0.6.x policies, which `.model/` already holds in `ui`; `spec check .model` stays at 0 errors and 66 open obligations. Every expected unit was captured again with `spec read` of the command line at the pin and the built `spec-ui` (kit 27 units, console 7, parameters 3, scope 3, trace, studio and document 1 each, every count of declarations and coverage as before) and reviewed: the units differ only in the package line and the qualified calls of the kit, and the writer's golden pages stay byte for byte the same. `writers/ui-reader/tests/package.rs` holds the rule. `console/.spec` is the console's project `entaxis-ui-console`: `.model/`, the transport and page, and the reader's units of the kit and the screens. With the command line at 0078078 and a scratch install location, `spec install .model` installs the IR alone (`entaxis-ui`), and `spec install console` installs the console (the packages `ui`, `ui::kit` and `ui::console`); a project of spec's `examples/e2e/todo-docker/todo.spec` whose Build has that file as its only source and the console as its dependency builds with `spec build --target ui-web` to `index.html` (42560 bytes, byte for byte `writers/ui-web/tests/golden/todo-docker/index.html`), `app.css` and `app.js` (the runtime), naming no console unit by path. The console's package holds the IR because an installed package checks alone: the console's units as a package of their own beside the IR are refused with `install-dependencies` when the project depends on the IR, and with `bad-sources` when it does not (spec manifest.md §11: dependencies of a dependency are not built, spec's gap S-10). So a service depends on `entaxis-ui-console` alone, never on it and `entaxis-ui` together, which would provide `ui` twice (`dependency-clash`).

Taken with org for the gate on 2026-12-18 (D74).

- **D74 The real service in the gate.** Org agreed to build spec's command line from the pinned revision inside the gate, so the two-actor test of D68 against the real todo-docker service runs in `task check`. `task spec-cli` reads the one revision of github.com/entaxis/spec that `writers/Cargo.lock` pins (that of spec-model, spec-protocol, spec-check and spec-document, d0572a4), refuses a lock that pins none or several, and builds spec-cli of it with `cargo install --locked --git … --rev …` into `build/spec-cli`, its target directory beside it; a later run finds it installed. `task writers:service` builds the service with that binary, where it took `spec` from the PATH, and both tasks are dependencies of `check:studio`, the gate's second stage; the cir interpreter's layout tests run in the third stage, `check:cir`. It waited on two preconditions, both met: spec pins cir by git revision since d0572a4 (D81), so the pinned revision alone gives the command line; and the build scheduler fetches a `cargo install --git` source with every git entry of its lock under the project's own credentials, also from inside a gate stage, for a `--rev` on github.com.

Taken with org on the Go service's headers on 2026-12-17 (D75; A-9).

- **D75 No header required of the Go service.** Org: spec's Go service handles no Idempotency-Key and sends no `Spec-Service` header; both are the runner's alone, and the console must not require them of the Go service. The runtime still sends a key with every POST (D38), which that service ignores, and reads an answer by its status and body alone: it requires neither the key echoed nor a `Spec-Service` header, and no code of the runtime reads a header of an answer (`client`). The POST of a command is `sender` in `writers/ui-web/runtime/app.js`, taken out of `mount` unchanged so that a node test reaches it without a page. The node test sends through it the answers the Go service gives, with `Content-Type` and no other header: a trace line is accepted and decoded as `ui::TraceLine`, and a 500 `run-error` keeps its code and shows `HTTP 500: run-error: …`, the run-error display of D43, which stays for the answer the service gives once spec ends its panic of D65. That service still does not recognize a repeated POST (D65, spec's).

Taken for the decimal and duration inputs on 2026-12-17 (D76) and, after the spec pin move, the optional, list and map inputs (D77 to D79), at the request of entaxis-studio through org: no kit control existed for a Decimal or a Duration parameter, so the console and Studio refused them by name; the census's numbers need them first. A record input waits on S-8.

- **D76 Decimal and duration inputs.** `ui::ValueKind` gains Decimal and Duration (`.model/service.spec`), and ui-web's service view gives an input of type `Decimal` the kind Decimal and one of type `Duration` the kind Duration, by its type alone; List, Map, Option and a record stay refused as D7 says. `ui::Control` gains DecimalField and DurationField (`.model/semantics.spec`): role Field, on a Text, keyed by `field`, labelled, as NaturalField is; the Semantics and Instance checks list them where they list NaturalField, so no obligation is added (66 at the pin, spec 0078078). Unlike NaturalField they take no `required`: a decimal or a duration field always needs a value (an optional value is an Option's, not an empty field's), so the open `requirableControl` is unchanged, ui-web refuses `required` on them by name, and a resolved one is `required`. The kit gains `kit/DecimalField.jsx` and `kit/DurationField.jsx`, Text roots with `id`, `name`, `label` and `children` as NaturalField; the reader's kit list gains both and nothing else changes in the reader. They use the corpus rows NaturalField uses: 62 (`children: html`), 31 (`{children}` as the one run of a Text), 3 (the portable kind Text), 17 (`id`, `label`, `name` bound on a Text) and 12 (role `field`). `spec read jsx kit --option package=ui::kit` writes 29 units (`read jsx: 29 units, 394 declarations; coverage 359 mapped, 29 as comments, 0 refused`), the console 7 (`read jsx: 7 units, 550 declarations, 16 other nodes; coverage 498 mapped, 7 as comments, 0 refused`, at the pin); InputControl's Choose chain takes Text, Natural, Decimal, Duration, Bool, else a member. ui-web writes either as NaturalField's `ui-field` (label, `input type="text"`, hint), with `data-value` `decimal` (and `inputmode="decimal"`) or `duration`, `aria-required="true"`, and the empty `<p class="ui-error" role="alert">` of its error message after the hint, which the input names by `aria-errormessage` and, after the hint, `aria-describedby`; no `pattern` and no native `required`, with which the browser would stop the submission with its own message instead of the field's. The draft reads a decimal field's text as a decimal (`decimalEntry`): digits, optionally a point and digits, at most 9 after the point once trailing zeros are dropped, from 0 to 9223372036.854775807, sent as the member named by its canonical numeral (contracts.md §1 at the pin 0078078, l. 49-51, 68-72 and 91: `12.50` is `{"kind":"member","name":"12.5"}`, `7` is `7.0`, `0` is `0.0`); and a duration field's text as a duration (`durationEntry`): a natural number directly followed by its unit `ms`, `s`, `m` or `h`, as a duration literal is written (spec `docs/grammar.md`, Duration), sent in milliseconds up to 2^63 - 1 (contracts.md §1, l. 89 and 126: `90m` is `{"kind":"duration","ms":5400000}`). Both are exact, the digits never read as a JavaScript number, the milliseconds a bigint beyond 2^53 - 1 that `stringifyJson` writes as its digits. Before a form submits, the runtime checks each decimal and duration entry (`entryProblem`): an entry the field does not take, the empty one, a negative one, a malformed one (`1.2.3`, `1e3`, `5 s`, `1.5h`, a duration without its unit), one with more than 9 digits after the point and one above the largest value, is shown beside its field as `<input name>: <reason>` (`cost: "-0.5" is negative; a decimal is 0 or more`), the field is `aria-invalid` and the first one in error takes the focus, and the form does not submit: no POST, and the form scope keeps its phase. A field in error is checked again as it changes, so its message goes once its entry holds. The draft reader refuses the same entries by name, and a control of a kind it does not read, where it skipped one before, so no path sends a coerced or partial value. The synthetic service `writers/fixtures/console-kinds/kinds.spec` gains the Ticket event `quote(actor : Text, cost : Decimal, effort : Duration)` and the field `effort : Duration = 0ms`; the golden `index.html` and `app.css` take its form. The writer's test holds the markup, the node test the entries and their tagged values (zero, the largest decimal, naturals of milliseconds beyond 2^53 - 1, each refusal by its message), and the browser test drives the form: each bad pair is named beside its fields and nothing is posted, then the posted body is held to the exact JSON text, and the test server checks every POST's arguments against the event's parameter types as the service's `argument-type` does (a decimal only as its canonical numeral, a duration only in milliseconds), answering any other with `bad-input` by name. Found for the record group: S-8.

- **D77 Optional inputs.** `ui::ValueKind` gains Optional, and `ui::ServiceInput` gains `label` and `parts : List<ServiceInput>` (`.model/service.spec`). ui-web's service view gives an input of type `Option<X>` the kind Optional and one part, the input of its value, named `value` and labelled `<input> value`, of the kind X takes; a parameter's label is its name. A part is never an Optional: an absent value has no tagged value inside another value (contracts.md §1 at the pin 0078078, l. 101: absent is no kind), so only an event's parameter can be absent, and `args` leaves it out (§2, l. 750 and 769: `args` names the parameters given, and an `Option<X>` takes a value of X). `Option<Option<Text>>` and an Option of a type the page does not edit (`Option<Tag>`, a record: S-8) are `ui-web-unsupported`, named by type, event, input, type and part. The checks of ServiceInput (one part `value` for an Optional, none otherwise, no Optional part) are decided at the pin: 66 obligations, none added. `ui::Control` gains OptionalField (`.model/semantics.spec`): role Group, on a Column, keyed by `field`, labelled, its children the control of its value; the Semantics and Instance checks list it with the group controls, and it takes no `required`. `kit/OptionalField.jsx` is a Column root as Choice is (corpus rows 62, 61, 17, 12); the reader's kit list gains it and nothing else changes in the reader (`read jsx: 30 units, 414 declarations; coverage 378 mapped, 30 as comments, 0 refused`). InputControl's Choose chain takes Optional before the member, with an OptionalField whose body repeats over `input.parts` and calls InputControl for each part: a component that calls itself, bounded by the service view, whose parts end at a kind without parts, under the writer's limit of 64 nested calls. Every control of InputControl takes `label={input.label}`, the same text as before for a parameter; the console reads into 7 units (`read jsx: 7 units, 569 declarations, 17 other nodes; coverage 519 mapped, 7 as comments, 0 refused`). ui-web writes an OptionalField as `<fieldset class="ui-optional" data-value="option" name="<key>">` whose legend holds a checkbox labelled by the OptionalField's label, then the template of its entry, `<div class="ui-entry" data-entry>` with the children, shown while the checkbox is checked. That state is the writer's own, as a native control's is: the fieldset binds `local`, a record whose `present` the template tests, and the checkbox binds `present`, which sets it; no IR type stands for it. Unchecked, the entry and its controls are gone, so nothing in them is checked or read. The draft reads a form's controls structurally (`controlsOf`): each element with `data-value` outside the entries of another control, and of an entry control the controls of each of its entries, whose parts it reads by name; an option's value is the part `value` of its one entry, and an option without an entry gives the draft no value, so `taggedRecord` leaves its key out of `args`, never `null` or an empty text. An entry without its part (a natural left empty, no member selected) is refused by its label. The checks before a submit (`entryChecks`) reach the fields in entries and name them by their label (`budget value: "1.2.3" is no decimal; …`), and block the POST as D76's do. The synthetic Ticket gains `comment(actor : Text, remark : Option<Text>, budget : Option<Decimal>)`, which moves without setting a field, since an update from an absent option is S-7's. The writer's test holds the markup over the reader's units, the golden and the refusals by part; the node test holds a present and an absent option of every kind, refused entries and the exact bodies; the browser test posts both absent (`{"actor":…}` alone), a bad budget named beside its field with nothing posted, both given (`"remark":{"kind":"text","value":""}`, `"budget":{"kind":"member","name":"12.5"}`), and the budget unchecked again, left out; the test server takes a parameter `{"option": T}` left out and refuses a value of another type by `Option<T>`.

- **D78 List inputs.** `ui::ValueKind` gains List: ui-web's service view gives an input of type `List<X>` the kind List and one part, the input of each item, named `item` and labelled `<input> item`, of the kind X takes, a List again included (`List<List<Decimal>>`); an Option item is refused as D77 says (a list item cannot be absent), and so is an item of a type the page does not edit. `Set` stays refused: a set's items are distinct, which no control holds yet. The ServiceInput checks take one part `item` for a List; still 66 obligations. `ui::Control` gains ListField (role Group, on a Column, keyed, labelled, its children the control of one item), and `kit/ListField.jsx` is a Column root as OptionalField is; the reader writes 31 kit units (`read jsx: 31 units, 434 declarations; coverage 397 mapped, 31 as comments, 0 refused`) and the console's 7 (`read jsx: 7 units, 588 declarations, 18 other nodes; coverage 540 mapped, 7 as comments, 0 refused`). InputControl's chain takes List after Optional and calls itself for the part as D77 does. ui-web writes a ListField as `<fieldset class="ui-list" data-value="list" name="<key>">`: its legend, an `<ol class="ui-entries">` with the template of one entry, `<li class="ui-entry" data-entry>` holding the children and a Remove button, repeated once per key of the writer's local state `items`, then an Add button. Add appends a new key and an entry's Remove takes its key out; a key is a counter never used again, so an entry keeps its controls, values and instance path (`….steps.input.list.<key>.item.input.text`) when another is removed, and through a poll. The entry's paths start at the entry's own path, as a live repetition's items do, so every ID stays unique and a nested list's entries lie below its outer entry. The texts of the two buttons, `Add` and `Remove`, are the writer's: no IR field names them yet (IR-10, until D80). A Choice is now its fieldset, `data-value="member"` and `name` its form key, and its radios are one group named by the Choice's instance path (`{"path": 1}`, as a Tab's radio is named by its Tabs), so the choices of several entries of one form are groups of their own; the draft reads a Choice as the value of its checked radio, and a Choice outside a list keeps its key and behaviour (the golden's radios take their live group names). The draft reads a list as the part `item` of each entry in their order, `[]` without one, which `tagged` sends as `{"kind":"list","items":[…]}`, a nested list as a list of lists (contracts.md §1 at the pin, l. 49-50, 81 and 93: a `List` value is `list{items}`, recursive through its items; §2, l. 757: a nested list reaches an argument as a tagged value, where a nested JSON array is invalid). A message names an item by the list's label and its position, at every depth (`costs item 1 item 2: "1.2.3" is no decimal; …`), and blocks the POST. The synthetic Ticket gains `plan(actor : Text, steps : List<Text>, costs : List<List<Decimal>>, levels : List<Priority>)`. The writer's test holds the entry template, its keys, the Add and Remove bindings, the nested list's paths and the radio groups of a Choice in and outside a list; the node test holds the empty list, a list of lists of decimals with an empty inner list, a member list, the largest duration in a list and the refusals by position; the browser test posts three empty lists, then adds, removes and fills items, a list of lists of decimals and two independent choices, checks that entries and values survive a poll with unique IDs, blocks a bad nested decimal by its label and position, and holds the posted body to its exact text; the test server refuses a list of another item type by `List<List<Decimal>>`.

- **D79 Map inputs.** `ui::ValueKind` gains Map: ui-web's service view gives an input of type `Map<K, V>` the kind Map and two parts, the inputs of each entry's key, `key`, and value, `value`, labelled `<input> key` and `<input> value`, of the kinds K and V take (a closed-set key is a Choice, a List value nests); an Option part is refused as D77 says (an entry's key or value cannot be absent). The ServiceInput checks take the parts `key` and `value` for a Map; still 66 obligations. `ui::Control` gains MapField (role Group, on a Column, keyed, labelled, its children the controls of one entry), and `kit/MapField.jsx` is a Column root as ListField is (`read jsx: 32 units, 454 declarations; coverage 416 mapped, 32 as comments, 0 refused`; the console's 7: `read jsx: 7 units, 607 declarations, 19 other nodes; coverage 561 mapped, 7 as comments, 0 refused`). InputControl's chain takes Map after List and calls itself for each part. ui-web writes a MapField as D78's list, `<fieldset class="ui-map" data-value="map">`, whose entries hold the key's control, then the value's, and whose fieldset names, by `aria-errormessage` and `aria-describedby`, the empty `<p class="ui-error" role="alert">` after the Add button. The draft reads a map as the list of each entry's parts `key` and `value` in their order, `[]` without one, which `tagged` sends as `{"kind":"list","items":[{"kind":"list","items":[<key>,<value>]},…]}` (contracts.md §1 at the pin, l. 51 and 73-75: a Map is the list of its entries, each the list `[key, value]`, keys unique, in their order). A key two entries hold, compared by the canonical text of its tagged value (`1.50` and `01.5` are one decimal key), is never sent nor merged: the draft refuses it, and the checks before a submit name it in the map's message (`counts: the key "milk" is given twice, in entries 1 and 3; a map's keys are distinct`), set the fieldset `aria-invalid` and give the focus to the later entry's key; the map is checked again as an entry in it changes, so its message goes once its keys are distinct. A key whose entry the field does not take is no duplicate; the field's own message names it (`rates key 1: …`). `Set` stays refused (`writers/ui-web/tests/console.rs` refuses `Set<Text>` now, where it refused `Map<Text, Natural>`). The synthetic Ticket gains `stock(actor : Text, counts : Map<Text, Natural>, rates : Map<Priority, Decimal>)`. The writer's test holds the entry's key and value controls in order, the Add and Remove bindings and the map's message; the node test holds the empty map, a map of closed-set keys to decimals and to a list, each duplicate (texts, the empty text, decimals written differently, members) refused by name, an entry without its key or value, and the checks' message and focus; the browser test posts two empty maps, then names a key given twice beside the map with nothing posted, clears the message as the key changes, removes an entry, posts the exact list of entries with closed-set keys, and names a chosen key given twice; the test server refuses a map with a key given twice by `Map<Text, Natural>`.

Taken for the texts of the buttons of a list and a map on 2026-12-17 (D80; IR-10).

- **D80 The buttons' texts come from the IR.** Org: UI text comes from the IR; the writer has none of its own. The Add and Remove buttons of a ListField and a MapField (D78, D79) showed the writer's English `Add` and `Remove`. `ui::Semantics` gains `addLabel` and `removeLabel` (`.model/semantics.spec`, TextRuns as `label`): the texts of the buttons that add an entry and remove one; the open checks say that a ListField and a MapField name both and that no other control names either (the obligation `present` of Semantics is open already, so the count stays 66). `ui::Parameter` gains `default : Text = ""` (`.model/ir.spec`): the text a call that gives no argument binds a Text parameter of a component to, empty for a parameter every call gives; `check default == "" or valueType == "Text"` is decided, and the rules of `ui::Call` and `ui::Page` that every parameter takes one argument take none for a parameter with a default (decided at the pin, as before). The JSX field block writes a default after the type, `addLabel: Text = "Add"`, a text in double quotes as a literal attribute is written (no empty text, no braces, no entity), of a Text parameter only; anything else is refused `field-block:default` (unsupported), and `addLabel` or `removeLabel` on a Row or a Text is `attribute:portable` (invalid). `kit/ListField.jsx` and `kit/MapField.jsx` take the parameters `addLabel: Text = "Add"` and `removeLabel: Text = "Remove"`, the English defaults authored in the kit's JSX, and bind them on their Column (`addLabel={addLabel}`). The reader writes a default as `default` of the Parameter, with the provenance of its value (`instance:ui::kit::kitListField_p_addLabel/value:default`, S-3) and a `literal` coverage entry, and the two attributes as `Semantics.addLabel` and `.removeLabel`. The kit reads into 32 units (`read jsx: 32 units, 470 declarations, 4 other nodes; coverage 432 mapped, 32 as comments, 0 refused`); the console's units do not change, since InputControl names no text and its lists and maps take the kit's defaults. ui-web binds a default when a call or a page gives no argument for the parameter, refuses a default of a parameter that is no Text, and of a parameter of an action or a query, which no call binds, and writes the Remove button of each entry and the Add button with the TextRuns of `addLabel` and `removeLabel`; a ListField or MapField without one is `ui-web-invalid` by name (`a ListField needs the text of its button that adds an entry (`addLabel`)`), and either on another control too. The writer's source holds neither text, and the golden console-kinds page is the same bytes. Tests: the parser keeps the defaults with their ranges and refuses the four new fixtures of `writers/fixtures/jsx/refusals`; the synthetic screen `writers/fixtures/jsx/labels/Steps.jsx` (a list and a map whose calls name German texts, a list whose call names none, an entry parameter `title` whose page gives no argument) reads into `writers/fixtures/labels/Steps.spec`, captured with `spec read` at the pin and checked with its page and the kit, and `writers/ui-web/tests/labels.rs` renders it: each button shows the text of its call or the kit's default, the title its default, other defaults in the kit's unit show instead, and a ListField whose semantics names no text of a button is refused. Found while closing IR-10, and not changed here: the runtime's own messages are English (the entry checks of a decimal, a duration and a map's keys, such as `cost: "-0.5" is negative; a decimal is 0 or more` and `the key "milk" is given twice, in entries 1 and 3; a map's keys are distinct`, an item named by position, `<label> item 2`, `no value given`, and the error texts `HTTP <status>`, `network: …`, `bad answer: …` and `no answer; the outcome is unknown`), and ui-web's service view labels a part `<input> value`, `<input> item`, `<input> key`.

Taken for the spec pin move to d0572a4 on 2026-12-18 (D81, D82): spec main, whose gate passed (org), with the shared expansion crate of Tabled and Listed and the cir crates pinned by revision. D74 stays reserved for the console against the real service in the gate.

- **D81 The spec pin at d0572a4 (G6 resolved).** The writers pin spec-model, spec-protocol and spec-check at spec main d0572a47d276270811412173320715fe323f0116, where they were at 0078078 (D59). `writers/Cargo.lock` moves the entries of the three and of spec-syntax and gains no other: none of them names a cir or entaxis-host crate, so the lock holds no cir and no entaxis-host entry. The three crates are the same at both pins but for `spec_model::builtin::duration_text`, so no code of the writers changes for the API. G6, spec's manifest naming the cir crates by an absolute path into a checkout (D74's precondition): at d0572a4 spec names the seven cir crates by git revision 521dadf, and cir there names entaxis-host by git revision c52461f; the Cargo manifests of the three repositories at those revisions hold no absolute path and no path out of their repository. The contract `contracts::document` gains `Block.caption` (spec 0359178): the caption of a Table block, none when empty, which the contract's check `kind != Table implies empty(caption)` refuses on every other kind. The lowering reads it: a Table block with a caption is a Table whose first child is a Caption (D54), its ID `caption`, before the header row `head`; its text is prose under the rule of D70, and a caption on another kind is refused as a field the kind does not read (`ui-web-invalid`) on a model no checker gave. The scenario's authored table sets one, so `document-lowered/guides/getting-started.html` gains `<caption id="guide.support.caption">Support</caption>` and no other byte (1650 bytes), written by the writer and reviewed; the browser test reads the table's name from it. `spec check` with the command line at d0572a4: `.model/`, the console's and the kit's units, `console-kinds`, the reader fixtures, and the contract with its scenario (phases build and test) and with the document fixtures report 0 errors and the 66 open obligations of `.model/`, as at 0078078 (the studio fixture adds its own `identity(name)`); `spec fmt --check` finds them canonical. spec's check crate is the same at both pins, so it decides no obligation it left open, and no rule is restored. The todo-docker example is the same file at d0572a4.

- **D82 Tabled and Listed through spec-document (S-9 closed).** Org: the expansion of `impl Tabled` and `impl Listed` is one crate beside the contract, used by every renderer and never copied (D71). At d0572a4 it is `spec-document` (`crates/document`, depending on spec-model alone), and ui-web depends on it, pinned with the other spec crates. `lowering::lower` calls `spec_document::expand` on a model that holds a document and the IR, before anything is lowered: each implementation of Tabled becomes the Block `T.Tabled` of kind Table, its columns the fields of `T`, a row per instance and the title as `Block.caption`, and each implementation of Listed the Block `T.Listed` of kind Bullets, one item per instance's `name`, each appended to its section after the section's own blocks in the order of the implementations. The lowering lowers them as authored blocks (D70, D81): a Table with its Caption, an UnorderedList. The columns, rows and cell texts are the crate's (a decimal its canonical numeral `8.5`, a duration `336h`, a member and a reference by name, a list joined by `, `, an absent option empty, an unset field its default); ui-web keeps no rule of the expansion. IDs follow D70 from the expanded instances' names, which hold `.`, written `_2E` as in any segment of an ID: the table `catalog.Product_2ETabled`, its caption `catalog.Product_2ETabled.caption`, a row `catalog.Product_2ETabled.Product_2ETabled_2Erow_2Emug`, an item by its position `catalog.Product_2EListed.1`. Each instance the expansion adds, the block, its rows and the runs of its cells and items, has the span of its implementation, matched by the order in which the crate appends the blocks to their sections. An expansion error refuses the model with the crate's code (`no-instances`, `no-text-form`, `unset-field`, ...) at the span of the node the crate names, every error's message joined; a cell is prose, so a value holding `*`, `_`, a backquote, `[`, `<` or `\` is refused at the implementation (`ui-web-unsupported`). The refusal of D71 is gone; a model without documents is not expanded. Tests (`writers/ui-web/tests/lowering.rs`): the contract's scenario at d0572a4 with the phase `test` active, whose `test` block implements both traits for Product in the section Catalog, renders to `tests/golden/document-expanded/guides/getting-started.html`, the page of D81 with the table `Products` of the columns name and price, the rows Mug 8.5 and Lamp 24.0, then the list Mug, Lamp; the fixture `writers/fixtures/documents/catalog.spec`, four implementations in two sections (a captioned table and a list after the section's paragraph, then a list and a table without a title) over a text, a member, a natural, a decimal, a boolean, a duration, a reference, a list, an absent option and an unset field with a default, renders to `tests/golden/documents/shop/catalog.html`; both pages written by the writer (`UI_WEB_BLESS=1`) and reviewed. The order of the implementations, a table without a caption, the crate's errors at their spans and a markup character in a cell have their cases; the browser test reads the catalog's tables, captions, cells and lists without JavaScript. The real build: with the spec command line at d0572a4, spec-ui built from this tree as the plugin `ui-web` of `protocol = 2`, and a scratch project with the catalog (`spec install spec/contracts` of the pinned checkout) and the IR (`spec install .model`, the package `entaxis-ui`) as dependencies, `spec build --target ui-web` of the catalog writes `ui-web/shop/catalog.html` (3940 bytes), `app.css` (6999) and `app.js` (78861), byte for byte the golden page, the console's app.css and the runtime; the handbook writes its golden pages (810 and 2379 bytes) as before. The scenario's own implementations stay in its `test` block, which `spec build` does not activate. No IR change and no new obligation. Revised by D97: the cells, columns and items of an expanded block are data, written as they are.

Taken for the runtime's messages and the labels of a part on 2026-12-18 (D83; IR-11).

- **D83 The runtime's messages and a part's label come from the IR.** Org: UI text comes from the IR; the writer has none of its own (D80). ui-web's runtime named an entry it did not take, an item by position, a value an entry lacked, a key two entries held and a failure in English, and its service view labelled a part `<input> value`, `<input> item`, `<input> key` (IR-11). Each is now a message text of the IR with placeholders: a name in braces, an identifier (`{label}`); a text holds no other brace. Placeholders carry machine values, which stay untranslated: a label, an entry as its JSON text, a position from 1, a limit, a status, the API's code and error, a browser's reason, a decoder's diagnostic. Two forms, the IR's `ui::Message` first. *Filled when the page is built:* `ArgumentForm` gains Message and `ui::Argument` gains `message : Option<Message>` (`.model/ir.spec`, open as the other forms' `present` checks are); the Message's `key` names a Text in scope, a parameter of the calling component, whose value is its default or its caller's argument, and its arguments, `check unique(arguments.parameter)`, fill the placeholders of that text. JSX writes it as a call of named arguments in an attribute, `label={itemLabel(label: label)}`; a call with positional arguments stays the refused function call. The console's InputControl takes `label: Text` and `itemLabel: Text = "{label} item"`, `keyLabel: Text = "{label} key"`, `valueLabel: Text = "{label} value"`, gives each part's control the label its message fills, and wraps a map's parts in a Stack keyed by the part; the service view gives a part the label of the input that holds it (`.model/service.spec`). *Filled when the runtime meets the case:* `ui::MessageText {code, text : TextRuns}` is new, and `ui::Semantics.messages` and `ui::Query.messages` are `List<MessageText>`. The codes and their placeholders: a NaturalField `above` (`label`, `entry`, `limit`); a DecimalField `empty` (`label`), `negative`, `malformed` (`label`, `entry`), `fraction` (`label`, `entry`, `digits`), `above`; a DurationField the same but `fraction`; a ListField `item` (`label`, `position`), the name of an item, and `missing` (`label`), an entry without its value; a MapField `key`, `value` (`label`, `position`), `missing` and `duplicate` (`label`, `key`, `earlier`, `later`); an OptionalField `value` (`label`) and `missing`; a Query `http` (`status`, `code`, `error`), `httpText` (`status`, `text`), `httpEmpty` (`status`), `network` (`reason`), `answer` and `input` (`detail`); a Form those and `timeout`. The checker decides that each control names every code it meets and no other, each once (`.model/semantics.spec`, `ir.spec`). JSX writes a message as an attribute `<code>Message` on a Text or a Column (a Row declares none) and on a Query, a literal text with placeholders or a binding; a Text parameter's default may hold placeholders (the refusal of braces in a default, D80, keeps the others). The reader writes a MessageText `<n>_<code>Message` with its TextRuns `…_text` and a Message `<argument>_message` whose arguments are bindings. The kit's NaturalField, DecimalField, DurationField, ListField, MapField and OptionalField take their messages as parameters with English defaults and bind them on their root; EventForm and TypeScreen name their failures as literal attributes, and so does the synthetic Studio screen, which shows its reads' errors. The JSX field block kept a default a YAML plain scalar, which holds no `: ` (until D84), so the kit's English named the label first: `{label} holds {entry}, which is negative; a decimal is 0 or more`, `{label} holds no value`, `{label} holds the key {key} twice, in entries {earlier} and {later}; a map's keys are distinct`. The console's failures keep their wording: `HTTP {status}: {code}: {error}`, `HTTP {status}: {text}`, `HTTP {status}`, `network: {reason}`, `bad answer: {detail}`, `bad input: {detail}`, `no answer; the outcome is unknown`. ui-web fills a build-time message, refusing one whose key is no Text in scope, a placeholder given twice or one no argument fills; it writes the live program as `ui-web/4`, whose entry controls, forms and Queries hold `messages`, each code's text as parts, a literal text or `{"ph": name}`, and whose entry controls hold their `label`; it refuses by name a control without the message of a case it meets, a form or a Query without one when its page shows its `error`, and a message with a placeholder its case does not give. The runtime throws an `EntryProblem` of its case and values for an entry it does not take, and fills the control's message into the `EntryError` it shows; a part is named by its holder's message with its position, at every depth; a failure is its case and values (`failureOf`), filled by the scope's message, or the case's code where the element names none; the timeout's case is `timeout`. `traceText`, which no page used, is gone. What stays English in writers/ui-web is a diagnostic: the message of a ValueError or an HttpError, a breach of the protocol or of the program in the runtime's terms (a type, a field, a check), which reaches a page only as the machine value `{detail}` of the IR's `answer` and `input` (D42), and the writer's refusals, which name a breach of the IR to its author when the page is built. Two checks hold it: `writers/ui-web/runtime/strings.test.mjs` reads `app.js` as JavaScript tokens and requires every word of a string or a template literal, outside comments, patterns and diagnostics (the arguments of `new ValueError` and `new HttpError`, and the name `what` a diagnostic gives the value it names), to be one of a list of machine tokens, each of which it uses; `writers/ui-web/tests/messages.rs` requires every word the German page and the console show or announce (text nodes, `aria-label`, `title`, `alt`, the live program's texts, labels and messages) to be a word of their IR's texts or a name of the service model, and the console's labels and messages to change with InputControl's, the kit's and EventForm's texts. The kit reads into 32 units (`read jsx: 32 units, 560 declarations, 22 other nodes; coverage 504 mapped, 32 as comments, 0 refused`), the console into 7 (`read jsx: 7 units, 679 declarations, 22 other nodes; coverage 622 mapped, 7 as comments, 0 refused`), the Studio screen into 1 (`126 declarations, 5 other nodes; coverage 104 mapped`); `spec check .model` still reports 66 open obligations, since the new checks are decided and `Argument`'s are open already. Tests: the synthetic screen `writers/fixtures/jsx/messages/Messages.jsx`, whose page and transport lie beside it, names every message in German and a part's label filled when the page is built (`{label} (Teil)`); it reads into `writers/fixtures/messages/Messages.spec` (`1 unit, 226 declarations, 6 other nodes; coverage 235 mapped, 1 as comments, 0 refused`), captured with `spec read` and checked with the kit, and `writers/ui-web/tests/messages.rs` renders it to `tests/golden/messages-page/`, holds each control's, the form's and the Query's German texts with their placeholders, and refuses a missing message, a placeholder its case does not give and a build-time message whose placeholder no argument fills. The node tests fill every message from the live programs of the console's page and the German page; the browser tests read the messages they expect from the page's live program; four refusal fixtures hold a brace outside a placeholder, a message on a Row, braces in a default and a call with positional arguments (100 rows).

Taken for the defaults of the JSX field block on 2026-12-18 (D84).

- **D84 A default holds any text a literal attribute holds.** The JSX reader read the value of each `args` line, the type with its default, as one plain YAML scalar before it split the default off (`plain` in `writers/jsx-syntax/src/header.rs`): a value holding `: ` or ` #` was refused `field-block:form` (`not in the slice: the slice reads plain one-line scalars`), so no default could hold `: `, and the kit's English of D83 named the label first (`{label} holds {entry}, which is negative; …`). The reader is ours and a default is written as a literal attribute is, not as YAML: the reader now holds the type alone, the text before ` = `, to a plain scalar, and reads the default as before (D80, D83), a text in double quotes up to its closing quote that holds any character a literal attribute's text holds, `: `, ` #`, `=`, `,`, `)` and the `}` that closes a placeholder too. As in a literal attribute there is no escape: a quote inside the text, an entity, an empty text and a brace outside a placeholder stay refused `field-block:default`. The kit's English defaults take back the wording the runtime had before IR-11, their placeholders unchanged: DecimalField `{label}: no decimal given; write digits, optionally a point and digits, such as 12.5`, `{label}: {entry} is negative; a decimal is 0 or more`, `{label}: {entry} is no decimal; write digits, optionally a point and digits, such as 12.5`, `{label}: {entry} has more than {digits} digits after the point` and `{label}: {entry} is above {limit}`; DurationField the same of a duration, `{label}: no duration given; write a natural number and its unit ms, s, m or h, such as 90m`; NaturalField `{label}: {entry} is above {limit}`; ListField, MapField and OptionalField `{label}: no value given`; MapField `{label}: the key {key} is given twice, in entries {earlier} and {later}; a map's keys are distinct`. The names of a part (`{label} item {position}`, `{label} key {position}`, `{label} value {position}`, `{label} value`) and InputControl's labels keep theirs. Captured with `spec read` of the command line at d0572a4 and the built spec-ui: the six units of those components change in their defaults alone (`read jsx: 32 units, 560 declarations, 22 other nodes; coverage 504 mapped, 32 as comments, 0 refused`, as before); the console's seven units and the units of `parameters`, `scope`, `trace`, `studio`, `labels`, `messages` and `document` are the same bytes. The golden pages console-kinds and todo-docker, written by the writer (`UI_WEB_BLESS=1`) and reviewed, change in those texts of their live programs alone. Tests: the parser reads defaults holding `: `, ` #`, `=` and ` = `, `,`, `)` and a `}` that closes a placeholder, each with the range of its text, and still refuses a `}` outside a placeholder, an entity and a quote inside a default (`writers/jsx-syntax/tests/parse.rs`); the reader writes such defaults into their Parameters as written, with ranges that hold them, and the unit checks with the kit (`writers/ui-reader/tests/messages.rs`); the node tests fill the restored texts from the console's page. No IR change; `spec check .model` still reports 66 open obligations.

Taken for the tokens of a page's look on 2026-12-18 (D85).

- **D85 The tokens of the IR are the only source of a page's look.** Org: every page ui-web writes takes its look from one design-token set in the IR. ui-web wrote seven tokens of the page's theme (`--ui-background`, `--ui-surface`, `--ui-ink`, `--ui-accent`, `--ui-on-accent`, `--ui-space`, `--ui-radius`), and its fixed style sheet `writers/ui-web/runtime/app.css` computed two colors from them (`color-mix`, the line and the muted ink) and wrote the rest as literals: font sizes, line heights, a weight, paddings, borders, opacities. Now a theme is its tokens (`.model/appearance.spec`, records/ir-mapping.md [Tokens](ir-mapping.md#tokens-d85)): `ui::Token` holds its value, one field per form as 0.6.x `UiToken` holds `rgb`, `face` and `value` (a Color `color`; a Spacing, a Radius and a Border `units`; an Elevation `units` and, above 0, its shadow's `color`; a Typography one of `face`, `units`, `weight`, `leading` and `tracking`; a Motion `duration`), `TokenKind` gains Border, and `ui::Theme` is `{name, scheme, tokens}`, its former fields among its tokens. The kit's two modes (`.model/theme.spec`) hold the colors `background`, `surface`, `line`, `ink`, `muted`, `accent` and `on-accent` each, and share the tokens of the type (`font-body`, `font-code`, `text-body`, `text-small`, `text-h1` to `text-h6`, `leading-body`, `leading-heading`, `weight-strong`), the spacing (`space-2xs` to `space-xl`), the radii (`radius-sm`, `radius-lg`), the borders (`border`, `border-strong`), the elevation (`elevation-panel`) and the motion (`motion-fast`), with the values the style sheet had (the line and the muted ink as the mixes it computed; the line heights of the headings as one). ui-web writes each token of the page's theme as the custom property `--ui-<name>` from its value by its kind: a color `rgb(r g b)`, a length in pixels, a font size in rem (a sixteenth per logical pixel, so that it follows the reader's font size), a face's families (a generic one bare, another quoted), a weight, a line height, letter spacing in pixels, an elevation of depth 0 as `none` and else its shadow, a motion in ms, and 0 ms for each motion under `prefers-reduced-motion: reduce`. Of the other mode it writes, under `prefers-color-scheme`, the tokens a mode may change, the colors and the elevations. It refuses by name (`ui-web-invalid`) a token whose value does not fit its kind or its bounds (a length up to 256, a border up to 16, a weight from 1 to 1000, a motion up to 500 ms, 0.6.x `theme_duration`), a family that is no name, a name that is not lowercase words joined by `-`, a second token of one name, and two modes of one theme that do not name the same tokens or give a token of the geometry, the type or the motion two values (0.6.x ThemePair). The fixed style sheet reads only those properties: `writers/ui-web/tests/tokens.rs` scans its declarations and finds no hex color, color function, named color or number other than 0, but for the three numbers of the flow (the order `1` and the whole line `100%` of a tab's panel, the clipping `inset(50%)` of a visually hidden legend); each property it reads is a token of the kit's theme and each token is read; the written `app.css` holds literals only in its token blocks above the fixed style sheet. The disabled button and the busy form showed by opacity and show by the tokens' colors and the cursor; the hidden radios of a tab set take no pointer, in place of a size of 1 px. The chapter's lengths name the kit's tokens `space-sm` and `space-lg`. `spec check .model` reports 67 open obligations: the token adds `tokenValue`, and `Theme`'s `contrastHolds` takes the tokens. The golden console-kinds `app.css`, written by the writer (`UI_WEB_BLESS=1`) and reviewed, is the token blocks above the new fixed style sheet; no page's HTML changes.

Taken for the default look on 2026-12-18 (D86).

- **D86 The default theme is the night look, dark by default, and follows the reader's color scheme.** Owner: the UI and the artifacts generated look like a reference page the owner named, dark panels on a dark canvas; org read its tokens, and only its values are taken here (colors, sizes, radii, font stacks; nothing of its application). The kit's default theme is `night` (`.model/theme.spec`): `nightTheme`, its dark mode, holds the reference's values (canvas `#090f1a`, panels `#101a29`, lines `#243248`, ink `#eaf1ff`, muted ink `#a1b1c8`, the accent `#73efbd` with the ink `#05261d` on it, controls `#18263a` ruled `#2d405b`, `#263a54` under the pointer and on the selected tab, links `#8fbded`, the focus ring `#7ae9c3`, the error `#ff917a`; the code block's ground and ink, `#0a1322` and `#d4e4f2`, are the reference's plot ground and secondary ink, as it shows no code); `nightLightTheme`, its light mode, gives the same roles light hues (canvas `#f3f6fa`, panels `#ffffff`, lines `#d5dde8`, ink `#0e1726`, muted ink `#4b5b70`, accent `#0a7a55` with white ink, accent under the pointer `#086446`, controls `#edf1f6` ruled `#b9c5d4`, `#dfe6ee` under the pointer, links `#1f5fa6`, focus `#0a7a55`, code `#eef2f7` and `#1b2a3d`, error `#a8321f`). Both share the type of the reference, `system-ui` at 14 px with a line height of 1.45, 12 px labels, 13 px controls, 10 px badges in capitals tracked 1.1 px at weight 650, headings of 20, 16, 14, 13, 12 and 12 px at weight 700; its spacing 2, 4, 6, 10, 16 and 24 px; its radii 4 (a badge), 7 (a control) and 12 px (a panel); 1 px lines, a 2 px focus ring; flat panels (`elevation-panel` 0); a 120 ms motion. `ui::ThemeMode` (Light, Dark, System, 0.6.x ThemeMode bright, dark, sys) is new and `ui::Page` gains `mode : ThemeMode = System` beside `theme : Theme = nightTheme` (`.model/page.spec`): in the mode System, ui-web writes the page theme's tokens first, `color-scheme: dark light`, and the light mode's colors under `prefers-color-scheme: light`, so one build shows both and the browser switches; in the mode Dark or Light it writes that mode alone, the page theme's or the other of its name, with its `color-scheme`, and refuses a mode the theme has not. The pages of a model share one theme and one mode. ui-web holds each mode a page takes to every token the fixed style sheet reads (`a theme lacks the token radius-md, which the style sheet reads`) and decides `contrastHolds` for it: text on its ground at 4.5:1 (WCAG 2.2 1.4.3), ink on the canvas, the panel, a control and a control under the pointer, the accent on the canvas and the panel and the ink on the accent (0.6.x kit_palette's five pairs), the ink on the accent under the pointer, the muted ink on the canvas, the panel and a control, links, the code's ink on its ground and the error on the canvas and the panel; the focus ring on the canvas and the panel at 3:1 (1.4.11). A pair below its floor is refused by name with its mode and ratio. Both modes pass every pair; the lowest are the light accent on the canvas, 4.93:1, and on the panel and under its ink, 5.35:1. The fixed style sheet follows the look: panels on the surface ruled by a line and rounded 12 px; the body 14 px; tables rule their rows and set their header cells in small muted type; code on its own ground; a secondary button on the control color and a form's submission (`kit-submit`) the primary one on the accent in strong type; small muted notices and hints; errors in the error color; badges small, in capitals, on the control color; tabs muted, the selected one on the control color under the pointer; a code block and a table wider than the page scroll in their own box, the table a block box around its caption and rows, which keep their table semantics (at 375 px a table showed cut off while a code block scrolled). Not taken: the reference's negative letter spacing of headings and figures (-0.7 px, -1 px), since a token's tracking is a `Decimal`, 0 or above (S-12); headings run at 0. The golden console-kinds `app.css` and the browser test's expected font sizes (a level 1 heading 20 px, a level 3 one 14 px) change; no page's HTML changes. The browser test `writers/ui-web/tests/browser/look.spec.mjs` opens the console and the guide in a dark and a light browser context, holds the canvas, the ink, the panel and its line and radius, the primary button, a badge, the code block and a table's header to the tokens the page declares and the dark canvas to the theme's, holds a table widened past a 375 px page to scrolling in its own box, its caption shown and its headers read, while the page does not scroll sideways, and writes the screenshots `build/writers/ui-web/screenshots/console-dark.png`, `console-light.png`, `guide-dark.png` and `guide-light.png` for review. `spec check .model` still reports 67 open obligations: `ThemeMode` and `Page.mode` add none.

Taken for the data of tables and lists and for inline code on 2026-12-18 (D97), revising the rule of D70, D72 and D82 that a cell and a Code run are prose (org).

- **D97 A table's cells, an expanded table's columns and list's items, and a Code run's text are verbatim.** Org, revising "cells keep the markup rule": a report built on ui-web, fifteen tables of Tabled, had to drop 21 values, since a cell holding `*`, `_`, a backquote, `[`, `<` or `\` was refused as prose (D70, D72, D82) and the whole build wrote nothing. Such a text is a value of the model, not authored prose a markup format could read, and refusing it refuses common values: an identifier with `_`, a path with `\`, a pattern with `[` or `*`, a fragment of HTML. Org added inline code: a Code run in prose is code, as a code block is, where D72 kept it prose (`a Code run in a paragraph is prose`), so `CIR_SCHEDULE=…` could appear only in a Code block. The lowering reads the text of each run as prose, data or code (`Reading` in `writers/ui-web/src/lowering.rs`), and a Code run of prose as code. Data and a Code run's text are written as they are, each character escaped as any text, as a code block's text is (D72): `<b>` as `&lt;b&gt;`, `&` as `&amp;`, `>` as `&gt;`, `"` as `&quot;`, `'` as `&#39;`; `*`, `_`, backquotes, `[` and `\` unchanged. Data: the cells of every table, an authored Table block's rows as much as the rows of a Tabled; the columns of an expanded table, the names of the fields of a type, which may hold `_` (`raw_value`); the items of an expanded list, the instances' names. Authored Table rows are data: a table holds values row by row whoever wrote them, a source may hold the rows a program generated, and the model does not tell an authored row from a generated one. A cell's runs keep their kinds, so an Emphasis or a Link in an authored cell stays one; only their characters are no markup. Prose, under the rule of D55 and D70: the text of a paragraph and a quote and an authored list's items, in runs of every kind but Code (a Plain run beside a Code run keeps the rule), the titles of the document and its sections, which are its headings, a table's caption, which is its title, whether a Table block's `caption` or a Tabled implementation's `title`, and an authored table's columns, which are its column headings. A block is expanded when spec-document added it (`lowering::expand` gives their names), so an authored Bullets block stays prose in a section that also holds a Listed list. The refusal of prose now ends `only code, a code block's text and a Code run's, and data, a table's cells and the columns and items spec-document expands, are verbatim`. Tests (`writers/ui-web/tests/lowering.rs`): a Code run holding the six characters, `&`, `>` and both quotes after a Plain run in a paragraph, a list item and a quote is written escaped in `code`; the same text as a Plain run is refused at its run, and so is a `*` in the Plain run beside the Code run. The fixture `writers/fixtures/documents/report.spec`, a section of a paragraph, a paragraph whose Code run holds that code, an authored table whose two cells hold the six characters, `&`, `>` and both quotes, and a Tabled and a Listed implementation over a type of the fields `name` and `raw_value` whose nine instances each hold one of those characters in both, renders to `tests/golden/documents/report/data.html`, written by the writer (`UI_WEB_BLESS=1`) and reviewed; the test finds each value escaped in its cell and its item and the column `raw_value`, and refuses each of the six names in a paragraph and in an authored list item at its run; D72's code text in an authored table cell is written as in a code block and still refused as a Plain run in a paragraph, a list item and a quote; the case of D82 that refused a markup character in an expanded cell is gone. The browser test reads the report's Code run, cells, column headers and items without JavaScript as the fixture's texts, and finds no element a text names. The other golden pages do not change. No IR change and no new obligation.

Taken for projects outside this repository on 2026-12-18 (D98).

- **D98 A project outside this repository installs the writer and the IR.** Org: a consumer copied `.model/` and built spec-ui itself (studio's build script copies the IR into its build directory and links a checkout's build of spec-ui). It now installs both, as studio installs its program. `task install` builds spec-ui in release mode (`cargo build --locked --release -p spec-ui`, target directory `build/writers`) and installs it as `<prefix>/bin/spec-ui`, the prefix `~/.local` unless `PREFIX` names another. The IR installs with `spec install .model` as the package `entaxis-ui` (`.model/.spec`, D73), and the console with `spec install console` as `entaxis-ui-console`, which holds the IR, the kit and the screens since an installed package cannot depend on another (S-10); a project depends on one of the two, never on both, which would provide `ui` twice. A project declares the dependencies those commands print and the plugin `ui-web` of `protocol = 2` with `program = "spec-ui"`, a bare name spec looks up on `PATH` (spec docs/plugins.md §6.1), so its manifest names no checkout. README's "Use ui-web in your project" gives the steps: install the writer, install the IR or the console (and, for documents, spec's catalog with `spec install spec/contracts` in a checkout of spec), declare the Plugin block and the dependencies, build; the example manifest of a document project lists `contracts` and `entaxis-ui` in the `deps` of its Project and of its Build, and a console's Build depends on `entaxis-ui-console` alone. `.model/.spec` and `console/.spec` install as they are. Checked end to end with the spec command line at d0572a4: `task install PREFIX=<scratch>` installed spec-ui; with a fresh install location and from projects outside the checkout, `spec install` of `.model`, `console` and the pinned spec checkout's `spec/contracts` installed `entaxis-ui` (`sha256:c15b1e02…`), `entaxis-ui-console` (`sha256:560c2813…`) and `contracts` (`sha256:64580185…`); with `<scratch>/bin` on `PATH`, the README's manifest over a copy of `writers/fixtures/documents/report.spec` checks with 0 errors and 103 open obligations, and `spec build --target ui-web` writes `out/ui-web/report/data.html` (4323 bytes), `app.css` (6999) and `app.js` (84818), byte for byte the golden page of D97, the console's app.css and the runtime; a project of `writers/fixtures/todo-docker/todo.spec` whose Build depends on `entaxis-ui-console` alone writes `index.html` (45054 bytes), byte for byte `tests/golden/todo-docker/index.html`, and the runtime. No IR change and no new obligation.

Taken for a branding overlay laid over the pages at build time on 2026-12-18 (D99).

- **D99 A build lays a branding overlay over every page through the writer's option `overlay`.** Owner: a consumer may lay its own branding over the default look. `ui::Overlay` is new (`.model/appearance.spec`, entaxis-ui.md §7: a layer over the theme): `brand : Option<Text>`, the brand's name; `logo : Option<Text>`, an SVG image, its path relative to the directory of the unit that declares the overlay; `mode : Option<ThemeMode>`, the mode the pages show; `tokens`, laid over both modes of the page's theme, and `light` and `dark`, over one, each a `List<Token>` of any subset of the theme's tokens; decided `check unique(...)` of each list and of its names, and the open `brandLogo(brand, logo)` (a logo needs the name, the path's form). The mechanism stays inside spec's model: a consumer declares the overlay in its own project or a package it depends on, and names it in the declaration of the plugin that makes the writer, `options = [["overlay", "<package>::<instance>"]]` (spec docs/plugins.md §6.1: a plugin's options reach it in every request, amended per profile like any instance), so a profile may build with and without a brand. ui-web reads the option `overlay` and refuses any other by name (`the writer ui-web reads the option overlay alone; given: ...`, where it read no option before); `ui_web::render_with` takes the same as `ui_web::Options {overlay, project}`. It lays the overlay's tokens over each mode of the page's theme before it writes `app.css`: a token names a token of the theme (`the token accent-glow is no token of the theme night`), of its kind (`the token space-md is a Spacing token of the theme night; the overlay gives a Color`) and its form of value (`the token text-body of the theme night holds a length (units); the overlay gives a face (face)`), each refused by name otherwise (`ui-web-invalid`); a token over one mode is a color or an elevation, as both modes share their geometry, type and motion; a token over both modes is not over one too. Each value is held to its kind as a theme's (D85), and each mode, with the overlay laid over it, to the contrast floor and to every token the style sheet reads (D86), so a brand whose colors fall below the floor is refused by name. The overlay's mode replaces the pages'. A brand puts a banner above every page's content, before `<main>`: `<header class="ui-brand">`, the logo as `<img class="ui-brand-logo" src="logo.svg" alt="">`, decorative beside the name, then the name; its look comes from tokens, the logo's height the new Spacing token `size-logo` (24 px). The logo is read from the overlay's unit's directory (the path of its span, relative to the directory spec starts the writer in), page-safe segments ending in `.svg`, at most 256 KiB of UTF-8 holding an `<svg>` and no script, foreign content, `javascript:` or event attribute, since opened on its own from the site it would run in the site's origin; it is written beside the pages as `logo.svg`, one of the files a page's call may not take. A writer's answer holds text files only, so a raster logo is refused by name (`ui-web-unsupported`: it waits on binary files in a writer's answer, S-11), and no data URL stands in for one; a logo without the brand's name, outside its unit's directory or unreadable is refused by name. The writer holds no text of a brand: the name is the IR's. The synthetic fixture `writers/fixtures/brand/example.spec` declares the overlay `brand::exampleCo`, Example Co: made-up orange accents for each mode (`#f6a04d` with `#2a1300` on it in the dark mode, `#a8480a` with white in the light one), its focus ring, its links, the face `Example Sans, system-ui, sans-serif` and corners of 4 and 6 px, and the logo `writers/fixtures/brand/logo.svg`, an invented mark; nothing of it comes from another application. `writers/ui-web/tests/overlay.rs` renders the console of the synthetic service with it to `tests/golden/brand-console/` (`index.html`, `app.css`, `logo.svg`, written by the writer with `UI_WEB_BLESS=1` and reviewed): the page is the console's own with the banner above its content, its style sheet the console's with the overlay's values in place of the theme's; an overlay that replaces every token of the theme, the colors of each mode and the tokens both share, lands each value in `app.css`; the refusals above have their cases, and the option reaches the writer through a writer request. The browser test serves the branded console at `/brand/index.html` without JavaScript in both modes, holds the banner, the logo's height, the overlay's accent and ink on it, its face and its corners on a tab, and writes `build/writers/ui-web/screenshots/brand-dark.png` and `brand-light.png`. `spec check .model` reports 68 open obligations: `brandLogo`.

What still waits: the routes table of spec batch 2c (D69); a package that depends on another installed package (D73, S-10); a record input (D76, S-8); an update from an absent option (D77, S-7).
