# Entaxis UI

`entaxis-ui.md` describes the product design. Record compatibility decisions, fixture evidence and profile gaps in `records/`. Implement portable behavior in typed Entaxis functions and systems. Keep platform bindings in targets. The model must check without the catalog or a target.

- Track open work and ownership changes in [the roadmap](roadmap.spec). Keep portable rules independent of browser, service and deployment APIs. Ask the owner before forwarding a language gap to Core.
- Read [the review](records/review.md) for proof boundaries and [the inventory](records/migration.md) for current owners. The pinned release catalog differs from catalog main.
- Use the Entaxis bot and managed worktrees. Never push the private tutorial patch to tutorial. No public release or macOS runner while the repository is private.
- Keep the user build independent of the workstation. The standalone command runs Entaxis directly. Keep semantics in the specifications and transport and file ownership in the command. Do not put workspace orchestration in the user guide.
- Use `slot --here --timeout 30m` on this workstation, including before `go build -trimpath -o build/entaxis-ui .`, `build/entaxis-ui build website` and `go test -count=1 .`. Export ENTAXIS_HOME for the release. Set UI_BROWSER=1 for the fixtures. Keep references to this machine's scheduler out of reader documentation and rendered pages. Run the full suite on the clean commit before publishing.
- Run integration tests through `slot --here --timeout 30m task check`. Keep tests and drivers independent of generated output. Compare the integrated site and its baseline. Preserve source, never edit generated HTML.
- Compare reviewed output with `task reviewed` after the integration run. Update changed golden records only after reviewing the semantic and visual differences. The Swift templates are raw text parts. Format the emitter entry point separately to preserve readable templates.
- Compare the tutorial archive and the local page types with `task pages:check`. The two editions use a single Linux executable. Keep layout decisions in Entaxis and widget measurement in the target.
- Keep consumer-specific fields, examples, session setup and independent owner evidence in the application. Derive interactions here from the existing declaration. Reuse Core and the catalog ui-journey dialect. Keep browser operations in targets/web and report unsupported surfaces as gaps. Use only disposable local fixtures for writes.
- Keep generated output in build/. Track reviewed, reproducible records outside it. Run the same suite after any merge and before publishing.
- Preserve the existing users of systems/ui, ui-core, ui-web and their dependents until each migration has its own comparison and rollback.
