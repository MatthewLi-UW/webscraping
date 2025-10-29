from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
import time
import os

def scrape_nova_scotia():
    url = "https://uarb.novascotia.ca/fmi/webd/UARB15"
    download_dir = os.path.join(os.getcwd(), "nova_scotia_downloads")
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
    driver.maximize_window()
    
    try:
        print("opening site...")
        driver.get(url)
        time.sleep(5)
        
        # type "electricity" in type field
        print("typing electricity...")
        body = driver.find_element(By.TAG_NAME, "body")
        body.click()
        time.sleep(5)
        
        actions = ActionChains(driver)
        for i in range(5):
            actions.send_keys(Keys.TAB)
            actions.perform()
            time.sleep(1)
            actions = ActionChains(driver)
        
        time.sleep(1)
        actions.send_keys("Electricity")
        actions.perform()
        time.sleep(2)
        
        # click search button
        print("clicking search...")
        time.sleep(3)
        search_elements = driver.find_elements(By.XPATH, 
            "//button[contains(@class, 'fm-widget')]//span[contains(@class, 'fm-text-character') and text()='Search']")
        
        first_search_button = search_elements[0].find_element(By.XPATH, "..")
        driver.execute_script("arguments[0].scrollIntoView();", first_search_button)
        time.sleep(2)
        
        actions = ActionChains(driver)
        actions.move_to_element(first_search_button).click().perform()
        time.sleep(20)
        
        # click m00002 matter
        print("clicking m00002...")
        time.sleep(5)
        elements_with_m00002 = driver.find_elements(By.XPATH, "//*[contains(text(), 'M00002')]")
        
        first_m00002 = elements_with_m00002[0]
        if first_m00002.tag_name != 'a':
            try:
                matter_link = first_m00002.find_element(By.XPATH, "./ancestor::a")
            except:
                matter_link = first_m00002
        else:
            matter_link = first_m00002
        
        driver.execute_script("arguments[0].scrollIntoView();", matter_link)
        time.sleep(2)
        matter_link.click()
        time.sleep(8)
        
        # download 2 files
        print("downloading files...")
        downloads_count = 0
        tabs_to_try = ["Exhibits", "Documents", "Decisions", "Orders"]
        
        for tab_name in tabs_to_try:
            if downloads_count >= 2:
                break
            
            try:
                print(f"trying {tab_name}...")
                time.sleep(2)
                
                # find and click tab
                tab_elements = driver.find_elements(By.XPATH, f"//*[contains(text(), '{tab_name}')]")
                tab = tab_elements[0]
                if tab.tag_name not in ['a', 'button']:
                    try:
                        tab = tab.find_element(By.XPATH, "./ancestor::a | ./ancestor::button")
                    except:
                        pass
                
                driver.execute_script("arguments[0].scrollIntoView();", tab)
                time.sleep(1)
                tab.click()
                time.sleep(4)
                
                # find download buttons
                download_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'GO GET IT')]")
                
                for i, elem in enumerate(download_elements):
                    if downloads_count >= 2:
                        break
                    
                    try:
                        # get clickable element
                        download_btn = elem
                        if elem.tag_name not in ['a', 'button']:
                            try:
                                download_btn = elem.find_element(By.XPATH, "./ancestor::a | ./ancestor::button")
                            except:
                                pass
                        
                        # click go get it
                        driver.execute_script("arguments[0].scrollIntoView(true);", download_btn)
                        time.sleep(1)
                        download_btn.click()
                        time.sleep(3)
                        
                        # click ok
                        ok_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'OK')]")
                        ok_btn = ok_elements[0]
                        if ok_btn.tag_name not in ['a', 'button']:
                            try:
                                ok_btn = ok_btn.find_element(By.XPATH, "./ancestor::a | ./ancestor::button")
                            except:
                                pass
                        ok_btn.click()
                        time.sleep(2)
                        
                        # click pdf file
                        pdf_elements = driver.find_elements(By.XPATH, "//*[contains(text(), '.pdf')]")
                        pdf_elem = pdf_elements[0]
                        if pdf_elem.tag_name != 'a':
                            try:
                                pdf_elem = pdf_elem.find_element(By.XPATH, "./ancestor::a")
                            except:
                                pass
                        
                        driver.execute_script("arguments[0].scrollIntoView(true);", pdf_elem)
                        time.sleep(1)
                        pdf_elem.click()
                        time.sleep(3)
                        
                        # click close
                        close_elements = driver.find_elements(By.XPATH, "//*[text()='Close']")
                        for close_elem in close_elements:
                            if close_elem.is_displayed():
                                close_btn = close_elem
                                if close_btn.tag_name not in ['a', 'button']:
                                    try:
                                        close_btn = close_btn.find_element(By.XPATH, "./ancestor::a | ./ancestor::button")
                                    except:
                                        pass
                                
                                driver.execute_script("arguments[0].scrollIntoView();", close_btn)
                                time.sleep(1)
                                actions = ActionChains(driver)
                                actions.move_to_element(close_btn).click().perform()
                                time.sleep(2)
                                break
                        
                        downloads_count += 1
                        print(f"downloaded {downloads_count}/2")
                        
                    except Exception as e:
                        print(f"error: {str(e)[:50]}")
                        continue
                        
            except Exception as e:
                continue
        
        print(f"\ncompleted {downloads_count} downloads")
        print(f"saved to: {download_dir}")
        time.sleep(10)
        
    except Exception as e:
        print(f"error: {e}")
        
    finally:
        driver.quit()
        print("done!")

if __name__ == "__main__":
    scrape_nova_scotia()
