# Entaxis UI

`entaxis-ui.md` is the proposal. Record compatibility decisions, fixture evidence and profile gaps in `records/`. Implement portable behavior in typed Entaxis functions and systems. Keep platform bindings in targets. The model must check without the catalog or a target.

- Read [the review](records/review.md) for proof boundaries and [the inventory](records/migration.md) for current owners. The pinned release catalog differs from catalog main.
- Use the Entaxis bot and managed worktrees. Never push the private tutorial patch to tutorial. No public release or macOS runner while the repository is private.
- Run builds and tests through `slot --here --timeout 30m task check`. Keep tests and drivers independent of generated output. Compare the integrated site and its baseline. Preserve source, never edit generated HTML.
- Compare reviewed output with `task reviewed` after the integration run. Update changed golden records only after reviewing the semantic and visual differences. The Swift templates are raw text parts. Format the emitter entry point separately to preserve readable templates.
- Compare the tutorial archive and the local page types with `task pages:check`. The two editions use a single Linux executable. Keep layout decisions in Entaxis and widget measurement in the target.
- Keep generated output in build/. Track reviewed, reproducible records outside it. Run the same suite after any merge and before publishing.
- Preserve the existing users of systems/ui, ui-core, ui-web and their dependents until each migration has its own comparison and rollback.
