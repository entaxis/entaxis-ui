// web/entaxis-ui-surface-web.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui-surface-web;
use entaxis-ui-surface;

/// A local preview has no import loader or service access. Its data comes from escaped markup.
fn simulation_module() -> String {
    trim(decl("embedded-code:entaxis-ui-surface-web/projection").text)
}

/// Web form controls consume the same required flags as other targets.
fn requirement_module() -> String {
    "\nconst inputDisplay = " + trim(decl("embedded-code:entaxis-ui-surface-web/display").text)
        + "\n"
        + decl("embedded-code:entaxis-ui-surface-web/requirements").text
        + "\n"
}

/// Native disclosure groups and filtering retain link order and accessible names.
fn navigation_controls() -> String {
    join_with(
        [
            "const navDisplay = " + trim(decl("embedded-code:entaxis-ui-surface-web/display").text),
            "export function navigationSection({label, name, links}, link) {",
            "  const group = document.createElement('details')",
            "  group.dataset.section = name",
            "  const title = document.createElement('summary')",
            "  title.textContent = navDisplay.text(label)",
            "  const list = document.createElement('div')",
            "  list.dataset.uiNavLinks = ''",
            "  group.append(title, list)",
            "  for (const item of links) {",
            "    navDisplay.text(item.label)",
            "    const a = link(item)",
            "    if (!a) continue",
            "    a.dataset.lookup = [item.label,...(item.synonyms ?? [])].join(' ').toLowerCase()",
            "    if (a.getAttribute('aria-current') && a.getAttribute('aria-current') !== \
                'false') group.open = true",
            "    list.append(a)",
            "  }",
            "  if (group.open) group.classList.add('current')",
            "  group.hidden = !list.childElementCount",
            "  return group",
            "}",
            "",
            "export function navigation(groups, label, prompt) {",
            "  const nav = document.createElement('nav')",
            "  nav.setAttribute('aria-label', navDisplay.text(label))",
            "  const search = document.createElement('input')",
            "  search.type = 'search'",
            "  search.placeholder = navDisplay.text(prompt)",
            "  search.setAttribute('aria-label', prompt)",
            "  nav.append(search, groups)",
            "  search.addEventListener('input', () => {",
            "    const q = search.value.trim().toLowerCase()",
            "    for (const group of nav.querySelectorAll('details')) {",
            "      let matches = 0",
            "      for (const a of group.querySelectorAll('a[data-lookup]')) {",
            "        a.hidden = !a.dataset.lookup.includes(q)",
            "        if (!a.hidden) matches++",
            "      }",
            "      group.hidden = !matches",
            "      group.open = !!q || group.classList.contains('current')",
            "    }",
            "  })",
            "  return nav",
            "}",
        ],
        "\n",
    )
}

/// The application supplies the permitted links. Every view shares the same compiled policy.
fn navigation_module() -> String {
    join_with(
        [
            "const policy = " + to_json(panel_transitions()),
            trim(decl("embedded-code:entaxis-ui-surface-web/drawer").text),
            navigation_controls(),
        ],
        "\n",
    )
}

/// Include once in a surface host. Targets receive a finite table and the native bindings.
fn controls_module() -> String {
    join_with(
        [
            "const controlRules = " + to_json(disclosure_policy()),
            "const pagerRules = " + to_json(pager_policy()),
            "const controlDisplay = " + trim(decl("embedded-code:entaxis-ui-surface-web/display").text),
            decl("embedded-code:entaxis-ui-surface-web/disclosures").text,
        ],
        "\n",
    )
}
