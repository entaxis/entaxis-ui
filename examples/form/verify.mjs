// Real HTTP and browser fixture. The issuer exists only for this process.
import assert from "node:assert/strict";
import { generateKeyPairSync, sign } from "node:crypto";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { createInterface } from "node:readline";

const { chromium } = createRequire(import.meta.url)("playwright");
const [realize, out] = process.argv.slice(2);
const { publicKey, privateKey } = generateKeyPairSync("ed25519");
const given = out + "/verify.json";
await writeFile(given, JSON.stringify({ params: { key: publicKey.export({format:"jwk"}) } }));
function token(sub) {
  const part = value => Buffer.from(JSON.stringify(value)).toString("base64url");
  const iat = Math.floor(Date.now() / 1000);
  const claims = { sub, iss: "https://profiles.invalid", aud: "entaxis-ui-form", iat, exp: iat + 180 };
  const message = part({alg:"EdDSA",typ:"JWT"}) + "." + part(claims);
  return "Bearer " + message + "." + sign(null, Buffer.from(message), privateKey).toString("base64url");
}

const service = spawn(realize, [
  "-w","examples/form/entaxis-ui-form.spec","--closure","entaxis-ui-form","serve",
  "--system","entaxis-ui-form/ProfileForm","--port","0","--workers","4","--given",given,
  "--files",out + "/form",
], {stdio:["ignore","ignore","pipe"]});
const stopped = once(service, "exit");
const messages = createInterface({input:service.stderr});
let browser;
try {
  const origin = await new Promise((resolve,reject) => {
    service.once("error", reject);
    service.once("exit", () => reject(new Error("Host exited before serving")));
    messages.on("line", line => {
      const match = line.match(/serving entaxis-ui-form\/ProfileForm on (http:\/\/127\.0\.0\.1:\d+)/);
      if (match) resolve(match[1]);
      else console.error(line);
    });
  });
  const api = (path, sub, data) => fetch(origin + path, {
    headers: { ...(sub ? {authorization:token(sub)} : {}), "content-type":"application/json" },
    method: data ? "POST":"GET", body: data && JSON.stringify(data),
  });
  assert.equal((await api("/profile")).status, 401);
  assert.deepEqual(await (await api("/profile","guest")).json(), {
    value:"", revision:0, enabled:false, message:"Sign in as the profile owner."
  });
  assert.equal((await api("/profile","guest",{value:"Lee",revision:0})).status,403);
  browser = await chromium.launch();
  const page = await browser.newPage();
  page.setDefaultTimeout(5000);
  const issues = [];
  page.on("pageerror", e => issues.push(e.message));
  await page.route("**/*", route => {
    const url = new URL(route.request().url());
    if (url.origin !== origin) { issues.push("unexpected origin"); return route.abort(); }
    if (url.pathname !== "/profile") return route.continue();
    if (route.request().method() === "POST") {
      assert.deepEqual(Object.keys(route.request().postDataJSON()).sort(), ["revision","value"]);
    }
    return route.continue({headers:{...route.request().headers(), authorization:token("owner")}});
  });
  await page.goto(origin+"/index.html");
  const input = page.getByLabel("Handle",{exact:true});
  async function expect(message, value, enabled) {
    await page.getByText(message,{exact:true}).waitFor();
    assert.equal(await input.inputValue(), value);
    assert.equal(await input.isEnabled(), enabled);
  }
  async function save(value) {
    await input.fill(value);
    await page.getByRole("button",{name:"Submit"}).click();
  }
  await expect("Edit your handle.","Ada",true);
  await save("Bad format");
  await expect("Check the format of your handle.","Ada",true);
  await save("Mira");
  await expect("Waiting for the directory.","Ada",false);
  assert.equal((await api("/decision","owner",{revision:1,accepted:true})).status,403);
  assert.equal((await api("/decision","directory",{revision:0,accepted:true})).status,409);
  assert.equal((await api("/decision","directory",{revision:1,accepted:true})).status,200);
  await page.getByRole("button",{name:"Refresh"}).click();
  await expect("Edit your handle.","Mira",true);
  assert.equal((await api("/profile","owner",{revision:2,value:"Lee"})).status,202);
  assert.equal((await api("/decision","directory",{revision:3,accepted:false})).status,200);
  await save("Lena");
  await expect("The profile changed. Review the current value.","Mira",true);
  // A page restored from the navigation cache must re-read the session.
  await page.evaluate(() => window.dispatchEvent(new Event("pagehide")));
  assert.equal(await input.inputValue(),"");
  assert.equal(await input.isEnabled(),false);
  await page.route("**/profile", route => route.continue({
    headers:{...route.request().headers(), authorization:token("guest")},
  }));
  await page.evaluate(() => window.dispatchEvent(new Event("pageshow")));
  await expect("Sign in as the profile owner.","",false);
  assert.deepEqual(issues,[]);
  console.log("Form passed in Chromium with signed HTTP requests, validation, conflicts and directory decisions");
} finally {
  await browser?.close();
  service.kill();
  await stopped;
}
