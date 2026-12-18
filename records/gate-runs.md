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

## Open

- Why `ui-studio/review` takes about 1,000 s, and why its browser approval is not issued under load.
- Whether that step still covers anything entaxis-studio's own checks do not, since the 0.6.x Studio moves to entaxis-studio (adr-0027).
