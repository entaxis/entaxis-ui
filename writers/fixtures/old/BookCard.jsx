---
package: shelf-views
summary: "One book on loan: its title, its marks, what it is about and who has it."
args:
  book: any
  site: any
---
<article class="card" id={`b-${sh_slug(book.title)}`}>
  <header>
    <h3>{book.title}{Star(site, book)}</h3>
    {if(sh_late(book), Mark(if(book.days > 30, "bad", "warn"), "late by " + str(book.days)), "")}{join_with(map(default(book.tags, []), tag => Mark("plain", tag)), "")}
  </header>
  <p>{default(book.about, "")}</p>
  <div class="meta">
    <span>Lent to {join_with(default(book.lent_to, []), ", ")} ({str(len(default(book.lent_to, [])))})</span>
    <span>Since {default(book.since, "")}</span>
    <If test={!(sh_text(book.shelfmark) == "")}>
      <span>
        {"Shelf "}
        <code>{sh_text(book.shelfmark)}</code>
      </span>
    </If>
  </div>
</article>
