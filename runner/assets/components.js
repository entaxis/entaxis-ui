// A row is a page-local component instance across all sampled widths.
// Expanding or filtering the report never starts another simulation.
globalThis.componentReport=function componentReport(a,after,selected,inspect) {
  const get=id=>document.getElementById("ui-"+id);
  const panel=get("components"),list=get("list"),query=get("filter"),changed=get("improved"),more=get("more");
  const rows=Array.from(a.components,([k,c])=>{
    const before=a.baseline.scores.get(k), now=after?.scores.get(k);
    return {...c,before,now,choice:selected?.get(k),saved:now ? before.height-now.height : 0};
  }).sort((a,b)=>b.saved-a.saved);
  const measured=rows.filter(x=>x.before.observations).length;
  const better=rows.filter(x=>x.saved>0).length;
  get("count").textContent="Component KPIs · "+measured+" measured · "+(rows.length-measured)+" inactive"+
    (after ? " · "+better+" smaller" : "");
  panel.open=!!after;
  query.value="";
  changed.checked=false;
  changed.disabled=!after;
  const text=(tag,s)=>{ const el=document.createElement(tag); el.textContent=s; return el; };
  function row(c) {
    const {name,id,views,choice,before,now,saved}=c;
    const block=document.createElement("details"), title=document.createElement("summary");
    block.dataset.saved=saved;
    block.dataset.page=name;
    block.dataset.id=id;
    const score=before.observations ? before.height+(now ? " → "+now.height : "")+" px" : "Inactive";
    title.append(text("strong",c.label),text("span",name),text("b",score),text("em",saved ? "−"+saved+" px" : "·"));
    block.append(title);
    let at;
    for (const x of views) {
      const y=after?.observed.find(v=>v.name===name && v.w===x.w && v.h===x.h).components.get(id);
      const size=v=>v.width+" × "+v.height+" · "+v.footprint+" px";
      if (x.status==="visible" && (!at || (y && x.footprint>y.footprint))) at=x;
      block.append(text("p",x.w+" × "+x.h+" · "+(x.status==="visible" ? size(x)+(y ? " → "+size(y) : "") : x.status)+
        (x.target ? " · Scroll to reach "+x.target.reach+(y ? " → "+y.target.reach : "")+" px" : "")+
        (x.issues.length ? " · "+x.issues.join(", ") : "")));
    }
    const fields=[...c.fields].join(", ");
    const edits=choice && [...c.fields].map(key=>[key,key.startsWith("padding") ? choice.padding : choice.gap])
      .filter(([,by])=>by).map(([field,by])=>field+" −"+by+" px").join(" · ");
    block.append(text("p",edits || (fields ? "Adjustable · "+fields : "No direct spacing adjustment")));
    if (at && inspect) {
      const button=text("button","Compare "+c.label);
      button.type="button";
      button.onclick=()=>inspect(name,id,at);
      block.append(button);
    }
    globalThis.appendSourceLink?.(block,name,id);
    return block;
  }
  let limit;
  function show() {
    const match=query.value.trim().toLowerCase();
    const items=rows.filter(x=>(!changed.checked || x.saved>0) && (x.name+" "+x.label).toLowerCase().includes(match));
    list.replaceChildren(...items.slice(0,limit).map(row));
    if (!items.length) list.append(text("p","No matching components."));
    more.hidden=limit>=items.length;
    more.textContent="Show more · "+Math.min(limit,items.length)+" of "+items.length;
  }
  more.onclick=()=>{limit+=40; show();};
  query.oninput=changed.onchange=()=>{limit=6;show();};
  query.oninput();
};
