# Gate runs that failed and were run again

A gate stage that fails and then passes on the same revision is a flaky stage. Each such failure is recorded here, with its text, before the stage runs again. The cause is then found and fixed, or the stage is retired by decision.

## check:studio, ui-studio/review: no browser approval (2026-12-18)

- Revision: 20b8dd0 (batch A), stage `task check:studio`, run with the scheduler's 30-minute limit.
- Failure, after 1,030 s in `ui-studio/review`:
  `AssertionError [ERR_ASSERTION]: No browser approval issued. Browser check unavailable. Check entaxis-ui-browser, Playwright and the project build.`
  The stack runs `complete` (runner/review.mjs:618), `reviewEvolution` (:628), `reviewDevelopment` (:240), `reviewStudio` (:875).
- Machine load average at the failure: 57.8.
- The revision changed nothing under `studio/` or `runner/`. It added `spec-cli` and `writers:service` as dependencies of `check:studio`.
- The same stage on the same revision and tree passed when run again: `ui-studio/review` in 1,061 s, 3 runs, 68 scenarios.

## check:studio: over the scheduler's 30-minute limit (2026-12-18)

- Revision: 1409f6a (batch A with the compact console), stage `task check:studio`.
- Failure: `slot: job 289130 ended after 30m: over its run-time limit of 30m`, task exit 143, stage exit 124. The stage was in `ui-studio/review` (step 12 of the Studio plan) when it was stopped.
- Time in the stage: `spec-cli` 58 s of compiling, `writers:service` its build and one browser test; the Studio steps took the remaining 28 minutes and more.
- Machine load average during the stage: about 38 to 42.

## check:studio, ui-studio/interact: private collection not verified (2026-12-18)

- Revision: a856c6b (records only, on top of 1409f6a), stage `task check:studio`.
- `ui-studio/website` took 740.81 s. Earlier runs took about 237 s.
- Failure, after 68.34 s in `ui-studio/interact`:
  `ReviewFailure [Error]: Cannot verify private collection at pages/catalog/overlays/new`
  The stack runs `reviewEdits` (targets/web/web-driver.mjs:1569), `reviewCollection` (runner/interaction-test.mjs:722) and its caller (:1280).
- On 1409f6a the same stage passed `ui-studio/interact` and was stopped later, in `ui-studio/review`.
- Machine load average during the stage: 41.6 (at most 53.3).
- Org's rule allows no third run.

## Checks run outside the build pool (2026-12-18)

From 06:45 CET every build node was gone, and some branch checks ran with `slot --local`, outside the pool. Org stopped that: a build with no node waits, or runs with `--here` when the pool admits it. Each such run was run again through the pool before its branch lands.

