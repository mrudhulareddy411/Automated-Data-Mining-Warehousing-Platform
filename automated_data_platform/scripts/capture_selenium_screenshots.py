import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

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
    ("11_mining_workbench.png", f"{BASE_URL}/mining"),
    ("12_clustering_results.png", f"{BASE_URL}/mining/clustering"),
    ("13_classification_results.png", f"{BASE_URL}/mining/classification"),
    ("14_association_rules.png", f"{BASE_URL}/mining/association"),
    ("15_analytics_dashboard.png", f"{BASE_URL}/dashboard"),
    ("16_reports_and_downloads.png", f"{BASE_URL}/reports")
]

def capture_all():
    print(f"[*] Pre-seeding models over HTTP to: {BASE_URL}...")
    s = requests.Session()
    # 1. Load sample dataset
    r1 = s.post(f"{BASE_URL}/upload/sample")
    print(f"[*] Sample load status: {r1.status_code}")

    # 2. Run clustering with Sales, Profit, Quantity
    r2 = s.post(f"{BASE_URL}/mining/clustering/run", data={'n_clusters': '3', 'features': ['Sales', 'Profit', 'Quantity']})
    print(f"[*] Clustering status: {r2.status_code}")

    # 3. Run classification with Category target
    r3 = s.post(f"{BASE_URL}/mining/classification/run", data={'target_col': 'Category', 'test_size': '0.25'})
    print(f"[*] Classification status: {r3.status_code}")

    # 4. Run association rule mining
    r4 = s.post(f"{BASE_URL}/mining/association/run", data={'min_support': '0.05', 'min_confidence': '0.1', 'min_lift': '0.8'})
    print(f"[*] Association rules status: {r4.status_code}")

    print(f"[*] Initializing Chrome headless browser...")
    opts = Options()
    opts.add_argument('--headless')
    opts.add_argument('--window-size=1440,1080')
    opts.add_argument('--disable-gpu')
    opts.add_argument('--no-sandbox')
    
    driver = webdriver.Chrome(options=opts)
    
    try:
        for filename, url in PAGES:
            target_path = os.path.join(SCREENSHOT_DIR, filename)
            driver.get(url)
            time.sleep(1.2)  # allow Plotly charts to animate and render
            driver.save_screenshot(target_path)
            size_kb = round(os.path.getsize(target_path) / 1024, 1)
            print(f"[OK] Captured {filename} ({size_kb} KB)")
    finally:
        driver.quit()
        
    print(f"[SUCCESS] All {len(PAGES)} screenshots captured at: {SCREENSHOT_DIR}")

if __name__ == '__main__':
    capture_all()
