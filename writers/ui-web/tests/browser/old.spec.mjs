// A page of the old catalog on this line (records/old-page-reader.md, `task writers:old`): the page
// of gaps of the example consumer-views, whose component files the reader took, beside the page that
// the old line wrote of the same record. Both have the same texts, links and landmarks in the same
// order. Two elements of the old page have no kind: the picture of the brand, which has no text and
// whose alternative text is not compared, and `br`, in whose place two texts stand below each other.
import {expect, test} from "playwright/test"

const ROOT = new URL("../../../../build/", import.meta.url)
const OLD = new URL("catalog/specs/examples/consumer-views/site/gaps.html", ROOT)
const NEW = new URL("writers/old/gaps/out/ui-web/gaps.html", ROOT)

/** What a page says: its title, its text, its links with the text or the element that each leads to
    and its landmarks with their names. White space is no text: the old line wrote none between two
    blocks. */
const said = async (page, url) => {
  await page.goto(url.href)
  return page.evaluate(() => {
    const plain = text => text.replace(/\s+/g, "")
    const roles = {ASIDE: "complementary", FOOTER: "contentinfo", HEADER: "banner", MAIN: "main", NAV: "navigation"}
    const landmark = e => e?.getAttribute("role") ?? roles[e?.tagName]
    const target = to => (to.startsWith("#") ? landmark(document.getElementById(to.slice(1))) ?? to : to)
    const inSection = e => ["HEADER", "FOOTER"].includes(e.tagName) && e.closest("article, aside, main, nav, section")
    const all = [...document.body.querySelectorAll("aside, footer, header, main, nav, [role]")]
    return {
      title: document.title,
      texts: plain([...document.body.childNodes].filter(e => e.tagName !== "SCRIPT").map(e => e.textContent).join("")),
      links: [...document.links].map(a => [plain(a.textContent), target(a.getAttribute("href"))]),
      landmarks: all.filter(e => Object.values(roles).includes(landmark(e)) && !inSection(e)).map(e => [landmark(e), e.getAttribute("aria-label")]),
    }
  })
}

test("the page of gaps of the old catalog says the same on this line", async ({page}) => {
  const old = await said(page, OLD)
  expect(old.links.length).toBeGreaterThan(6)
  expect(old.landmarks.map(([role]) => role)).toEqual(["banner", "navigation", "main", "contentinfo", "navigation"])
  expect(await said(page, NEW)).toEqual(old)
})

/** Where the page stands when an address with the fragment `id` opens it: the text from the target of
    the browser on, and whether that target is in view. */
const opened = async (page, url, id) => {
  await page.goto(`${url.href}#${id}`)
  return page.evaluate(() => {
    const target = document.querySelector(":target")
    if (!target) return null
    const rest = document.createRange()
    rest.setStart(target, 0)
    rest.setEndAfter(document.body.lastChild)
    // A window scrolls by whole pixels, and an element stands at a part of one.
    const top = Math.round(target.getBoundingClientRect().top)
    return {
      text: rest.toString().replace(/\s+/g, "").slice(0, 80),
      inView: target.getClientRects().length > 0 && top >= 0 && top < innerHeight,
    }
  })
}

test("a link from outside to a place of the old page finds it on this line", async ({page}) => {
  await page.goto(OLD.href)
  const ids = await page.evaluate(() => [...document.querySelectorAll("[id]")].map(e => e.id))
  expect(ids).toContain("g-share-expiry")
  const places = async url => {
    const all = {}
    for (const id of ids) all[id] = await opened(page, url, id)
    return all
  }
  const old = await places(OLD)
  for (const place of Object.values(old)) expect(place).toMatchObject({inView: true})
  expect(await places(NEW)).toEqual(old)
})
