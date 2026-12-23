---
package: shelf-views
summary: "The shelf: how many books are out, each of them, and those at home."
args:
  site: any
  shelf: any
let:
  books: filter(default(shelf.books, []), b => type_of(b) == "map")
  out: sort_by(filter(let.books, b => len(default(b.lent_to, [])) > 0), b => 0 - default(b.days, 0))
  home: filter(let.books, b => len(default(b.lent_to, [])) == 0)
---
<SitePage site={site} current="shelf" title="Shelf">
  <section class="head">
    <p class="kicker">Lending library</p>
    <h1>Where the books are</h1>
    <ul class="figures">
      <Figure value={str(len(let.out))} label="Out" />
      <Figure value={str(len(let.home))} label="At home">{str(len(filter(let.home, b => sh_late(b)))) + " just back"}</Figure>
    </ul>
  </section>
  <section class="band">
    <h2>Out</h2>
    <If test={len(let.out) == 0}>
      {Nothing("No book is out.")}
      <Else>
        <div class="cards">
          <Each of={let.out} as="b">
            <BookCard book={b} site={site} />
          </Each>
        </div>
      </Else>
    </If>
  </section>
  <section class="band">
    <h2>At home</h2>
    <If test={len(let.home) == 0}>
      {Nothing("Every book is out.")}
      <Else>
        <ul class="home">
          <Each of={let.home} as="b">
            <li id={`b-${sh_slug(b.title)}`}>
              <span>
                <code>{b.title}</code>
                {Star(site, b)}
                <br />
                <span class="soft">{default(b.about, "")}</span>
              </span>
              <span class="soft">{default(b.since, "")}</span>
            </li>
          </Each>
        </ul>
      </Else>
    </If>
  </section>
</SitePage>
