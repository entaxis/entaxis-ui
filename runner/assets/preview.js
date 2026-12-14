// Parse in an inert template. The offline inspector only shows static HTML.
// A live project may also use assets in the development server's public folder.
globalThis.renderProjection = async function renderProjection(mount, files, name, timing, live = false) {
  const request = mount.request = {};
  const inspecting = !live && timing === null;
  const sandbox = globalThis.entaxisProject?.sandbox;
  const styles = live || inspecting || sandbox || location.protocol==="http:";
  const base = styles ? new URL(sandbox ? "./" : "app/",location.href).href : "";
  const asset = key => styles && /^[a-zA-Z0-9_][a-zA-Z0-9_./-]*$/.test(key) && !key.includes("..");
  const local=(path,from=name)=>{
    if(!base || !path || path.startsWith("#"))return path;
    const url=URL.parse(path,new URL(from,base));
    if(!url || !url.href.startsWith(base))return "";
    return url.href.slice(base.length).split(/[?#]/)[0];
  };
  // Share even concurrent reads between views of the same published snapshot.
  // A local development build may change these files between checks.
  const cached=(path,load)=>{
    if (!sandbox) return load();
    const cache=renderProjection.assets;
    if (!cache.has(path)) cache.set(path,load().catch(error=>{cache.delete(path);throw error}));
    return cache.get(path);
  };
  const inline=path=>cached("data:"+path,async()=>{
    const response=await fetch(base+path);
    if (!response.ok) return "";
    const reader=new FileReader();
    const encoded=new Promise(resolve=>{reader.onloadend=()=>resolve(reader.result);});
    reader.readAsDataURL(await response.blob());
    return encoded;
  });
  const template = document.createElement("template");
  // A fragment parser would otherwise discard the document's theme and language.
  template.innerHTML = files[name].replace(/<(\/?)(html|body)(?=[\s>])/gi,"<$1doc-$2");
  const content = template.content;
  // Only inspection needs the captions discarded by the sanitizer. Keep them
  // with the ephemeral projection, never in the markup of an executable frame.
  const snapshot=globalThis.entaxisProject?.live?.system==="entaxis-ui-static/Review";
  const captions=[];
  if (inspecting) {
    const discarded=snapshot ? "title:not(svg *)" : "title,svg desc,svg text,svg[aria-label]";
    for (const node of content.querySelectorAll(discarded)) {
      if (node.closest("[hidden]")) continue;
      captions.push(node.localName==="svg"?node.getAttribute("aria-label"):node.textContent);
    }
  }
  content.querySelectorAll("title:not(svg *),meta,base,iframe,object,embed,template,noscript").forEach(el => el.remove());
  if(snapshot)content.querySelectorAll("svg foreignObject,svg animate,svg set,svg animateTransform").forEach(el=>el.remove());
  else content.querySelectorAll("svg").forEach(el=>el.remove());
  for (const script of content.querySelectorAll("script")) {
    if (snapshot || !live || !asset(script.getAttribute("src") || "")) script.remove();
  }
  for (const link of content.querySelectorAll("link")) {
    const key = local(link.getAttribute("href"));
    let css = Object.hasOwn(files,key) ? files[key] : null;
    if (styles && link.rel === "stylesheet" && !css && asset(key || "")) {
      // The opaque frame cannot request a font with the parent's origin.
      css = await cached("css:"+key,async()=>{
        const sheet = await fetch(base+key);
        if (!sheet.ok && sandbox) throw Error("Missing stylesheet: "+key);
        return sheet.ok ? sheet.text() : null;
      });
    }
    if (link.rel === "stylesheet" && typeof css === "string") {
      if (styles) for (const [url,path] of css.matchAll(/url\(["']?([\w./-]+\.woff2?)["']?\)/gi)) {
        const file=local(path,key);
        if (!asset(file)) continue;
        const encoded=await inline(file);
        if (encoded) css=css.replaceAll(url,"url(" + encoded + ")");
      }
      const style = document.createElement("style");
      style.textContent = css.replace(/<\/style/ig,"<\\/style");
      link.replaceWith(style);
    } else if (link.rel !== "stylesheet" || !asset(key || "")) link.remove();
  }
  if (snapshot) {
    // Measure final resting geometry on every resize, outside entry animations.
    const still=document.createElement("style");
    still.textContent="*,*::before,*::after{animation:none!important;transition:none!important}";
    content.append(still);
  }
  if (typeof files["entaxis.ui.css"]==="string") {
    const style=document.createElement("style");
    style.dataset.accepted="";
    style.textContent=files["entaxis.ui.css"].replace(/<\/style/ig,"<\\/style");
    content.append(style);
  }
  // Retain which anchors are controls without retaining any navigable URL.
  const links=inspecting ? Array.from(content.querySelectorAll("a"),a=>a.hasAttribute("href")) : [];
  for (const element of content.querySelectorAll("*")) {
    if (live && element.id) element.setAttribute("elementtiming","#"+element.id);
    for (const attr of element.getAttributeNames()) {
      if (live && attr === "href" && element.localName === "a") {
        const path = element.getAttribute(attr);
        if (path.startsWith("#")) {
          element.setAttribute(attr,"about:srcdoc" + path);
          continue;
        }
        const target = URL.parse(path,new URL(name,base));
        if (!target) { element.removeAttribute(attr); continue; }
        if (sandbox && target.origin===location.origin && target.pathname===location.pathname) {
          element.setAttribute("aria-current","page");
          element.setAttribute("title","Studio is already open");
        }
        const key = target.href.split(/[?#]/)[0].slice(base.length);
        if (target.href.startsWith(base) && Object.hasOwn(files,key) && key.endsWith(".html")) {
          element.dataset.page = key;
          element.setAttribute(attr,"#");
          continue;
        }
      }
      const key=attr==="src" || attr==="href" ? local(element.getAttribute(attr)) : "";
      if (styles && !live && attr==="src" && element.localName==="img" && asset(key)) {
        element.setAttribute(attr,await inline(key));
        continue;
      }
      if (live && (attr === "src" || (attr === "href" && element.localName === "link")) && asset(key)) {
        element.setAttribute(attr,base + key);
        continue;
      }
      if (/^(on|src|href|action|formaction|poster|ping|xlink|background)/i.test(attr)) element.removeAttribute(attr);
    }
  }

  if (mount.request !== request) return;
  const frame = document.createElement("iframe");
  // Geometry reads use a script-free document. Live scripts never share our origin.
  frame.setAttribute("sandbox",live ? "allow-scripts" : inspecting ? "allow-same-origin" : "");
  frame.title = (live ? "Live preview of " : "Static preview of ") + name;
  frame.referrerPolicy = "no-referrer";
  const bridge = live ? new URL("navigate.js",location.href).href : "";
  const resources = live ? `script-src ${bridge} ${snapshot?"":base} 'wasm-unsafe-eval'; worker-src blob:; font-src data:; img-src ${base} data:;` : styles ? "font-src data:; img-src data:;" : "";
  const policy = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline' ${base}; base-uri 'none'; form-action 'none'; ${resources}">`;
  const start = performance.now();
  const loaded = new Promise(resolve=>frame.addEventListener("load",()=>resolve(frame),{once:true}));
  if (!inspecting) frame.addEventListener("load", () => {
    const load = performance.now()-start;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (frame.isConnected) timing.textContent = "Preview load " + load.toFixed(1) +
        " ms · Through next frame " + (performance.now()-start).toFixed(1) + " ms";
    }));
  },{once:true});
  const navigation = live ? `<script src="${bridge}"></script>` : "";
  // Match the publisher's cascade without changing :last-child in the body.
  const sheets=Array.from(content.querySelectorAll("style"),style=>{
    style.remove();
    return style.outerHTML;
  }).join("");
  const markup = template.innerHTML.replace(/<(\/?)doc-(html|body)(?=[\s>])/gi,"<$1$2");
  const page=inspecting || typeof files["entaxis.ui.css"]==="string" ? ` data-entaxis-page="${name.replaceAll("&","&amp;").replaceAll('"',"&quot;")}"` : "";
  frame.srcdoc = "<!doctype html><html><head>" + policy + sheets + navigation + "</head><body" + page + ">" + markup + "</body></html>";
  mount.replaceChildren(frame);
  await loaded;
  if (links.length) frame.contentDocument.querySelectorAll("a").forEach((a,i)=>{
    if (links[i]) renderProjection.links.add(a);
  });
  if (inspecting) renderProjection.captions.set(frame.contentDocument,captions);
  return frame;
};
renderProjection.captions = new WeakMap();
renderProjection.links = new WeakSet();
renderProjection.assets = new Map();

// Prove a CSS disclosure or an alternate tab on the script-free measurement
// copy. Only nodes that actually appear qualify. A hidden child stays a finding.
renderProjection.alternatives = doc => {
  const inactive=new Set();
  if (!renderProjection.captions.has(doc)) return inactive;
  const shown=el=>el.getClientRects().length && el.checkVisibility({opacityProperty:true,visibilityProperty:true});
  const remember=region=>{
    for (const el of [region,...region.querySelectorAll("*")]) if (shown(el)) inactive.add(el);
  };
  for (const toggle of doc.querySelectorAll("details:not([open]):not([name]) > summary[aria-controls]")) {
    const region=doc.getElementById(toggle.getAttribute("aria-controls"));
    if (!region || toggle.parentElement.contains(region)) continue;
    if (shown(toggle) && !shown(region)) {
      const details=toggle.parentElement;
      try {
        details.open=true;
        if (shown(region)) remember(region);
      } finally { details.open=false }
    } else if (shown(region) && !toggle.parentElement.getClientRects().length) {
      inactive.add(toggle.parentElement);
      inactive.add(toggle);
    }
  }
  for (const group of doc.querySelectorAll("fieldset.kit-tabs")) {
    const selected=group.querySelector(":scope > input[type=radio]:checked");
    if (!selected) continue;
    for (const panel of group.querySelectorAll(":scope > input[type=radio]:not(:checked) + label + .kit-panel")) {
      const label=panel.previousElementSibling, radio=label.previousElementSibling;
      if (shown(panel) || !shown(label) || label.control!==radio || radio.disabled ||
          !radio.name || radio.name!==selected.name) continue;
      try {
        radio.checked=true;
        if (shown(panel)) remember(panel);
      } finally { selected.checked=true }
    }
  }
  return inactive;
};

// Keep native IDs and the portable page renderer's IDs in separate namespaces.
// In particular, adding id attributes would change fragments and the measured cascade.
globalThis.projectionSite = el => {
  if (el.id) return {id:el.id,label:"#"+el.id,selector:"#"+CSS.escape(el.id)};
  const name=el.getAttribute("data-eui-id");
  if (name) return {id:"@"+name,label:"@"+name,selector:'[data-eui-id="'+CSS.escape(name)+'"]:not([id])'};
};
globalThis.projectionSizes = [[390,844],[768,1024],[1280,800]];

// Fractional page zoom can turn a 768px iframe into a 767px viewport and
// change the media queries being tested. Snap hidden frames to device pixels.
globalThis.sizeProjection=function sizeProjection(frame,w,h) {
  frame.style.zoom=String(1/window.devicePixelRatio);
  frame.width=String(w);
  frame.height=String(h);
  const root=frame.contentDocument.documentElement;
  if (root.clientWidth!==w || root.clientHeight!==h)
    throw Error(frame.title+" measured "+root.clientWidth+" × "+root.clientHeight+
      " instead of "+w+" × "+h+". Reset browser zoom and retry.");
};
