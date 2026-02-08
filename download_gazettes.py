import os
import time
import re
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# --- CONFIGURATION ---
START_YEAR = 1839
END_YEAR = 1904
BASE_URL = "http://www.austlii.edu.au/au/other/sa_gazette/"
DOWNLOAD_DIR = "/Volumes/Ultra Touch/Florian Project/gazettes"

if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

# Setup Chrome
options = webdriver.ChromeOptions()
# options.add_argument("--headless") # Run in background
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

def extract_issue_number(text):
    """
    Tries to find the issue number in strings like:
    'No 74, 20 June 1839, 1' -> '74'
    'No. 12, 5 March 1840'   -> '12'
    """
    # Look for 'No' or 'No.' followed by a space and digits
    match = re.search(r"No\.?\s*(\d+)", text)
    if match:
        return match.group(1)
    return None

try:
    for year in range(START_YEAR, END_YEAR + 1):
        year_url = f"{BASE_URL}{year}/"
        print(f"\n--- Processing Year: {year} ---")
        driver.get(year_url)
        time.sleep(2) # Load time
        
        # Find all links ending in .pdf
        all_links = driver.find_elements(By.TAG_NAME, "a")
        
        pdf_links = []
        for link in all_links:
            href = link.get_attribute("href")
            text = link.text
            if href and href.endswith(".pdf"):
                pdf_links.append((href, text))
        
        print(f"Found {len(pdf_links)} PDFs for {year}")

        for index, (pdf_url, text) in enumerate(pdf_links):
            # 1. Determine the issue number for the filename
            issue_no = extract_issue_number(text)
            if not issue_no:
                # Fallback: if we can't find 'No 74', use the sequence number (e.g., 01, 02)
                issue_no = str(index + 1).zfill(2)
            else:
                issue_no = issue_no.zfill(2)

            filename = f"SA_Gazette_{year}_{issue_no}.pdf"
            filepath = os.path.join(DOWNLOAD_DIR, filename)

            # 2. Skip if already downloaded
            if os.path.exists(filepath):
                continue

            # 3. Download the file
            print(f"Downloading: {filename}")
            try:
                response = requests.get(pdf_url, stream=True, timeout=30)
                if response.status_code == 200:
                    with open(filepath, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                
                # BE POLITE: Wait 1-2 seconds between files
                time.sleep(1.5)
            except Exception as e:
                print(f"   Error downloading {pdf_url}: {e}")

finally:
    driver.quit()
    print("\nAll tasks finished.")