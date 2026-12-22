// A menu and the views its links choose (records/console-design.md D183): the synthetic parts of
// writers/fixtures/jsx/hub, served by the test's own server (server.mjs) from tests/golden/hub-page,
// which the cargo test holds the writer's output to byte for byte. The menu closes when the person
// clicks outside it and when a link in it is chosen, whose view shows then, and stays open while they
// click elsewhere in it. It does so by what its control says: the test takes the kit's look away and
// the menu closes the same.
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
})

for (const look of ["the kit's look", "no look of the kit"]) {
  test(`a click outside a menu or on its link closes it, with ${look}`, async ({page, api}) => {
    await page.goto(new URL("hub.html", api.url).href)
    const menu = page.locator("details.ui-menu")
    await expect(menu).toHaveCount(1)
    if (look !== "the kit's look") await menu.evaluate(el => el.classList.remove("kit-menu"))
    const label = menu.locator("summary")
    await label.click()
    await expect(menu).toHaveJSProperty("open", true)
    await menu.locator(".ui-disclosure-body").click({position: {x: 1, y: 1}})
    await expect(menu).toHaveJSProperty("open", true)
    await page.getByRole("heading", {name: "Parts", exact: true}).click()
    await expect(menu).toHaveJSProperty("open", false)
    await label.click()
    await menu.getByRole("link", {name: "Tank", exact: true}).click()
    await expect(menu).toHaveJSProperty("open", false)
    const target = new URL(page.url()).hash.slice(1)
    const views = page.locator(".kit-view")
    await expect(views.filter({visible: true})).toHaveCount(1)
    await expect(page.locator(`[id="${target}"]`)).toBeVisible()
  })
}
