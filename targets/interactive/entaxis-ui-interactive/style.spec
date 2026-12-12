part entaxis-ui-interactive;

/// An isolated reading card. The cover is a CSS drawing with no external assets.
fn library_sheet() -> String {
    css! """
        :root {
          color-scheme: light dark;
          --page:#f4f3ec; --surface:#fffef9; --ink:#192a25; --muted:#4e625c; --edge:#c9d1c9;
          --accent:#006951; --on-accent:#fff; --cover:#075444; --paper:#f0f3ce; --spine:#05392f;
          --base:1rem; --small:.875rem; --title:2.44rem; --display:3.05rem;
          --u:.25rem; --s:.5rem; --m:.75rem; --gap:1rem; --pad:1.5rem; --wide:2rem;
          --radius:.5rem; --measure:58rem;
        }
        @media (prefers-color-scheme:dark) {
          :root {
            --page:#101917; --surface:#1b2926; --ink:#f2f5e8; --muted:#bdcfc5;
            --edge:#526860; --accent:#93e5c4; --on-accent:#102d23;
          }
        }
        * { box-sizing:border-box }
        body {
          min-block-size:100svh; margin:0 auto; max-inline-size:var(--measure); padding:var(--gap);
          font:var(--base)/1.5 system-ui,sans-serif; color:var(--ink); background:var(--page);
          display:flex; flex-direction:column; gap:var(--wide); overflow-wrap:anywhere;
        }
        header { font-size:1.25rem; font-weight:650; display:flex; align-items:center; gap:var(--s) }
        .mark { color:var(--accent); font:bold 1.25rem/1 monospace }
        main { margin:auto 0 }
        article {
          display:grid; gap:var(--pad); align-items:center; padding:var(--gap);
          background:var(--surface); border:1px solid var(--edge); border-radius:var(--radius);
        }
        .jacket {
          position:relative; isolation:isolate; display:grid; align-content:space-between;
          min-block-size:9rem; overflow:hidden; padding:var(--gap) var(--pad);
          color:var(--paper); background:var(--cover); border-inline-start:var(--s) solid var(--spine);
        }
        .series { font:600 var(--small)/1.5 system-ui,sans-serif; letter-spacing:.1em; text-transform:uppercase }
        .jacket .series,.issue { justify-self:start; background:var(--cover); box-shadow:0 0 0 var(--s) var(--cover) }
        .issue { font:var(--display)/1 Georgia,serif }
        .rings {
          position:absolute; z-index:-1; inset-inline-end:-22%; inset-block-start:32%;
          inline-size:78%; aspect-ratio:1; border-radius:50%;
          background:repeating-radial-gradient(circle,transparent 0 7%,var(--paper) 7.4% 8%);
        }
        p,h1 { margin:0 }
        .details { min-inline-size:0 }
        .details .series { color:var(--accent) }
        h1 { margin-block:var(--s); font:normal var(--title)/1.15 Georgia,serif; letter-spacing:-.03em }
        .blurb,small,footer { color:var(--muted) }
        .controls { display:flex; gap:var(--s); flex-wrap:wrap; margin-block:var(--pad) var(--s) }
        button,textarea { font:inherit; border-radius:var(--radius); padding:var(--s) var(--gap); color:inherit }
        button {
          min-block-size:2.75rem; font-weight:650; cursor:pointer; color:var(--accent);
          border:1px solid var(--accent); background:var(--surface);
        }
        #borrow:enabled { background:var(--accent); color:var(--on-accent) }
        button:disabled { background:var(--page); color:var(--muted); border-color:var(--edge); cursor:default }
        button:hover:enabled { text-decoration:underline; text-underline-offset:var(--u) }
        :focus-visible { outline:2px solid var(--accent); outline-offset:var(--u) }
        label { display:block; font-weight:600; margin-block:var(--pad) var(--s) }
        textarea {
          display:block; color:var(--ink); background:var(--surface);
          border:1px solid var(--muted); inline-size:100%; min-inline-size:0; resize:vertical;
        }
        textarea::placeholder { color:var(--muted); opacity:1 }
        small,footer { font-size:var(--small) }
        small { display:block; margin-top:var(--u) }
        @media (min-width:42rem) {
          body { padding:var(--wide) }
          article { grid-template-columns: minmax(0,3fr) minmax(0,4fr); gap:var(--wide); padding:var(--wide) }
          .jacket { align-self:stretch; padding:var(--wide); border-inline-start-width:var(--m) }
          .rings { inset-inline-end:-44%; inset-block-start:22%; inline-size:115% }
        }
    """
}
