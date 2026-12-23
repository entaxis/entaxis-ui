---
package: library-kit
summary: The navigation of the site, the page at hand marked.
args:
  pages: list<any>
  current: string
---
<nav class="main" aria-label="Pages">
  <Each of={pages} as="page">
    <If test={default(page.apart, false)}>
      <span class="rule" aria-hidden="true" />
    </If>
    <a href={`${page.file}`} aria-current={if(page.id == current, "page", null)}>{page.label}</a>
  </Each>
</nav>
