---
package: library-kit
summary: One page of an invented lending library, its banner, its content and its footer.
args:
  site: any
  current: string
  title: string
  children: html
let:
  news: SiteNews(site, current)
---
<doctype />
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>{title + " - " + site.name}</title>
    <link rel="stylesheet" href="style.css" />
  </head>
  <body>
    <a class="skip" href="#content">To the content</a>
    <header class="bar">
      <a class="home" href="index.html"><b>{site.name}</b></a>
      {SiteNav(site.pages, current)}
    </header>
    <main id="content">
      {let.news}
      {children}
    </main>
    <footer>
      <span>{site.name}</span>
      <If test={sh_text(site.hours) != ""}>
        <span>{"Open " + sh_text(site.hours)}</span>
      </If>
      <Each of={default(site.groups, [])} as="group">
        <nav aria-label={group.title}>
          <b>{group.title}</b>
          <Each of={group.pages} as="page">
            <a href={page.file}>{page.label}</a>
          </Each>
        </nav>
      </Each>
    </footer>
    <If test={contains(let.news + children, "<time")}>
      <script>{sh_script()}</script>
    </If>
  </body>
</html>