- eui-kit-gaps (in this landing, through eui-studio-pin): its cargo, node and browser checks ran with `--local`, 52 commands.
- eui-studio-pin 83685c8 (in this landing): its cargo, node and browser checks ran with `--local`, 34 commands. The writers' cargo suite was run again with `slot --timeout 30m cargo test --locked` on the build node at the same commit: 514 passed, 0 failed, in 62 test binaries.
- The landing gate of this stack runs the cargo, node and browser suites again through the pool on its tip, which holds both branches' changes.
- eui-spec03 (a branch pinned to spec's systems/N line, not in this landing): the cargo suite, clippy, the runtime and browser tests and the three `writers:service` cases ran with `--local`. All were run again through the pool: cargo 438 and clippy on the build node, node 116, browser 52 and `writers:service` 3 of 3 with `--here`.
- The other branches in this landing (batches B to F, eui-followups2, the Studio fixes) ran no check with `--local`; their agents' command logs hold no `slot --local`.

## Open

### Cause: wall-time limits sized for an idle machine

- No file of the Studio steps changed since 2026-12-15 (runner/, studio/, targets/web/, website/, 3-web/, ui-studio.spec), none at all since 849cc50. The stage's time follows the machine's load (slot's job log and its load samples):

| load average during `task check:studio` | stage time |
|---|---|
| 4 to 8 | 1,148 to 1,262 s |
| 13 to 16 | 1,381 to 1,507 s |
| 20 | 1,420 s, failed in `ui-studio/review` |
| 40 | over 1,800 s, stopped by the scheduler in `ui-studio/review` |
| 42 | `ui-studio/website` 741 s, then failed in `ui-studio/interact` |

- The browser approval is a queue job, `entaxis-ui-browser verify` (targets/web/static-review.mjs). Inside it every Playwright wait ended after 7.5 s (`setDefaultTimeout(7500)`), each `entaxis-ui build` after 90 s, the keyboard-scroll check after 650 ms and the download check after 2 s (targets/web/static-evidence.mjs). Past any of them the observer threw, the job ended `failed`, and Studio printed "Browser check unavailable" and "No browser approval issued" (runner/assets/tuning.js). The test failed at runner/review.mjs:618. Above the job sat Studio's 600 s and the test's 610 s. None of these limits depends on the load. Studio's "Browser check expired" would have named its own 600 s; the recorded text names a failed job.
- Reproduced at HEAD with the review step alone (scratch timestamps, load 32 to 92, mean 58): it failed after 350 s with `locator.waitFor: Timeout 7500ms exceeded` in the observer's page open (`open` → `visit` → `explore` → `review`, here called by runner/static-test.mjs inside the step). That open took 2.9 s to load and 4.7 s more until `main` was ready, 7.66 s in all. 9 other opens took 2 to 3 s.
- `ui-studio/interact` failed the same way: runner/interaction-test.mjs gave its pages 1.55 to 2.0 s per action (`setDefaultTimeout(1600)` in `reviewCollection`), and web-driver.mjs:1567-1569 reported any timeout of `exerciseCollection` as "Cannot verify private collection". Fixed by 5506683 (below).
- `ui-studio/website` has its own limits: 4.5, 7.5, 15 and 30 s per action and 100 s for the evolve search (website/review.mjs). Removed by 1f145f2, below. It checks 119 page and width combinations of 7 pages, 15 playground views, 25 kit components, 4 climbs and 14 axe scans one after the other; its time was not measured.

### Where the time of `ui-studio/review` goes

The review step alone with the change below, before every width was captured at once (scratch timestamps, load 32 to 83, mean about 55). The scheduler stopped it at 30 minutes during the first website verification.

| part | time |
|---|---|
| offline runner, keyboard and touch, failing model | 30 s |
| runner/static-test.mjs, the observer's own suite | 189 s |
| generated, smaller, inline (twice) and starter projects in `dev --ui` | 92 s |
| stateful walks: Books Run and Replay (jobs of 247 s and 231 s), Shelf (2 × 17 s), then the refusals and the degraded control | 882 s |
| verified source, Studio jobs, form search | 91 s |
| website evolution: search 25 s, first paired verify job about 500 s (26 of 28 page and width pairs in 465 s, 456 page visits, opens up to 6.9 s) | stopped |

At HEAD the website flow also ran a third full replay after Accept. With 7 pages at 4 widths, every derived interaction opens a fresh page: 16 to 28 visits per pair.

### Fix (23c9375)

- `entaxis-ui-browser verify` has one bound: the 10 minutes Studio already waits for the job. Inside it no wait has a clock of its own. The pages of the captures wait without a timeout, the builds get the time that is left, and at the bound the browser closes and the job fails with "The browser check ran past its bound of 10 minutes".
- The keyboard-scroll check counts 40 rendered frames, not 650 ms. At load 68 a scroll moved within 2 frames (27 ms at most) in 30 of 30 tries; a prevented key did not move in 40 frames (650 to 732 ms).
- Every width and both publications of a page are captured at once, then paired and staged in plan order; they share no page or context. The two screen replays of a stateful proof run at once.
- After Accept, Studio rebuilds the saved project and requires the digest of the verified candidate, which it required before as well. It no longer replays the same bytes in Chromium a second time.
- Accept waits for the end event of the store write, not for a poll of every frame during 8 s.
- runner/review.mjs waits for each browser job with the job's bound (610 s), not with 45 s or 180 s of its own.
- runner/static-test.mjs passes with the change in 90 s at load 37 to 45 (HEAD: 108 s at load 36 to 41).
- `ui-studio/website` runs the same observer through `prove` and gets the same bound and the same captures at once.

The website's first paired verification (28 views, 206 planned steps), replayed outside Studio with one recorded request:

| code | load average | time |
|---|---|---|
| before the fix | 17 to 22 | 393 s |
| with the fix | 11 to 15 | 126 s |
| with the fix | 38 to 45 | 215 s |
| with the fix | 45 to 88 | 381 s |
| with the fix and the timer hold below | 34 to 41 | 263 s |

### A second race: the Play step of climb.html

- After Play, website/assets/climb.js runs one turn every 1.7 s (`clock.normal`). The observer's play witness (targets/web/static-evidence.mjs `exerciseLocal`) presses Play, waits for the first turn, then settles the page, reads the observation and fingerprints every control (`checked`, `appearance`) before it presses Pause. Under load that takes longer than 1.7 s. A second turn then runs, which adds a row to the turn list and moves everything below it.
- Current and candidate captures then disagree on turns, not on layout. At load 45 to 88, climb.html@320 had a violation at `play-24` (a turn ended between the recorded position and the Pause key), and climb.html@1280 had a moved summary and two moved footer links, all triggered by `play-24`. At load 11 to 22 neither the code before the fix nor the fix showed it.
- When the race hits the current build or every page, Studio hides "Retry without edits", and the test fails at runner/review.mjs:628 (`#ui-refine` not visible). This ended the first proof run below, after 1,321 s at a mean load of 45.7, once every browser approval had been issued.
- The race existed before the fix; the 7.5 s waits failed first.

### Fix: the page's timers wait while the observer reads (f3ae922)

- Every observer page gets an init script (targets/web/static-evidence.mjs `timerHold`). While the observer holds, the page's `setTimeout` and `setInterval` callbacks that come due wait, and the last release runs them in the order they came due. A cleared timer never runs. Outside a hold the page's timers run unchanged, and `Date` and `performance` are untouched.
- The observer holds while it settles, measures and fingerprints a state (`checked` in every interaction step) and while it reads the arrival state, its screenshot, its owners and its structure. A disclosure first finishes its own work, timers included, and is then held.
- For a play control the hold starts in the frame in which the first step has rendered: the wait for idle takes it in the same browser turn. It ends after Pause has been read. So one step separates Play and Pause at any load.
- Playwright's clock (`page.clock`) was not used: once installed it replaces `performance`, whose `getEntries` then returns nothing, and the observer reads load and first paint from it (web-driver.mjs `runArrival`). It also replaces `requestAnimationFrame`, which the observer's own waits (`settled`, the 40-frame keyboard check) and Playwright's polling need. So `requestAnimationFrame` is not held. climb.html animates its tiles with Web Animations, which `settled` waits for.
- Not held: `collect`, which changes the viewport, and a page may answer a resize with a timer; and the stateful screen replays (web-driver.mjs), whose pages have no clock of their own.
- Checked: a Chromium probe (a held timeout waits, a cleared one never runs, an interval coalesces, nested holds release once, frames keep running); runner/static-test.mjs passes in 86 s at load 40; the replayed website verification at load 34 to 41 blocks the same four pages as the runs at load 11 to 22, with no finding on climb.html.

### Proof

Every run went through the scheduler on this host (`slot --here`); none ran outside it. Load is the scheduler's 1-minute load average over the run, sampled every 10 s, on 20 hardware threads. While the machine was quieter, 12 or 16 bounded CPU workers were added and stopped after the run; the load figures include them.

| run | code | load mean, max | result |
|---|---|---|---|
| review step alone | 23c9375 | 45.7, 70.4 | failed after 1,321 s: every browser approval was issued, then Retry without edits was hidden (the Play race above) |
| `task check:studio` | f3ae922 | 34.9, 56.7 | failed after 1,572 s: website 350 s, interact 131 s, review failed after 994 s, again on the hidden Retry; the verification it saw was not recorded |
| website evolution alone, verify reports kept | f3ae922 | 45.5, 58.4 | passed in 1,078 s: the first verification after 7.5 minutes offered the retry, the second passed |
| `task check:studio` | 4abd039 | 42.3, 61.5 | review stopped by the plan's own step limit, "timed out after 1800 s"; stage 2,559 s with website 533 s and interact 215 s; by file times the stateful walks took about 12 minutes and the website evolution was still running after 13 |
| `task check:studio` | 4abd039 | 30.0, 49.9 | failed after 1,176 s: website 169 s, interact 138 s, review failed after 861 s with "No browser approval issued. Browser check unavailable" on the website's first Verify, about 2 minutes into the website evolution; the job's own error was lost with the dev server |
| the website's first verification replayed outside Studio, three times in a row | 4abd039 | 43.5, 50.5 | passed each time, in 293, 357 and 273 s |
| `task check:studio` | baa078f | 36.7, 50.8 | **passed** in 1,809 s: website 313 s, interact 114 s, review 1,315 s, then the installation, library, pages and reviewed checks |
| `task check:studio`, right after | baa078f | 35.0, 52.2 | **passed** in 1,658 s: website 358 s, interact 140 s, review 1,096 s |

4abd039 makes the test fail at once, with the verdict and the views Studio marks as blocked, when the retry is hidden. baa078f adds the failed browser job's record from Studio's queue to the failure.

### Fix: no clock per action in the interaction checks, the replays and the review (5506683, 4ad34dd, 1393a8e)

Removed:

- runner/interaction-test.mjs: 1.55 to 2.0 s per action on seven pages and Playwright's 30 s on the other two. The driver reported any of them as "Cannot verify private collection" (the a856c6b failure).
- web-driver.mjs `replayScreen` and `replayServed`: 7.5 s per action, 30 s per API read and 30 s for the service to start.
- The other scripts of the interact step: navigation-test 3 s, replay-test 8 s, inline-review 7.5 s, observation-test and proposal-test Playwright's 30 s, each per action.
- runner/review.mjs: 15 s per action in the offline runner, 12 s in the failing model, 45 s in Studio (shorter than Studio's own 90 s for a search), Playwright's 30 s on the published page and 100 s for the website's evolve search.
- Studio (runner/assets/tuning.js): after Accept of a source edit, such as the verified integer default, 8 s for the rebuild before "Reload to verify the queued edit".

In their place:

- One bound per job (web-driver.mjs `jobBound`). At the bound the browser closes, every pending wait ends, and the job fails with its bound and step, for example "ran past its bound of 10 minutes in reviewOpenings", which a run during this work printed after 602 s, before the tab fix below. The interaction test and each other script of the interact step: 10 minutes; the whole step took 231 s at load 55. The review: 25 minutes; it took 18 to 22 minutes at load 35, and a stage whose review runs longer is over its 30 minutes anyway. The stateful replays: the bound of a browser approval, the job's deadline, 10 minutes by default and inside a verify job that job's own deadline; a replay stopped there fails with reason `past-bound`. The service start ends when the service prints its address, when it exits, or at that deadline.
- Four negative checks of the interaction test ended only on the clock. Each ends on an event now, with the same failure:
  - A write the guard refuses ends the wait after a submission (`guardedWrites` hands the run an `until`): the collection page that keeps its dialog open after a refused POST ("extra").
  - A tab is open once its panel is attached and no longer aria-busy, or it failed. An opening control must be mounted once its scope is ready ("tab": the empty panel never became visible, and the run waited for it).
  - An autosave refresh must start before the owner reports the page settled; the wait for a later GET is gone ("early").
  - A dialog that never drops aria-busy ("loading"): the owner's `settled`, called with the busy dialog open, arms a bound for that one wait. No step before it has one, so the load cannot end an earlier step instead.
- A search wait of the review waits for the search's end, proposed, failed or unchanged, and requires the expected state, so a failed search fails with Studio's status.
- Studio waits for the store write's end event after Accept of a source edit, as it did for a stylesheet. A refused write fails with its reason. An accepted one is ended by its rebuild: accepted, or failed with the publication's error (`model-failed`, new in runner/assets/dev.js).

Kept:

- Studio's own bound for each job it starts: 10 minutes for a browser job, 90 s for an evolve search, 30 s for an objective search, a publication and an interpreter request. Each ends one job of the product and is shown to the user; the checks wait for the job's end, not on a clock of their own. The website's evolve search took 25 s at load 55.
- review.mjs `reviewJobs`, 610 s: the browser job's bound.
- The keyboard-scroll check: 40 rendered frames.
- The download check's 2 s (static-evidence.mjs `saveLocal`). The browser's download event follows the key press by 16 to 68 ms at load 60. The 2 s ends only the case without a download; an event for that case needs a hook into how a page starts its download, which the observer cannot know for an arbitrary publication.
- The 30 s fetch abort of a generated HTTP page (targets/web/entaxis-ui-http-web/binding.spec): a bound of the product per request.
- Outside runner/, targets/web/ and studio/, in the same stage: website/review.mjs gave each action 4.5, 7.5, 15 or 30 s and the evolve search 100 s (Studio's 90 s and 10 s). Removed by 1f145f2, below.

### The repeated replays share no context or page

- Books, 4 replays. Run and Replay are two Studio jobs, each an `entaxis-ui-browser verify` process with its own Chromium. Replay proves the same walks again in a fresh job, against the build Run recorded; one page or context for both would need one process and would no longer prove that. The third and fourth replay the current and the degraded candidate build at once, on two pages of one browser (`runStateful` with a candidate). One page for both would run them one after the other and share the page's routes and scripts between two builds. Each replay already uses one page for its 4 viewports and loads a fresh document for each path.
- Shelf, 3 replays. Run and Replay are again two Studio jobs. The third is the external owner, a different fixture and service. Each replay already uses one context for its pages and starts its service twice, for the read after the restart.
- The time is work, not waiting: each Books replay runs 4 viewports of 88 in-page paths, 72 keyboard paths and 16 walks of 12 steps.

### Proof of 5506683, 4ad34dd and 1393a8e

Every run went through the scheduler on this host (`slot --here`), the stages on the clean commit d9ccd5d, which is 1393a8e before the rebase onto e102bbc, after `task check:build` on it. Load is the scheduler's 1-minute load average over the run, sampled every 10 s, on 20 hardware threads, and `uptime` before and after.

| run | code | load mean, max (`uptime` before → after) | result |
|---|---|---|---|
| `task check:studio` | d9ccd5d | 25.6, 42.4 (18.5 → 19.4) | **passed** in 1,206 s: website 285 s, interact 86 s (the interaction test 40 s), review 633 s |
| `task check:studio`, right after | d9ccd5d | 23.7, 46.8 (17.4 → 31.0) | **passed** in 973 s: website 233 s, interact 71 s (the interaction test 36 s), review 597 s |
| interact step alone | b335211 | 32.9, 36.3 (30.0 → 25.7) | passed in 125 s, the interaction test 78 s |
| interact step alone | b335211 | 15.7, 22.6 (9.7 → 23.0) | passed in 108 s, the interaction test 47 s |
| interaction test alone | d9ccd5d | 8.2, 9.2 | passed in 38 s |
| stateful walks and job protocol alone (`review.mjs --stateful`) | d9ccd5d | 10.3, 13.4 | passed in 211 s |

- Both stages ran at a mean load above 20, so no CPU workers were added. The load rose to 42 and 47 while the review ran.
- Before, at a similar load: the same stage of the Studio steps of b335211 passed in 1,112 s at 22.7, run by another branch beside the first stage above; at load 20 one failed in `ui-studio/review` after 1,420 s (the table under "Cause").
- The interaction test waited for its clocks in its negative checks. It took 47 s at load 15.7 and 78 s at 32.9 before, and 36 and 40 s at load 24 to 26 inside the stages above.

### Fix: no clock per action in the website review (1f145f2)

Removed, in the website step (P-studio-15):

- website/review.mjs: 4.5 s per action on the pages at 17 widths, 7.5 s in the touch walk and the playground, 15 s in the live climb, 30 s in Try it, Playwright's 30 s on Try it's second page and in the accessibility scans, and 100 s for Try it's evolve search.
- website/campaign.mjs: 90 s for the evolve search of Studio's own layout and Playwright's 30 s in the paired layouts.

In their place:

- One bound of 20 minutes for the review (`jobBound`, "The website review"), with its step: the pages at 17 widths, the touch walk and the playground, the live climb, the accessibility scans, the published proof, Try it, Studio's own layout or the paired layouts. The published proof keeps its own 10 minutes inside it. Before this change the whole step took 233 to 285 s at a load of 24 to 26, in the two stages above.
- Both evolve searches wait for the search's end, proposed, failed or unchanged, and require a proposal, with Studio's status as the failure. Accept in Try it waits for accepted or failed in the same way. No check changed.
- The live climb's page keeps Playwright's clock (`page.clock`). It drives the page's timers, not the test's waits.

The review script alone, on the same build of the site, through the scheduler (`slot --here`):

| code | load mean, max | result |
|---|---|---|
| b335211 | 25.9, 29.9 (`uptime` 19.3 → 30.0) | passed in 185 s |
| 1f145f2 | 28.8, 32.8 (31.8 → 32.0), right after | passed in 178 s |
| 1f145f2 | 11.4, 18.7 (12.3 → 18.5) | passed in 129 s |

The time is the work: 119 page and width checks, 15 playground views, 4 climbs, 14 axe scans, Try it and 126 paired layouts. The clocks cost no time while they held; past one, the step failed.

### What `ui-studio/review` covers that entaxis-studio does not

For the decision whether the step retires with the 0.6.x Studio (adr-0027). The step is `node runner/review.mjs` in its default mode, ledger row P-studio-22. entaxis-studio main 939de5f checks with `cargo fmt --check`, `cargo clippy`, 46 Rust tests (`tests/cli.rs`, `document.rs`, `live.rs`, `serve.rs`, `session.rs`), `scripts/acceptance` and `scripts/ui`, which reads its screens with entaxis-ui's JSX reader, checks them and writes them with ui-web. Its subject is an Entaxis Spec model: types, machines, diagnostics, the `spec sim --step` session and scenarios over HTTP. None of its checks starts a browser, and it has no design view of a UI model yet. Its own plan puts measurements after spec's `std::measure` (P5) and editing after entaxis-ui's code editor (P6).

| check of the step | parity rows | entaxis-studio |
|---|---|---|
| Offline runner on the private form review, keyboard and touch: no `project.js` before Run; save, refuse and retry with state and measures; load, run and render timings; 9 steps, Previous and Next; cold reload; Run all; Explore with 100 walks over 7 states; no overflow at 2 desktop and 4 mobile sizes; 44 px touch targets; axe WCAG 2.1 AA; no network request | P-studio-22, U-guide-20, U-guide-30, U-guide-31 | In part: it steps, undoes, redoes and jumps through a scenario and asks `spec test` for its verdict, over HTTP, for spec models (`tests/session.rs`, `scripts/acceptance`). No page, layout, touch, accessibility, timing or exploration check. |
| Failing standalone model: a restart during the lazy load owns the worker; the fail verdict with its issue; Run all `1 passed · 1 failed`. Starter: the preview loads only on open, in a sandboxed frame | P-studio-22 (pages of P-studio-11, 12), U-guide-30, U-guide-31 | In part: a failing scenario's `spec test` difference. No page check. |
| Generated static publication in `dev --ui`: Evolve on a local HTML directory, Interaction checks 6 / 6, a derived disclosure, a proposal at 390 and 960 px with scoped CSS, Discard writes nothing; a smaller publication is rejected by Compare layouts | U-guide-23, U-guide-24, U-guide-26, U-guide-27 | No |
| Inline application: Compare layouts over 3 samples; Measurements (custom rules, a failure count that cannot be inverted, Check all, the history baseline, the same 24-step walk twice, a threshold on a component, trial limits leave the history); 13 Core witnesses; action evidence; inline journeys; a restart keeps the history and runs nothing twice | U-guide-22, U-guide-23, U-guide-25 | No |
| Starter in `dev --ui`: the clean-build KPI; 66 derived witnesses; collection journeys; the matrix `684 passed · 0 failed · 552 refused` with a refusal's detail; the file budget; metric names; the Components library; a live edit resets stale results; a run on the edited source; a failed build keeps the last page and recovers; an `object_text` regression and its improvement in the history | U-cli-07, U-guide-19, U-guide-21, U-guide-22, U-guide-23, U-guide-25 | No |
| Stateful keyboard walks: Books Run and Replay (20 states, 14 scenarios, 4 viewports of 16 walks of 12 steps with seed 104729, the replay equal, the source link); the Shelf service (3 submissions, 2 refused, 1 accepted, a fresh read after a restart); no private text; axe. Refused: a stale replay, a degraded control, an unsupported origin, an untrusted owner, a wrong owner | U-guide-03, U-guide-22 | No |
| Verified source (`fixtures/optimization.spec`): a named objective proposes; Verify passes 4 / 4 keyboard checks; Accept edits the integer default; Undo restores it | U-guide-27, U-guide-28 | No |
| The installed Studio job protocol of `entaxis-ui-browser studio`: inspect, run, replay and status; a duplicate run; an interruption; a stale revision; no path or URL in a result | P-studio-22, U-guide-23 | No |
| Form search: the objective from 184 to 148; screenshots and deltas per target and width; Preview; an unavailable service keeps Accept off; an outside edit voids the proposal | U-guide-26, U-guide-27, U-guide-28 | No |
| Website evolution: 7 pages at 3 widths; a forced measurement mismatch fails and is retried; the proposal; component filter, source location and comparison; Verify blocks, Refine verifies, over 28 views with 320 px held out; Accept writes `entaxis.ui.css`, which the CLI build and the published page use; Undo removes it; independent winners per component | U-guide-26, U-guide-27 | No |

- entaxis-studio covers none of the step's checks in a browser. Its only overlap is stepping a scenario and its verdict, for a different model language and over HTTP.
- The ledger's rule (records/parity.md, column "new line"): phase 6 rows are proven in entaxis-studio, and their 0.6.x checks stay here until then. Of the rows above, U-cli-07, U-guide-19, U-guide-27 and U-guide-30 are phase 8 (`entaxis-ui-command`): they move with the command, not with Studio.

### What `ui-studio/interact` covers that entaxis-studio does not

| check of the step | parity row | entaxis-studio |
|---|---|---|
| `runner/interaction-test.mjs`: derived routes through a real menu; a second form from one owner declaration; fields, records, omissions, command reads, openings; collection create and delete, autosave with its refusals and record edits against a disposable owner, each read back | P-studio-16 | No |
| `runner/observation-test.mjs`: labels project scalars on visible and accessible surfaces; a correction keeps component keys | P-studio-17 | No |
| `targets/web/navigation-test.mjs`: the surface adapter with history, a confirmation dialog and focus restore | P-studio-18 | No |
| `runner/proposal-test.mjs`: a layout proposal only on real frames and full-page rasters | P-studio-19 | No |
| `runner/replay-test.mjs`: the browser interpreter gives the same graph and shortest witnesses as native Core | P-studio-20 | No |
| `runner/inline-test.mjs`: a standalone review against a disposable app with distinct oracles, inside the workspace | P-studio-21 | No |

- This repository's checks of the new line, `writers:browser` and `writers:service`, test the pages ui-web writes: the console, documents, the report, tones and single files, in two browser contexts against a test server and against the Go service of the todo fixture. None of them runs Studio, the 0.6.x runner, the observer or Evolve. The service test shares one idea with P-studio-16: a form posts to its owner and the page reads the result back.

### Still open

- Closed by 5506683, 4ad34dd, 1393a8e and 1f145f2: the stateful replays' 7.5 s per action and 30 s for the service, the interact step's own clocks, the 8 s for the rebuild after a parameter edit, the review's own clocks and the website review's. They replay the Books screen 4 times and the Shelf service 3 times still; see above why they share no context. Kept, with the reasons above: Studio's bounds for its own jobs and the download check's 2 s.
- Load still sets the stage's time. Apart from the interaction test's negative checks, the removed clocks cost no time while they held; past one, a slow step failed. On d9ccd5d the stage passed in 1,206 s at a mean load of 25.6 and in 973 s at 23.7. Another branch's stage, whose Studio steps are those of b335211, ran beside the first and passed in 1,112 s at 22.7. The steps' time is their work: the website's 119 page and width checks, the review's stateful walks and its website evolution.
- Capacity. The two passing stages took 1,809 s and 1,658 s at a mean load of 36.7 and 35.0. The first is 9 s over the gate's 30-minute limit, and both are over 25 minutes. At a mean load of 42.3, `ui-studio/review` alone ran past the Studio plan's own 30-minute step limit: about 12 minutes of stateful walks and about 18 minutes of website evolution (two searches and two paired verifications of 28 views). Whether the gate gets more capacity or a lighter step is for org.
- Two failures are not explained. At a mean load of 34.9 (f3ae922), Studio hid Retry without edits again; the same flow with its reports kept passed at 45.5. At 30.0 (4abd039), the website's first browser job failed about 2 minutes into the evolution; the same verification replayed outside Studio passed three times at 43.5. Studio's dev server does not keep a job's error. Since 4abd039 and baa078f the test names the blocked views and adds the failed job's record, so the next occurrence says why.

## writers:browser, hub.spec.mjs: the menu stays open (2026-12-25)

- Revision: b3e9ec4, half of the gate with a browser. 276 tests passed, one failed: "a click outside a menu or on its link closes it", at its first click outside.
- The menu of `hub.html` opens without a script. Only the click outside needs `app.js`, so a page whose script did not come shows this and nothing else.
- **Cause.** Chromium drops every running request with `net::ERR_NETWORK_CHANGED` when a network link of the machine appears or goes. Each container that starts on the same machine makes one and removes it. Playwright waits for the `load` event, which comes without the script too.
- Proof, in a network namespace of its own on one machine: with a quiet network 100 of 100 loads had their script. While a link came and went, 40 of 100 had lost it, all 40 with that error. The test itself passed 35 of 60 times there.
- That a container started during the failed run is inferred: the run kept no trace of its requests.
- **Fix.** The browser tests run in a network namespace of their own (`unshare --net`), at each of the four places that start Playwright. `writers/ui-web/tests/browser/network.mjs` switches its loopback link on and adds a second link that leads nowhere. With a link that came and went outside, the test passed 60 of 60 times.
- The first form had the loopback link alone, and the gate refused it: 277 passed, one failed, "the script has no WebRTC, which a document has". Its second half asks a STUN server on this machine from the document, and Chromium asks none when the machine has no other link. So the namespace gets one.
- Without `unshare`, on a system other than Linux, `npx playwright test` in `writers/ui-web/tests/browser` runs the same tests.

## writers:browser, stage.spec.mjs: the picture differs after the stop (2026-12-25)

- Revision: on main since 47046e7. The test compared two pictures of the drawing, before and after its script was stopped. With 12 of them side by side 92 of 200 failed.
- **Cause.** The drawing is the same. The pictures differ in four pixels at the lower left corner of its frame, by 1 of 255: Chromium rounds the blended pixels of a round corner up or down from one picture to the next.
- A wait for two more frames of the script did not help: 122 of 200 failed.
- **Fix.** The test compares the drawing without 8 pixels at its edge. 400 of 400 passed under the same load.

## writers:browser, run.spec.mjs: no worker when the run is Running (2026-12-25)

- Revision: 711fb42, half of the gate with a browser. 277 tests passed, one failed: "B1: the page runs the compiled program, shows its output and exit, and sends its uses to it". It had counted 0 workers where one is expected. The test is this way since a18edcb.
- **Cause.** The page says "Running" as soon as it has made the worker, before the worker answers anything. Playwright hears of a new worker from the browser a moment later. The test counted without waiting. The later counts of this file follow an answer of the worker, which comes after that notice.
- Proof, 12 of the test side by side on one machine: 5 of 400 failed, each at this count with 0 workers.
- **Fix.** The test waits for the count. 400 of 400 passed under the same load.
