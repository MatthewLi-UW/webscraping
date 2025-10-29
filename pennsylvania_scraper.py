from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import os

def scrape_pennsylvania():
    url = "https://www.puc.pa.gov/search/document-search/?DocketNumber=&ReferenceDocketNumber=&eFilingConfirmationNumber=&CaseType=&PublicMeetingFromDate=&PublicMeetingToDate=&DocumentReceivedFromDate=&DocumentReceivedToDate=&DocumentServedFromDate=&DocumentServedToDate=&DocumentTitle=&DocumentType=&UtilityCode=&UtilityName=&UtilityType=2842707&ufprt=B31C3664AEDA3EA43C1B73036FA1AB93A779E733DB4A1C285376674325CF19A50C06B7A3B6F90212FC49D5C19E3CA57BC07B7A7FF7F49A806D9655CC0D07A66B5235CD168887D335BB72DBE67AA88249FBD7A91EFA0B1E82DB281E5A55B89DA9FD72EA4FD6032F9059794FE43D27575BA378E2EAE2D223C3B549961AF9B9435F14E4FA38FB8D7A00B3F1186DFFC77355F676B7536D2524A16BDE2B91FFA7F8C8CAFCDF19C0F69B6FC40B32A9526E624F858653BB80CE762DF10DE6734FD3CF60#search-results"
    
    download_dir = os.path.join(os.getcwd(), "pennsylvania_downloads")
    os.makedirs(download_dir, exist_ok=True)
    
    chrome_options = webdriver.ChromeOptions()
    prefs = {
        "download.default_directory": download_dir,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "plugins.always_open_pdf_externally": True,
        "profile.default_content_setting_values.automatic_downloads": 1
    }
    chrome_options.add_experimental_option("prefs", prefs)
    chrome_options.add_argument("--disable-popup-blocking")
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        print("opening site...")
        driver.get(url)
        time.sleep(8)
        
        # scroll page
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)
        driver.execute_script("window.scrollTo(0, 500);")
        time.sleep(2)
        
        # find download links
        print("finding documents...")
        download_links = driver.find_elements(By.XPATH, 
            "//a[contains(text(), 'View Document') or contains(@href, '.pdf')]")
        
        # download 2 files
        downloads_count = 0
        attempted_hrefs = set()
        
        while downloads_count < 2:
            if downloads_count > 0:
                download_links = driver.find_elements(By.XPATH, 
                    "//a[contains(text(), 'View Document') or contains(@href, '.pdf')]")
            
            found_link = False
            for link in download_links:
                if downloads_count >= 2:
                    break
                
                try:
                    href = link.get_attribute('href')
                    
                    if not href or href in attempted_hrefs:
                        continue
                    
                    if 'javascript' in href.lower() or '#' == href.strip()[-1:] or 'puc.pa.gov/search' in href:
                        continue
                    
                    attempted_hrefs.add(href)
                    
                    driver.execute_script("arguments[0].scrollIntoView(true);", link)
                    time.sleep(1)
                    driver.execute_script("arguments[0].click();", link)
                    downloads_count += 1
                    found_link = True
                    print(f"downloaded {downloads_count}/2")
                    time.sleep(5)
                    break
                except:
                    continue
            
            if not found_link:
                break
        
        print(f"\ncompleted {downloads_count} downloads")
        print(f"saved to: {download_dir}")
        time.sleep(10)
        
    except Exception as e:
        print(f"error: {e}")
        
    finally:
        driver.quit()
        print("done!")

if __name__ == "__main__":
    scrape_pennsylvania()
