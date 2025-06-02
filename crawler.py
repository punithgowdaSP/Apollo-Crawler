import asyncio
from playwright.async_api import async_playwright
import os
import json
import random
import csv 
from datetime import datetime
import platform


if platform.system() == "Linux":
    singleton_lock_path = "/home/punith/.config/playwright-profile/SingletonLock"
elif platform.system() == "Darwin":  # macOS
    singleton_lock_path = os.path.expanduser("~/Library/Application Support/playwright-profile/SingletonLock")
else:
    singleton_lock_path = None


if singleton_lock_path and os.path.exists(singleton_lock_path):
    os.remove(singleton_lock_path)

people = []
with open("people.csv", newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        people.append((row["Full Name"], row["Company Name"]))

async def get_text_if_exists(locator):
    if await locator.count() > 0:
        text = await locator.text_content()
        return text.strip() if text else ""
    return ""


results = [] 

if platform.system() == "Linux":
    USER_DATA_DIR = os.path.expanduser("~/.config/playwright-profile")
elif platform.system() == "Darwin":  # macOS
    USER_DATA_DIR = os.path.expanduser("~/Library/Application Support/playwright-profile")
else:
    USER_DATA_DIR = None  # or some default/fallback path


async def main():
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            USER_DATA_DIR,
            headless=False,
            args=["--start-maximized"],
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"

        )
        page = await context.new_page()
        await page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
              get: () => false
            });
        """)
        await page.goto("https://app.apollo.io/#/people")

        await page.wait_for_selector("input.zp_iw9gb")

        await page.mouse.move(random.randint(100, 500), random.randint(100, 500), steps=15)
        await page.mouse.wheel(0, random.randint(100, 300))
        await asyncio.sleep(random.uniform(1, 2))

        for name, company in people:
            search_input = await page.query_selector("input.zp_iw9gb")
            await search_input.fill("")  # Clear previous input
            await asyncio.sleep(6)  # short pause

            if not search_input:
                print("Search input not found!")
                continue

            # Clear and type
            await search_input.click()
            await page.keyboard.press('Control+A')
            await page.keyboard.press('Backspace')

            query = f"{name} , {company}"
            print(f"Searching for: {query}")
            await search_input.type(query)
            await search_input.press("Enter")

            await asyncio.sleep(2)


            # Wait for results container (if any)
            try:
                await page.wait_for_selector("div.zp_tFLCQ.tableBody", timeout=10000)
                table_body = page.locator("div.zp_tFLCQ.tableBody")
                
                # Now check if row-0 exists
                row = table_body.locator("#table-row-0")
                if await row.count() > 0:
                    print(f"Data found for {query}")

                    # person_name = await row.locator("a").inner_text()
                    # job_title_span = row.locator('div[aria-colindex="2"] span.zp_FEm_X')
                    # title = await job_title_span.text_content() or ""
                    # company_span = row.locator('div[aria-colindex="3"] span.zp_FEm_X')
                    # org = await company_span.text_content() or ""
                    # location_span = row.locator('div[aria-colindex="9"] span.zp_FEm_X')
                    # location = await location_span.text_content() or ""


                    person_name_locator = row.locator("a").first
                    person_name = await get_text_if_exists(person_name_locator)

                    job_title_span = row.locator('div[aria-colindex="2"] span.zp_FEm_X')
                    title = await get_text_if_exists(job_title_span)

                    company_span = row.locator('div[aria-colindex="3"] span.zp_FEm_X')
                    org = await get_text_if_exists(company_span)

                    location_span = row.locator('div[aria-colindex="9"] span.zp_FEm_X')
                    location = await get_text_if_exists(location_span)

                    email_container = row.locator('div[aria-colindex="4"]')
                    email=""

                    if await email_container.locator('span[class*="zp_xvo3G"]').is_visible(timeout=1000):
                        email = await email_container.locator('span[class*="zp_xvo3G"]').inner_text()

                    elif await email_container.locator('button:has(span.zp_gKxYk:has-text("Access email"))').is_visible(timeout=2000):
                        button = email_container.locator('button:has(span.zp_gKxYk:has-text("Access email"))')
                        await button.click(force=True)
                        await asyncio.sleep(7)
                        await email_container.locator('span[class*="zp_xvo3G"]').wait_for(timeout=5000)
                        email = await email_container.locator('span[class*="zp_xvo3G"]').inner_text()
                        

        # Save data
                    results.append({
                            "searched": f"{name}, {company}",
                            "name": person_name,
                            "title": title,
                            "organization": org,
                            "location": location,
                            "email":email
                                    })

                    await asyncio.sleep(6)

                  
                else:
                    print(f"No data found for {query}")
            except Exception as e:
                print(f"Error while checking results for {query}: {e}")

        print("All searches done. Press Ctrl+C to exit and close browser...")
        base_filename = f"apollo_results_{datetime.today().strftime('%Y-%m-%d')}"
        output_filename = base_filename + ".csv"
        counter = 1
        while os.path.exists(output_filename):
            output_filename = f"{base_filename}_{counter}.csv"
            counter += 1
        

        keys = ["searched", "name", "title", "organization", "location", "email"]
        with open(output_filename, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=keys)
            writer.writeheader()
            writer.writerows(results)
        
        print(f"\n✅ Results saved to {output_filename}\n")
        # At the end of main()
        print("\n✅ Final Results:\n")
        print(json.dumps(results, indent=2, ensure_ascii=False))

        # await asyncio.Event().wait()
        await context.close()
        

asyncio.run(main())
