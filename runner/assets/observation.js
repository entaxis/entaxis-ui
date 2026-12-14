// A bounded target-size experiment. The same CSS is measured on disposable hosts and inert pages.
globalThis.uiTrial = {
  name:"44 px controls",
  css:"button, input:not([type=hidden],[type=radio],[type=checkbox]), select, [role=button] { min-height:44px; min-width:44px }"
}

// Both the browser and the offline runner read units and direction from the same
// checked declarations. Never infer that a measure named "total" counts files.
globalThis.uiMeasureQuery = 'metaspecs | where has(it,"measures") | select [it._key, from_entries(map(keys(it.measures),|k| [k,{unit:default(it.measures[k].unit,""),better:default(it.measures[k].better,"neutral")}]))]'

// The publisher may attach numeric application measurements to a declared key.
// A publisher cannot replace geometry observed by the rendering target.
globalThis.componentMeasures = function componentMeasures(nodes,values={}) {
  return nodes.map(n=>{
    if(!Object.hasOwn(values,n.key))return n
    const row=values[n.key]
    if(!row || Array.isArray(row) || typeof row!=="object" ||
        Object.entries(row).some(([k,v])=>!k.trim() || k.startsWith("subtree_") ||
          ["violations","screen_ready_ms","load_ms","first_paint_ms","projection_ms"].includes(k) ||
          Object.hasOwn(n.measures,k) || !Number.isSafeInteger(v) || v<0))
      throw Error("Invalid or conflicting measurement for "+n.key)
    return {...n,measures:{...n.measures,...row}}
  })
}

