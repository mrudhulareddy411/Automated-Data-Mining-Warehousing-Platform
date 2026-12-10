import os
import time
from playwright.sync_api import sync_playwright

SCREENSHOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'static', 'screenshots'))
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

BASE_URL = "http://127.0.0.1:5000"

PAGES = [
    ("01_overview.png", f"{BASE_URL}/"),
    ("02_upload.png", f"{BASE_URL}/upload"),
    ("03_profiling.png", f"{BASE_URL}/profiling"),
    ("04_etl.png", f"{BASE_URL}/etl"),
    ("05_warehouse.png", f"{BASE_URL}/warehouse"),
    ("06_olap_rollup.png", f"{BASE_URL}/olap?op=rollup&level=month"),
    ("07_olap_drilldown.png", f"{BASE_URL}/olap?op=drilldown&dd_year=2024&dd_quarter=1"),
    ("08_olap_slice.png", f"{BASE_URL}/olap?op=slice&slice_dim=category"),
    ("09_olap_dice.png", f"{BASE_URL}/olap?op=dice&dice_cat=Technology&dice_reg=West"),
    ("10_olap_pivot.png", f"{BASE_URL}/olap?op=pivot&p_row=category&p_col=region&p_measure=sales_amount"),
    ("11_mining_hub.png", f"{BASE_URL}/mining"),
    ("12_clustering.png", f"{BASE_URL}/mining/clustering"),
    ("13_classification.png", f"{BASE_URL}/mining/classification"),
    ("14_association_rules.png", f"{BASE_URL}/mining/association"),
    ("15_dashboard.png", f"{BASE_URL}/dashboard"),
    ("16_reports.png", f"{BASE_URL}/reports")
]

def capture_all():
    print(f"[*] Starting Playwright screenshot capture to: {SCREENSHOT_DIR}")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1400, 'height': 900})
        page = context.new_page()

        # Step 0: Ensure demo data is loaded first so all pages have rich content
        print("[*] Ensuring dataset & warehouse are loaded...")
        page.goto(f"{BASE_URL}/upload")
        page.click("button:has-text('Load Pre-packaged')")
        page.wait_for_timeout(2000)

        # Also trigger clustering & classification models so their visual reports render
        print("[*] Running clustering for screenshot...")
        page.goto(f"{BASE_URL}/mining/clustering")
        page.click("button:has-text('Execute Clustering')")
        page.wait_for_timeout(2000)

        print("[*] Running classification for screenshot...")
        page.goto(f"{BASE_URL}/mining/classification")
        page.click("button:has-text('Train & Evaluate Models')")
        page.wait_for_timeout(2000)

        print("[*] Running association rules for screenshot...")
        page.goto(f"{BASE_URL}/mining/association")
        page.fill("input[name='min_support']", "0.05")
        page.click("button:has-text('Mine Association Rules')")
        page.wait_for_timeout(2000)

        # Now capture each page
        for filename, url in PAGES:
            target_path = os.path.join(SCREENSHOT_DIR, filename)
            print(f"[*] Capturing: {url} -> {filename}")
            page.goto(url)
            page.wait_for_timeout(1000)
            page.screenshot(path=target_path, full_page=True)
            print(f"[OK] Saved {target_path} ({os.path.getsize(target_path)} bytes)")

        browser.close()
    print("[SUCCESS] All screenshots successfully generated!")

if __name__ == '__main__':
    capture_all()
