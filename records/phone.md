# Browser phone

Run `task phone`. Serve `build/phone.mjs` as JavaScript over the same HTTPS origin as the
application. Mount the element in the authenticated view and remove it on sign-out.
The file imports no dependencies. Applications choose whether to include it.

```html
<script type="module" src="/phone.mjs"></script>
<entaxis-phone lease="/phone/lease" app="desk"></entaxis-phone>
```

The optional `app` identifies the same-origin `entaxis-ui:logout:desk` channel used by the
[direct HTTP client](review.md#direct-browser-http) for this example. Dispatch an
`entaxis-phone-logout` event on the window before a same-document account switch.
Removing the element or hiding the page through `pagehide` also disconnects. The
`phone-state` event on the element carries only `phase`, `issue`, `muted` and `playback`.
Connected denotes SIP acceptance. Playback means the audio element started. Neither proves
that the peer received media.

## Private lease

Connect sends `POST {}` as JSON with the same-origin session cookie and requires an
`application/json` answer. Require the authenticated origin, reject cross-site requests,
check the current user, device and organization, and respond with `Cache-Control: no-store`.
Both path fields start with a single slash. Neither can contain query parameters.
Example shape with fictional credentials and reserved domains follows.

```json
{
  "socket": "/sip",
  "aor": "sip:alice@example.test",
  "token": "test-registration-only",
  "expires": 120,
  "destinations": [{"id":"echo","label":"Echo test","uri":"sip:echo@example.test"}],
  "iceServers": [{"urls":["turns:turn.example.test:443?transport=tcp"],
                  "username":"test","credential":"test-only"}]
}
```

Lease lifetime is 30 to 3600 seconds. The client requests a fresh lease at three quarters
of the shorter active lifetime and refreshes the same Contact. Keep the same user and
socket. The identity provider must bind the short-lived bearer to registration only and
the authorized identity. Preserve the existing registration and WebSocket on a refresh.
Verify the bearer on REGISTER and remove it before message recording. Authorize every
INVITE using the verified flow and the current destination policy, including user and
organization revocation. A browser check alone cannot authorize calls. Close the flow on
logout and lease expiry. Supply expiring TURN credentials restricted to the media gateway.

## Interoperability profile

- One non-forking call with one authenticated edge and no proxy routing. The gate
  negotiates the `sip` subprotocol over WSS. Each exchange uses one text message with
  long header names per [RFC 7118 §4](https://www.rfc-editor.org/rfc/rfc7118.html#section-4).
  Only REGISTER carries the [RFC 8898 bearer](https://www.rfc-editor.org/rfc/rfc8898.html#section-2.1.3).
- [RFC 3261](https://www.rfc-editor.org/rfc/rfc3261.html) §§8–10 and 12–15 supply the
  transaction and dialog rules. Return the bound Contact with `expires` or Expires on
  registration. The gateway must use a same-domain SIP Contact on calls. A phone
  INVITE targets the registered URI or its current WebSocket Contact. Only the leased
  directory supplies dial destinations. No arbitrary dial string, redirects,
  re-INVITE, fork, transfer, video, trickle ICE or extra media stream is supported.
- Request microphone access on Call or Answer. Signal one sendrecv PCMU stream with
  payload type 0 and RTCP multiplexing, a SHA-256 fingerprint and all candidates present.
  Chromium handles [JSEP](https://www.rfc-editor.org/rfc/rfc9429.html) and
  [DTLS-SRTP](https://www.rfc-editor.org/rfc/rfc8827.html#section-6).
  Only relay candidates may leave the browser. TURN reachability and bidirectional audio
  require separate integration checks.

## Reproduce

`task phone-browser` builds and exercises the module in Chromium with the repository's
Playwright and axe installation. The [test](../targets/web/phone-test.mjs) generates a real
PCMU offer without starting ICE. For the workflows it intercepts the lease and substitutes
the device, connection, WebSocket and playback APIs. It checks ordered frames, consent,
cancellation, refusal, malformed inputs, credential isolation and cleanup. The focused
ready control is captured at 375 and 1280 pixels in light and dark modes under
`build/phone-*.png`.

Set `PHONE_CATALOG` to a catalog `specs/` directory containing `sip-edge` and use
`task phone-browser RELEASE=/path/to/compatible/release` for the extra exchange. It uses
the catalog to respond to the browser's synthetic registration, answer its call, parse its
ACK and BYE, generate a second invitation and check the browser's ringing and acceptance
responses. No device, service or network test is implied by these checks.
