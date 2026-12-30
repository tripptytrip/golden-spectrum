"""Check both offline diagrams against the recorded GS17 tables with Playwright."""
import csv
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open(newline="") as data:
        return list(csv.DictReader(data))


blocks = rows("correspondence.csv")
corners = rows("matchings.csv")
assert len(blocks) == 12 and len(corners) == 8
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"))
    page = browser.new_page()
    page.context.set_offline(True)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto((ROOT / "geometry-match.html").as_uri())
    for width in [320, 390, 768, 1200]:
        page.set_viewport_size({"width": width, "height": 850})
        page.locator("#gs17-one").click()
        for i in range(4):
            page.locator("#gs17-directions button").nth(i).click()
            expected = blocks[i*3:i*3+3]
            for side, prefix in [("left", "atlas"), ("right", "GS16")]:
                assert page.locator(f"#gs17-{side} text").all_text_contents() == [
                    row[f"{prefix}_{letter}"] for row in expected for letter in "abc"
                ]
            assert page.locator("#gs17-blocks span").all_text_contents() == [
                f"Block {row['atlas_block']} · {row['letter']}" for row in expected
            ]
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.locator("#gs17-one").press("ArrowRight")
        assert page.locator("#gs17-solid").is_visible()
        for row in corners:
            page.select_option("#gs17-vertex", row["corner"])
            assert page.locator("#gs17-pairs span").all_text_contents() == [
                "Tests " + row["pair_" + key].replace("-", "–") for key in ["AB", "AC", "BC"]
            ]
            assert page.locator("#gs17-cube text").all_text_contents() == [
                other["bits"] for other in corners if other["position17"] == row["position17"]
            ]
            answer = "Yes" if row["position17"] == "1" else "No"
            assert page.inner_text("#gs17-prime") == f"Prime 372,121 · {answer} · {row['frequency']} triples at this corner"
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors, errors
    browser.close()
print("All 12 lines and 8 cube corners match the recorded tables at four widths.")
