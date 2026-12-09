/// <reference lib="dom" />
import { mockApi, test } from './api.ts'
import { shot } from './shots.ts'

// A screen made to be hard to draw the same twice: many cards with round borders, shadows,
// gradients and thin icon strokes, filled in at uneven moments, so the browser redraws parts of
// what it had already drawn. The finished screen is always the same; only the order in which it
// was drawn changes. It exists only for the screenshot check (SHOTS=1).
test('draws a busy screen the same every time', async ({ page }) => {
  test.skip(process.env.SHOTS !== '1', 'Only for the screenshot check.')
  await mockApi(page)
  await page.goto('/')
  await page.evaluate(async () => {
    const host = document.createElement('div')
    host.style.cssText =
      'display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:9.5px;padding:11.3px'
    document.body.append(host)
    const icon =
      '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="12" cy="12" r="9.3"/><path d="M7.2 12.4l3.1 3.3 6.6-7.1"/></svg>'
    const filled: Promise<void>[] = []
    for (let i = 0; i < 90; i++) {
      // The card's place is fixed now; what it shows arrives later.
      const card = document.createElement('div')
      host.append(card)
      filled.push(
        new Promise((done) => {
          // Uneven on purpose: real time, not the same from run to run.
          setTimeout(() => {
            card.style.cssText = `border:1px solid hsl(${i * 4} 55% 45%);border-radius:${9 + (i % 7) * 2.5}px;padding:10.5px;background:linear-gradient(135deg,hsl(${i * 4} 70% 96%),#fff);box-shadow:0 1.5px 6px rgb(0 0 0 / .18);color:hsl(${i * 4} 60% 28%);font:500 13.5px/1.35 system-ui`
            card.innerHTML = `${icon}<div style="margin-top:6.5px">Card ${i} · rounded and shaded</div><div style="height:${18 + (i % 5) * 7.5}px;margin-top:7px;border-radius:999px;background:hsl(${i * 4} 65% 62%)"></div>`
            done()
          }, Math.random() * 250)
        }),
      )
    }
    await Promise.all(filled)
    // Two frames, so the last cards are laid out and drawn before the picture.
    await new Promise((frame) => requestAnimationFrame(() => requestAnimationFrame(frame)))
  })
  await shot(page, 'stress')
})
