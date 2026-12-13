# A profile handle from a contract

The [system](entaxis-ui-form.spec) owns one handle. The [view](entaxis-ui-form-site.spec)
uses the kit's Form, TextField, SubmitButton, ActionButton and AccessNotice components.
The [browser adapter](assets/editor.js) connects the controls to HTTP. The initial HTML
contains no handle, key or token.

## Compose an editor

```jsx
<Form id="editor" label="Profile handle">
  <TextField id="handle" label="Handle">Start with a letter. Use 2 to 32 ASCII letters, digits, underscores or hyphens.</TextField>
  <Row id="actions">
    <SubmitButton id="submit">Submit</SubmitButton>
    <ActionButton id="refresh">Refresh</ActionButton>
  </Row>
  <AccessNotice id="message">{description}</AccessNotice>
</Form>
```

The form's label supplies its accessible name. The required text field uses its body
as instructions and reserves `handle-hint` for their HTML ID. The status region announces
the public message. The controls start disabled. The adapter enables editing only when
the snapshot allows it. Refresh requests a new snapshot without submitting the field.

For an optional choice, add `<Checkbox id="updates">Email updates</Checkbox>` and bind
the checked value to an explicit field in your contract and adapter. The handle contract
accepts only a value and revision.

## Run the examples

From the repository or bundle root, use the built command.

```sh
entaxis-ui build examples/form --out build/profile
entaxis-ui tree examples/form
entaxis-ui simulate examples/form --scenario save
entaxis-ui simulate examples/form --scenario refuse
entaxis-ui simulate examples/form --scenario retry
entaxis-ui derive examples/form
entaxis-ui random-walk examples/form --walks 100
```

Opened from disk, `build/profile/index.html` stays signed out. The simulations exercise
the contract with fixture identities. They expose internal state for debugging. Keep those
traces private. The [browser fixture](verify.mjs) starts a separate local Entaxis HTTP
service, creates an ephemeral issuer and exercises the form with signed requests. It
provides the directory's response. There is no live external directory or persistent database.

## Adapt the form

1. Define a contract with a projection query, a submit operation and its named refusals.
   The example's `profile-edit` port is offered by `ProfileForm`. Only the host supplies
   a verified caller. Check authorization at every read and write, including the callback.
   See the [OWASP authorization guide](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).
2. On `GET /profile`, project the fields the current caller may see. The owner gets
   the committed handle, revision, enabled flag and feedback. A guest gets a disabled
   blank snapshot. An unsigned request is refused. When adapting a store, read one
   authorized record and supply those values to `form_snapshot`. Never serialize the row.
3. On `POST /profile`, accept only the new value and revision. Validate the caller,
   compare the revision and run `form_issues` before storing a candidate.
   A stale write returns 409. Invalid input returns 422. A 202 means the decision is pending.
   When using a database, perform the revision check and write atomically. Use a unique
   record and request identity when adapting this single-record example to multiple records.
   See [OWASP input validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html).
4. Have a trusted backend call the directory. Associate the pending revision with the
   request. A signed `POST /decision` from the directory with that revision is the only
   path to approval. On rejection the committed handle stays unchanged. Refresh the
   snapshot after a refusal or a lost response. Keep credentials and raw replies out of JSX.
5. The adapter displays server text using `textContent` or the input's value and clears
   the view on navigation. It omits cookies and expects the host to authenticate the API
   requests. For a cookie-based deployment, add server-side CSRF protection to every
   state-changing request. See [OWASP output encoding](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
   and [CSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).

## What the checks establish

The declared commands include an owner, a guest, a directory and stale decisions.
`derive` produces 17 scenarios at depth four. The browser check verifies disabled controls
and accessible names on the static page. It exercises touch and keyboard input, a successful save,
denied access, invalid input, a stale callback, a rejected candidate, a competing update
and restoring the page under a guest session. The fixture uses synthetic claims and a
process-local key. A deployment needs its own trusted issuer, authenticated transport,
storage and recovery policy. These checks cover this example's declared cases.
