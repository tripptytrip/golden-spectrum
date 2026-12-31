// Run with Node.js and the Playwright package. Set CHROME to override Chromium.
"use strict";
const { chromium } = require("playwright");
const { pathToFileURL } = require("node:url");
const path = require("node:path");
const assert = require("node:assert/strict");

const orders = [];
for (let n = 2345; n <= 5432; n++) {
  if ([...String(n)].sort().join("") === "2345") orders.push(String(n));
}
const ids = orders.map((_, i) => i);
const winners = row => row.flatMap((v, j) => v === Math.max(...row) ? [j + 1] : []);
const shared = (rows, seen) => seen.map(i => winners(rows[i])).reduce((a, b) => a.filter(r => b.includes(r)));
const costs = seen => orders.map((s, i) => {
  if (seen.includes(i)) return 0;
  if (seen.some(j => orders[j].slice(0, 2) === s.slice(0, 2))) return 2;
  return seen.some(j => orders[j][0] === s[0]) ? 3 : 4;
});
const total = (price, tests) => tests.reduce((sum, i) => sum + price[i], 0);
const widths = [1280, 931, 801, 761, 760, 741, 740, 516, 515, 470, 390, 355, 320];

async function runPage(browser, file, run) {
  const page = await browser.newPage({offline: true, viewport: {width:1280, height:820}});
  page.setDefaultTimeout(6000);
  const url = pathToFileURL(path.join(__dirname, file)).href;
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  page.on("request", req => { if (req.url() !== url) errors.push(req.url()); });
  page.on("dialog", async d => { errors.push(d.message()); await d.dismiss(); });
  try {
    await page.goto(url);
    const $ = id => page.locator("#" + id);
    const data = JSON.parse(await $("example").textContent());
    assert.deepEqual(data.orders, orders);
    const check = async (id, v) => assert.equal(await $(id).textContent(), String(v), id);
    const fit = async () => {
      const overflow = await page.evaluate(() => Array.from(document.querySelectorAll(
        "html,body,.bar,.mast,.board,.scene,section,.metrics,.gauge,button,table,th,td,header,aside,.goal"
      )).filter(el => el.clientWidth && el.scrollWidth > el.clientWidth + 2)
        .map(el => [el.id || el.tagName, el.clientWidth, el.scrollWidth]));
      assert.deepEqual(overflow, [], "Overflow at " + page.viewportSize().width + "px " + JSON.stringify(overflow));
    };
    await run({page, $, data, check, fit});
    assert.deepEqual(errors, []);
  } finally {
    await page.close();
  }
}

async function matched({page, $, data, check, fit}) {
  const labels = r => r.length === 0 ? "None" : r.length === 1 ? "Route " + r[0] : "Routes " + r.join(", ");
  let count = 0;
  assert.equal(data.games.length, 2);
  for (const [k, g] of data.games.entries()) {
    const tab = $(k ? "sixteen" : "ten");
    await tab.click();
    assert.equal(await tab.getAttribute("aria-pressed"), "true");
    const hidden = ids.filter(i => !g.same.includes(i));
    const price = costs(g.same);
    assert.deepEqual(g.prices, price);
    assert.deepEqual(g.same, ids.filter(i => g.a[i].every((score, j) => score === g.b[i][j])));
    assert(shared(g.a, ids).length > 0);
    assert.equal(shared(g.b, ids).length, 0);
    const proofs = hidden.flatMap(i => [[i], ...hidden.filter(j => i !== j).map(j => [i, j])])
      .filter(t => !shared(g.b, g.same.concat(t)).length);
    assert.equal(Math.min(...proofs.map(t => total(price, t))), g.prove);
    assert.equal(Math.min(...hidden.map(i => price[i])), g.separate);
    assert.deepEqual(g.path.map(i => orders[i]), k ? ["2534", "5234"] : ["2345", "3542", "5432"]);
    const matrix = async (id, indices) => {
      const got = await $(id).locator("tr").evaluateAll(rows => rows.map(tr => [
        Number(tr.dataset.idx), ...[...tr.querySelectorAll("td")].map(td => [
          [...td.querySelectorAll("span")].map(el => Number([...el.childNodes].find(n => n.nodeType === Node.TEXT_NODE).textContent)),
          [...td.querySelectorAll("span")].flatMap((el, i) => el.classList.contains("win") ? [i + 1] : [])
        ])
      ]));
      assert.deepEqual(got, indices.map(i => [i, [g.a[i], winners(g.a[i])], [g.b[i], winners(g.b[i])]]));
    };
    const verify = async tests => {
      const seen = g.same.concat(tests);
      const conflict = tests.findIndex((_, j) => !shared(g.b, g.same.concat(tests.slice(0, j + 1))).length);
      await check("leftOpen", labels(shared(g.a, seen)));
      await check("rightOpen", labels(shared(g.b, seen)));
      await check("count", seen.length + " / 24");
      await check("spent", total(price, tests));
      await check("d1", tests.length ? "At " + price[tests[0]] + " units" : "Open");
      await check("d2", conflict >= 0 ? "At " + total(price, tests.slice(0, conflict + 1)) + " units" : "Open");
      await matrix("paid", tests.slice().reverse());
      assert.equal(await page.locator("#grid button:enabled").count(), 24 - seen.length);
      assert.equal(await $("answers").isVisible(), false);
    };
    await matrix("first", g.same);
    await verify([]);
    for (const i of hidden) {
      await $("q" + i).click();
      await verify([i]);
      await $("reset").click();
      count++;
    }
    for (const tests of [g.best, hidden]) {
      for (const i of tests) await $("q" + i).click();
      await verify(tests);
      if (tests === g.best) await check("d2", "At " + g.prove + " units");
      await $("reset").click();
    }
    await $("starting").evaluate(el => el.open = true);
    await $("notes").evaluate(el => el.open = true);
    for (const width of widths) {
      await page.setViewportSize({width, height: 760});
      await $("reset").click();
      await fit();
      await $("run").focus();
      await page.keyboard.press("Space");
      for (const [j, i] of g.path.entries()) {
        await check("run", "Test " + orders[i] + " · " + price[i] + " units");
        await page.keyboard.press("Enter");
        assert(await $("q" + i).isDisabled());
        if (width === 1280) await verify(g.path.slice(0, j + 1));
      }
      await check("d2", k ? "At 7 units" : "At 11 units");
      await $("reveal").click();
      await fit();
      assert((await $("short").textContent()).includes(g.separate + " units"));
      assert((await $("proof").textContent()).includes(g.prove + " units"));
      assert((await $("replay").textContent()).includes(total(price, g.path) + " units"));
      await $("reveal").click();
    }
  }
  assert.equal(count, 22);
  console.log("Matched games passed · 22 first choices · both pairs, paths and minimum costs");
}

