// Parse in an inert template. The offline inspector only shows static HTML.
// A live project may also use assets in the development server's public folder.
globalThis.renderProjection = async function renderProjection(mount, files, name, timing, live = false) {
  const request = mount.request = {};
  const inspecting = !live && timing === null;
  const styles = live || inspecting || location.protocol==="http:";
  const base = styles ? new URL("app/",location.href).href : "";
  const asset = key => styles && /^[a-zA-Z0-9_][a-zA-Z0-9_./-]*$/.test(key) && !key.includes("..");
  const inline=async path=>{
    const response=await fetch(base+path);
    if (!response.ok) return "";
    const reader=new FileReader();
    const encoded=new Promise(resolve=>{reader.onloadend=()=>resolve(reader.result);});
    reader.readAsDataURL(await response.blob());
    return encoded;
  };
  const template = document.createElement("template");
  // A fragment parser would otherwise discard the document's theme and language.
  template.innerHTML = files[name].replace(/<(\/?)(html|body)(?=[\s>])/gi,"<$1doc-$2");
  const content = template.content;
  // Only inspection needs the captions discarded by the sanitizer. Keep them
  // with the ephemeral projection, never in the markup of an executable frame.
  const captions=[];
  if (inspecting) {
    for (const node of content.querySelectorAll("title,svg desc,svg text,svg[aria-label]")) {
      if (node.closest("[hidden]")) continue;
      captions.push(node.localName==="svg"?node.getAttribute("aria-label"):node.textContent);
    }
  }
  content.querySelectorAll("title,meta,base,iframe,object,embed,svg,template,noscript").forEach(el => el.remove());
  for (const script of content.querySelectorAll("script")) {
    if (!live || !asset(script.getAttribute("src") || "")) script.remove();
  }
  for (const link of content.querySelectorAll("link")) {
    const key = link.getAttribute("href");
    let css = Object.hasOwn(files,key) ? files[key] : null;
    if (styles && link.rel === "stylesheet" && !css && asset(key || "")) {
      // The opaque frame cannot request a font with the parent's origin.
      const sheet = await fetch(base+key);
      if (sheet.ok) css = await sheet.text();
    }
    if (link.rel === "stylesheet" && typeof css === "string") {
      if (styles) for (const [url,path] of css.matchAll(/url\(["']?([\w./-]+\.woff2?)["']?\)/gi)) {
        if (!asset(path)) continue;
        const encoded=await inline(path);
        if (encoded) css=css.replaceAll(url,"url(" + encoded + ")");
      }
      const style = document.createElement("style");
      style.textContent = css.replace(/<\/style/ig,"<\\/style");
      link.replaceWith(style);
    } else if (link.rel !== "stylesheet" || !asset(key || "")) link.remove();
  }
  if (typeof files["entaxis.ui.css"]==="string") {
    const style=document.createElement("style");
    style.dataset.accepted="";
    style.textContent=files["entaxis.ui.css"].replace(/<\/style/ig,"<\\/style");
    content.append(style);
  }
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
        const key = target.href.split(/[?#]/)[0].slice(base.length);
        if (target.href.startsWith(base) && Object.hasOwn(files,key) && key.endsWith(".html")) {
          element.dataset.page = key;
          element.setAttribute(attr,"#");
          continue;
        }
      }
      if (styles && !live && attr==="src" && element.localName==="img" && asset(element.getAttribute(attr))) {
        element.setAttribute(attr,await inline(element.getAttribute(attr)));
        continue;
      }
      if (live && (attr === "src" || (attr === "href" && element.localName === "link")) && asset(element.getAttribute(attr))) {
        element.setAttribute(attr,base + element.getAttribute(attr));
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
  const resources = live ? `script-src ${bridge} ${base} 'wasm-unsafe-eval'; worker-src blob:; font-src data:; img-src ${base} data:;` : styles ? "font-src data:; img-src data:;" : "";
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
  if (captions.length) renderProjection.captions.set(frame.contentDocument,captions);
  return frame;
};
renderProjection.captions = new WeakMap();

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