// Self-contained so a browser driver can evaluate this function in another document.
// Only declared paths and structural positions leave the page. Never return DOM IDs,
// text, URLs, input values or the record keys carried in repeated paths.
globalThis.readObservation = function readObservation(source=document) {
  const doc=source.documentElement ? source : document
  // The host can bind a responsive disclosure using its local selectors. Report structural
  // keys only. A second capture verifies the actual controls inside a collapsed panel.
  const region=source.region && doc.querySelector(source.region), regionKeys=[]
  const collapsedTrigger=source.trigger && doc.querySelector(source.trigger)
  const view=doc.defaultView, root=doc.documentElement, scroller=doc.scrollingElement || root
  const components=[], names=new Map(), slots=new Map()
  // An owner can aggregate many leaves. Static reviews verify every contributing
  // element on the original page. Never export its text, attributes or selector.
  const findings=source.trace ? [] : null
  const shownPositions=[]
  let position=-1
  const flag=(owner,measure,value=1)=>findings?.push({key:owner.key,measure,value,position})
  function publicPath(raw) {
    let path="", repeat=false
    for (const part of raw.split("/")) {
      let segment=part
      if (repeat || !/^[a-z][a-z0-9._-]{0,80}$/i.test(part) || /[0-9a-f]{12}/i.test(part)) {
        if (!slots.has(path)) slots.set(path,new Map())
        const positions=slots.get(path)
        if (!positions.has(part)) positions.set(part,positions.size+1)
        segment="["+positions.get(part)+"]"
      }
      path+=(path?"/":"")+segment
      repeat=/^(rows?|items?|keys?)$/i.test(part)
    }
    return path
  }
  function component(el,owner) {
    const tag=el.localName
    const path=owner && (el.getAttribute("data-ui-path") || el.getAttribute("data-element"))
    // Only the inert, locally authored projection may use public JSX IDs.
    const authored=owner && source.documentElement && source!==document && el.id
    const base=path ? publicPath(path) : authored ? "#"+el.id : owner ? owner.key+"::"+tag : "$"
    const index=(names.get(base) || 0)+1
    names.set(base,index)
    const key=index===1 && (path || authored || !owner) ? base : base+"["+index+"]"
    const measures={width:0,height:0,controls:0,visible:0,inactive:0,hidden:0,clipped:0,
      offscreen:0,overflow:0,scroll:0,small:0,occluded:0,reach:0,scrolling:0}
    const row={key,parent:owner?.key || "",tag,measures}
    components.push(row)
    return row
  }

  const page=component(root,null), width=scroller.clientWidth, height=scroller.clientHeight
  const dx=Math.max(0,scroller.scrollWidth-width), dy=Math.max(0,scroller.scrollHeight-height)
  Object.assign(page.measures,{width,height:height+dy,visible:1,overflow:dx,scroll:dy})
  if(dx>1)flag(page,"overflow",dx)
  const closed=mode=>mode==="hidden" || mode==="clip"
  const rootStyle=view.getComputedStyle(root), bodyStyle=view.getComputedStyle(doc.body)
  const viewportMode=axis=>closed(rootStyle[axis]) ||
    (rootStyle[axis]==="visible" && closed(bodyStyle[axis])) ? "clip" : "auto"
  const viewport={left:0,top:0,right:width,bottom:height,el:scroller,
    x:viewportMode("overflowX"),y:viewportMode("overflowY"),rtl:rootStyle.direction==="rtl"}
  const fixed={...viewport,x:"clip",y:"clip"}
  // Traverse from the innermost scrollport out. Project a box after each possible
  // scroll so the same distance is never charged twice. Keep the actual exposed
  // rectangle separately for hit testing, without scrolling or focusing anything.
  function inspect(el,box,port,control,measures,clipped) {
    const target={left:box.left,right:box.right,top:box.top,bottom:box.bottom}
    const exposed={...target}
    let distance=0, outside=false
    for (let p=port; p; p=p.parent) {
      for (const axis of ["x","y"]) {
        const mode=p[axis]
        if (mode==="visible") continue
        const x=axis==="x", lo=x?"left":"top", hi=x?"right":"bottom"
        exposed[lo]=Math.max(exposed[lo],p[lo])
        exposed[hi]=Math.min(exposed[hi],p[hi])
        const before=target[lo]-p[lo], after=target[hi]-p[hi]
        if (before>=-0.5 && after<=0.5) continue
        if (!p.parent || !closed(mode)) outside=true
        if (closed(mode)) {
          clipped=true
          target[lo]=Math.max(target[lo],p[lo])
          target[hi]=Math.min(target[hi],p[hi])
          continue
        }
        // A box spanning the whole port already shows as much as possible.
        const want=before<0 && after>0 ? 0 : before<0 ? before : after
        const range=x?p.el.scrollWidth-p.el.clientWidth:p.el.scrollHeight-p.el.clientHeight
        const offset=x?p.el.scrollLeft:p.el.scrollTop
        const start=(x && p.rtl ? -range : 0)-offset
        const move=Math.min(start+range,Math.max(start,want))
        distance+=Math.abs(move)
        target[lo]-=move
        target[hi]-=move
      }
    }
    if (clipped) measures.clipped++
    if (control && outside) {
      measures.offscreen++
      measures.reach=Math.ceil(distance)
    }
    if (exposed.left>=exposed.right || exposed.top>=exposed.bottom) return
    const hit=doc.elementFromPoint((exposed.left+exposed.right)/2,(exposed.top+exposed.bottom)/2)
    if (!hit || el.contains(hit) || hit.contains(el)) return
    // A descendant of a fixed header can intercept the target as well.
    for (let node=hit; node && !node.contains(el); node=node.parentElement) {
      const pos=view.getComputedStyle(node).position
      if (pos==="fixed" || pos==="sticky" || node.matches("dialog[open]")) {
        measures.occluded++
        break
      }
    }
  }

  const states=new WeakMap([[root,{owner:page,port:viewport}]])
  const interactive="a[href],button,input,select,textarea,summary,[contenteditable]:not([contenteditable=false]),"+
    "[role=button],[role=link],[role=tab],[role=switch],[role=checkbox],[role=radio],[role=combobox],"+
    "[role=menuitem],[role=menuitemcheckbox],[role=menuitemradio],[role=textbox],[role=searchbox],"+
    "[role=slider],[role=spinbutton],[role=listbox]"
  for (const el of doc.querySelectorAll("body,body *")) {
    position++
    const parent=states.get(el.parentElement)
    if (!parent || el.matches("style,script,noscript,template,option,optgroup,source,meta,link,title")) continue
    const control=el.matches(interactive)
    // Allocate before testing visibility. A hidden sibling still owns its position.
    const own=control || el.matches("[data-ui-path],[data-ui-id],[data-element],[id]")
    const owner=own?component(el,parent.owner):parent.owner
    if (own && region?.contains(el)) regionKeys.push(owner.key)
    const m=owner.measures
    const state={owner,port:parent.port,inactive:parent.inactive || el===collapsedTrigger ||
      el.matches("[hidden],[inert],[aria-hidden=true],input[type=hidden],dialog:not([open])") ||
      (el.parentElement.matches("details:not([open])") && !el.matches("summary:first-of-type"))}
    states.set(el,state)
    if (state.inactive) {
      if (own) m.inactive=1
      continue
    }
    const style=view.getComputedStyle(el), box=el.getBoundingClientRect()
    const choice=el.matches("input[type=checkbox],input[type=radio]") && el.labels?.length
    if ((box.width && box.height && Math.min(box.width,box.height)<=1 &&
        (style.clipPath!=="none" || style.clip!=="auto" || choice)) ||
        (el.matches("[popover]") && !el.matches(":popover-open"))) {
      state.inactive=true
      if (own) m.inactive=1
      continue
    }
    const content=control || el.matches("img,video,canvas,iframe") ||
      Array.from(el.childNodes).some(n=>n.nodeType===3 && /\S/.test(n.data))
    if (own) {
      m.controls=Number(control)
      m.width=Math.round(box.width)
      m.height=Math.round(box.height)
    }
    const transparent=parent.transparent || style.opacity==="0"
    state.transparent=transparent
    const shown=!transparent && style.visibility==="visible" && (style.display==="contents" ||
      (box.width>0 && box.height>0 && (el.checkVisibility?.({opacityProperty:true}) ?? true)))
    if (own) m.visible=Number(shown)
    if (!shown) {
      if (content && (own || m.visible)) {
        m.hidden++
        flag(owner,"hidden")
      }
      continue
    }
    if(findings)shownPositions.push(position)
    if (style.position==="fixed") state.port=fixed
    let clip=false
    const port=el!==doc.body && (style.overflowX!=="visible" || style.overflowY!=="visible")
    const across=el.clientWidth ? Math.max(0,el.scrollWidth-el.clientWidth) : 0
    if (owner!==page && (own || content || port)) {
      m.overflow=Math.max(m.overflow,across)
      if(across>1)flag(owner,"overflow",across)
    }
    if (port) {
      const left=box.left+el.clientLeft, top=box.top+el.clientTop
      const x=style.overflowX, y=style.overflowY
      state.port={parent:state.port,el,left,top,right:left+el.clientWidth,bottom:top+el.clientHeight,
        x,y,rtl:style.direction==="rtl"}
      const down=Math.max(0,el.scrollHeight-el.clientHeight)
      clip=(closed(x) && across>1) || (closed(y) && down>1)
      const scrollable=mode=>mode==="auto" || mode==="scroll"
      if ((scrollable(x) && across>1) || (scrollable(y) && down>1)) m.scrolling++
      if (owner!==page && scrollable(y)) m.scroll+=down
    }
    if (!own && !content && !clip) continue
    if (control) {
      let hit=box
      if (choice) for (const label of el.labels) {
        const area=label.getBoundingClientRect()
        if (Math.min(area.width,area.height)>Math.min(hit.width,hit.height)) hit=area
      }
      if (!(el.matches("a[href]") && style.display==="inline") && Math.min(hit.width,hit.height)<44) m.small++
    }
    const clipped=m.clipped, occluded=m.occluded
    inspect(el,box,style.position==="fixed"?fixed:parent.port,control,m,clip)
    if(m.clipped>clipped)flag(owner,"clipped")
    if(m.occluded>occluded)flag(owner,"occluded")
  }
  if(findings)return {components,findings,shown:shownPositions}
  return region ? {components,regionKeys} : {components}
}