async function missing({page, $, data, check, fit}) {
  const {seen, rows, risk, trace, oracle} = data;
  const price = costs(seen);
  assert.deepEqual(price, data.price);
  const hidden = ids.filter(i => !seen.includes(i));
  const first = shared(rows, seen);
  const overturn = hidden.filter(i => !shared(rows, [...seen, i]).length);
  const minimum = Math.min(...overturn.map(i => price[i]));
  assert.deepEqual(first, [3]);
  assert.deepEqual(trace, [3]);
  assert.equal(orders[3], "2453");
  assert.equal(minimum, 3);
  assert.equal(total(price, oracle), minimum);
  assert.deepEqual(shared(rows, seen.concat(hidden.filter(i => price[i] < minimum))), first);
  const verify = async (tests = [], alt = false) => {
    const observed = seen.concat(tests);
    const conflict = !alt && !shared(rows, observed).length;
    const finished = conflict || observed.length === 24;
    const score = i => alt && !seen.includes(i) ? rows[seen[0]] : rows[i];
    await check("score", risk.toFixed(3));
    await check("count", observed.length + " / 24");
    await check("spent", total(price, tests));
    await check("phase", conflict ? "Conflict proved" : finished ? "Agreement proved" : "Provisional agreement");
    if (!conflict) await check("decision", finished ? "Route 3 is best everywhere" : "Route 3 is best so far");
    const visible = await page.locator("tbody tr").evaluateAll(rows => rows.map(row => [
      Number(row.dataset.index), [...row.querySelectorAll("td")].map(td => Number(td.textContent)),
      [...row.querySelectorAll("td")].flatMap((td,i) => td.classList.contains("win") ? [i + 1] : [])
    ]));
    assert.deepEqual(visible, seen.concat(tests.slice().reverse()).map(i => [i, score(i), winners(score(i))]));
    const grid = await page.locator("#grid button").evaluateAll(bs =>
      bs.map(b => [b.querySelector("b").textContent, b.querySelector("small").textContent, b.disabled]));
    assert.deepEqual(grid, orders.map((s, i) => [s, seen.includes(i) ? "Initial" :
      tests.includes(i) ? "Paid " + price[i] : finished ? "Unseen" : price[i] + " units", finished || observed.includes(i)]));
    assert.equal(await $("outcome").isVisible(), finished);
    if (conflict) assert((await $("compare").textContent()).includes("cheapest proof costs " + minimum + " units."));
  };
  await verify();
  for (const i of hidden) {
    await $("cell" + i).click();
    await verify([i]);
    if (!overturn.includes(i)) await check("step", "Restart replay");
    await $("reset").click();
  }
  await $("cell" + hidden[0]).click();
  await $("step").click();
  await verify();
  for (const width of widths) {
    await page.setViewportSize({width, height: 760});
    await $("reset").click();
    await verify();
    await fit();
    if (width <= 740) await $("jump").click();
    await $("step").focus();
    await page.keyboard.press("Space");
    await verify();
    await check("step", "Test 2453 · 3 units");
    assert.equal(await page.locator(".cell.next b").textContent(), "2453");
    await fit();
    await page.keyboard.press("Enter");
    await verify(trace);
    await fit();
    assert(await $("change").evaluate(el => el === document.activeElement));
    await $("change").click();
    await verify([], true);
    await fit();
    await $("cell3").click();
    await verify([3], true);
    await $("step").click();
    await verify([3, ...hidden.filter(i => i !== 3)], true);
    await $("notes").evaluate(el => el.open = true);
    await fit();
    await $("change").click();
  }
  await $("alternative").click();
  await $("step").click();
  await verify(hidden, true);
  await $("reset").click();
  await verify([], true);
  await $("original").click();
  await verify();
  console.log("Missing order passed · 20 first choices · both completions, path and minimum cost");
}

(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.env.CHROME || undefined});
  try {
    await runPage(browser, "matched-games.html", matched);
    await runPage(browser, "missing-order.html", missing);
    console.log("Offline interaction and keyboard checks passed at " + widths.length + " widths");
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
