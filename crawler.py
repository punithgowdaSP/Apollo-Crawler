import asyncio
from playwright.async_api import async_playwright
import os
import json
import random


people = [
    ("Vikas", "Techcanopy"),
    ("Vinay", "Techcanopy"),
]


async def get_text_if_exists(locator):
    if await locator.count() > 0:
        text = await locator.text_content()
        return text.strip() if text else ""
    return ""


results = [] 

USER_DATA_DIR = os.path.expanduser("~/.config/playwright-profile")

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


        # Save data
                    results.append({
                            "searched": f"{name}, {company}",
                            "name": person_name,
                            "title": title,
                            "organization": org,
                            "location": location
                                    })

                    await asyncio.sleep(6)

                    # Now drill down to find the anchor
                    anchor = row.locator("a")
                    if await anchor.count() > 0:
                        await anchor.first.click(force=True)
                        print("Clicked on profile link.")
                        await asyncio.sleep(5)  # Wait to load profile
                        email_container = page.locator(".zp-contact-email-envelope-container")
                        email = ""
                        #start if else
                        if await email_container.count() > 0:
                            # Email is already visible
                            anchor = email_container.locator("a")
                            if await anchor.count() > 0:
                                email = (await anchor.first.text_content() or "").strip()
                                print(f"✅ Email already visible: {email}")
                            
                        else:
                            reveal_container = page.locator(".zp_me2Pq")
                            if await reveal_container.count() > 0:
                                button = reveal_container.locator("button").nth(1)  # 2nd child (0-based)
                                if await button.count() > 0:
                                    await button.click()
                                    print("🔘 Clicked reveal email button.")
                                    await asyncio.sleep(2)  # Wait for email to become visible

                                    email_container = page.locator(".zp-contact-email-envelope-container")
                                    if await email_container.count() > 0:
                                        anchor = email_container.locator("a")
                                        if await anchor.count() > 0:
                                            email = (await anchor.first.text_content() or "").strip()
                                            print(f"📩 Email after reveal: {email}")
                                        else:
                                            print("❌ Email anchor not found after clicking.")
                                    else:
                                        print("❌ Email container not found after clicking.")
                                else:
                                    print("❌ Reveal button not found inside .zp_me2Pq")
                            else:
                                print("❌ Reveal container (.zp_me2Pq) not found")


                        #end if else

                        await page.go_back()    # Return to search page
                        await asyncio.sleep(2)
                    else:
                        print("Anchor not found inside the row.")
                else:
                    print(f"No data found for {query}")
            except Exception as e:
                print(f"Error while checking results for {query}: {e}")

        print("All searches done. Press Ctrl+C to exit and close browser...")
        # At the end of main()
        print("\n✅ Final Results:\n")
        print(json.dumps(results, indent=2, ensure_ascii=False))

        await asyncio.Event().wait()
        

asyncio.run(main())
