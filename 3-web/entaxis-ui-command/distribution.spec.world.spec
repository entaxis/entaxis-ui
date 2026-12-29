// entaxis-ui-command/distribution.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.


/// The same inputs stage a fresh local installation and describe the minimum package.
query installation {
    package entaxis-ui-command
    | answer distribution()
}

/// Stage the verified browser driver in the development add-on.
query observer {
    package entaxis-ui-command
    | answer browser_package()
}
