from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from pymongo import MongoClient
from dotenv import load_dotenv
import os
import sys
import time

load_dotenv()
sys.stdout.reconfigure(encoding='utf-8')

# ── MongoDB ───────────────────────────────────────────────────────────────────
client = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017/"))
db = client["questionsDatabase"]

# ── Chapters to scrape ────────────────────────────────────────────────────────
# Format: (exam, subject, chapter_name_for_db, chapter_index_url)
# These are the chapter LIST pages — the scraper will find the first question
# link automatically by clicking the first question on the page.
CHAPTERS = [
    # NEET Chemistry
    ("NEET", "Chemistry", "Some_Basic_Concepts_of_Chemistry",
     "https://questions.examside.com/past-years/medical/neet/chemistry/some-basic-concepts-of-chemistry"),
    ("NEET", "Chemistry", "Electrochemistry",
     "https://questions.examside.com/past-years/medical/neet/chemistry/electrochemistry"),
    ("NEET", "Chemistry", "Chemical_Kinetics",
     "https://questions.examside.com/past-years/medical/neet/chemistry/chemical-kinetics"),
    ("NEET", "Chemistry", "Solutions",
     "https://questions.examside.com/past-years/medical/neet/chemistry/solutions"),
    ("NEET", "Chemistry", "Thermodynamics",
     "https://questions.examside.com/past-years/medical/neet/chemistry/thermodynamics"),
    ("NEET", "Chemistry", "Chemical_Equilibrium",
     "https://questions.examside.com/past-years/medical/neet/chemistry/chemical-equilibrium"),
    ("NEET", "Chemistry", "Structure_of_Atom",
     "https://questions.examside.com/past-years/medical/neet/chemistry/structure-of-atom"),

    # NEET Physics
    ("NEET", "Physics", "Laws_of_Motion",
     "https://questions.examside.com/past-years/medical/neet/physics/laws-of-motion"),
    ("NEET", "Physics", "Work_Energy_and_Power",
     "https://questions.examside.com/past-years/medical/neet/physics/work-energy-and-power"),
    ("NEET", "Physics", "Gravitation",
     "https://questions.examside.com/past-years/medical/neet/physics/gravitation"),
    ("NEET", "Physics", "Electrostatics",
     "https://questions.examside.com/past-years/medical/neet/physics/electrostatics"),
    ("NEET", "Physics", "Current_Electricity",
     "https://questions.examside.com/past-years/medical/neet/physics/current-electricity"),
    ("NEET", "Physics", "Heat_and_Thermodynamics",
     "https://questions.examside.com/past-years/medical/neet/physics/heat-and-thermodynamics"),

    # NEET Biology (correct path is /neet/biology/ — not /botany/ or /zoology/)
    ("NEET", "Biology", "Plant_Kingdom",
     "https://questions.examside.com/past-years/medical/neet/biology/plant-kingdom"),
    ("NEET", "Biology", "Photosynthesis_in_Higher_Plants",
     "https://questions.examside.com/past-years/medical/neet/biology/photosynthesis-in-higher-plants"),
    ("NEET", "Biology", "Biological_Classification",
     "https://questions.examside.com/past-years/medical/neet/biology/biological-classification"),
    ("NEET", "Biology", "Digestion_and_Absorption",
     "https://questions.examside.com/past-years/medical/neet/biology/digestion-and-absorption"),
    ("NEET", "Biology", "Breathing_and_Exchange_of_Gases",
     "https://questions.examside.com/past-years/medical/neet/biology/breathing-and-exchange-of-gases"),
    ("NEET", "Biology", "Human_Reproduction",
     "https://questions.examside.com/past-years/medical/neet/biology/human-reproduction"),
    ("NEET", "Biology", "Principles_of_Inheritance_and_Variation",
     "https://questions.examside.com/past-years/medical/neet/biology/principles-of-inheritance-and-variation"),
    ("NEET", "Biology", "Morphology_of_Flowering_Plants",
     "https://questions.examside.com/past-years/medical/neet/biology/morphology-of-flowering-plants"),
    # ── JEE Main Physics ─────────────────────────────────────────────────────
    ("JEE", "Physics", "Laws_of_Motion",
     "https://questions.examside.com/past-years/jee/jee-main/physics/laws-of-motion"),
    ("JEE", "Physics", "Work_Power_and_Energy",
     "https://questions.examside.com/past-years/jee/jee-main/physics/work-power-and-energy"),
    ("JEE", "Physics", "Gravitation",
     "https://questions.examside.com/past-years/jee/jee-main/physics/gravitation"),
    ("JEE", "Physics", "Electrostatics",
     "https://questions.examside.com/past-years/jee/jee-main/physics/electrostatics"),
    ("JEE", "Physics", "Current_Electricity",
     "https://questions.examside.com/past-years/jee/jee-main/physics/current-electricity"),
    ("JEE", "Physics", "Heat_and_Thermodynamics",
     "https://questions.examside.com/past-years/jee/jee-main/physics/heat-and-thermodynamics"),
    ("JEE", "Physics", "Simple_Harmonic_Motion",
     "https://questions.examside.com/past-years/jee/jee-main/physics/simple-harmonic-motion"),
    ("JEE", "Physics", "Rotational_Motion",
     "https://questions.examside.com/past-years/jee/jee-main/physics/rotational-motion"),
    ("JEE", "Physics", "Waves",
     "https://questions.examside.com/past-years/jee/jee-main/physics/waves"),
    ("JEE", "Physics", "Electromagnetic_Induction",
     "https://questions.examside.com/past-years/jee/jee-main/physics/electromagnetic-induction"),
    ("JEE", "Physics", "Wave_Optics",
     "https://questions.examside.com/past-years/jee/jee-main/physics/wave-optics"),
    ("JEE", "Physics", "Atoms_and_Nuclei",
     "https://questions.examside.com/past-years/jee/jee-main/physics/atoms-and-nuclei"),
    ("JEE", "Physics", "Semiconductor",
     "https://questions.examside.com/past-years/jee/jee-main/physics/semiconductor"),

    # ── JEE Main Chemistry ───────────────────────────────────────────────────
    ("JEE", "Chemistry", "Some_Basic_Concepts_of_Chemistry",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/some-basic-concepts-of-chemistry"),
    ("JEE", "Chemistry", "Structure_of_Atom",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/structure-of-atom"),
    ("JEE", "Chemistry", "Chemical_Equilibrium",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/chemical-equilibrium"),
    ("JEE", "Chemistry", "Electrochemistry",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/electrochemistry"),
    ("JEE", "Chemistry", "Chemical_Kinetics_and_Nuclear_Chemistry",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/chemical-kinetics-and-nuclear-chemistry"),
    ("JEE", "Chemistry", "Solutions",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/solutions"),
    ("JEE", "Chemistry", "Thermodynamics",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/thermodynamics"),
    ("JEE", "Chemistry", "Chemical_Bonding_and_Molecular_Structure",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/chemical-bonding-and-molecular-structure"),
    ("JEE", "Chemistry", "p_Block_Elements",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/p-block-elements"),
    ("JEE", "Chemistry", "Coordination_Compounds",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/coordination-compounds"),
    ("JEE", "Chemistry", "Aldehydes_Ketones_and_Carboxylic_Acids",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/aldehydes-ketones-and-carboxylic-acids"),
    ("JEE", "Chemistry", "Polymers",
     "https://questions.examside.com/past-years/jee/jee-main/chemistry/polymers"),

    # ── JEE Main Mathematics ─────────────────────────────────────────────────
    ("JEE", "Mathematics", "Limits_Continuity_and_Differentiability",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/limits-continuity-and-differentiability"),
    ("JEE", "Mathematics", "Matrices_and_Determinants",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/matrices-and-determinants"),
    ("JEE", "Mathematics", "Probability",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/probability"),
    ("JEE", "Mathematics", "Integral_Calculus",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/integral-calculus"),
    ("JEE", "Mathematics", "Differential_Equations",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/differential-equations"),
    ("JEE", "Mathematics", "Complex_Numbers",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/complex-numbers"),
    ("JEE", "Mathematics", "Sequences_and_Series",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/sequences-and-series"),
    ("JEE", "Mathematics", "Vector_Algebra",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/vector-algebra"),
    ("JEE", "Mathematics", "Three_Dimensional_Geometry",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/three-dimensional-geometry"),
    ("JEE", "Mathematics", "Permutations_and_Combinations",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/permutations-and-combinations"),
    ("JEE", "Mathematics", "Binomial_Theorem",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/binomial-theorem"),
    ("JEE", "Mathematics", "Trigonometry",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/trigonometry"),
    ("JEE", "Mathematics", "Coordinate_Geometry",
     "https://questions.examside.com/past-years/jee/jee-main/mathematics/coordinate-geometry"),
]

PAGES_PER_CHAPTER = 15   # 4 questions/page × 15 pages = ~60 questions max
WAIT = 4                  # seconds to wait after page actions

# ── CSS selectors (4 question slots per page) ─────────────────────────────────
QUESTION_SEL = [
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(3) > div.flex.flex-col.gap-2.max-md\:card.max-md\:pt-3 > div.question.xl\:text-lg.px-4.py-2\.5",
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(4) > div.flex.flex-col.gap-2.max-md\:card.max-md\:pt-3 > div.question.xl\:text-lg.px-4.py-2\.5",
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(6) > div.flex.flex-col.gap-2.max-md\:card.max-md\:pt-3 > div.question.xl\:text-lg.px-4.py-2\.5",
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(7) > div.flex.flex-col.gap-2.max-md\:card.max-md\:pt-3 > div.question.xl\:text-lg.px-4.py-2\.5",
]
ANSWER_SEL = [
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(3) > div.flex.flex-col.gap-2.max-md\:card.max-md\:py-2 > div",
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(4) > div.flex.flex-col.gap-2.max-md\:card.max-md\:py-2 > div",
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(6) > div.flex.flex-col.gap-2.max-md\:card.max-md\:py-2 > div",
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(7) > div.flex.flex-col.gap-2.max-md\:card.max-md\:py-2 > div",
]
OPTIONS_SEL = [
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(3) > div.options.md\:px-4.flex.flex-col.gap-2.lg\:gap-4",
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(4) > div.options.md\:px-4.flex.flex-col.gap-2.lg\:gap-4",
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(6) > div.options.md\:px-4.flex.flex-col.gap-2.lg\:gap-4",
    r"body > div:nth-child(1) > div.app > main > div > div > div.main-container.flex.flex-wrap.gap-2.lg\:gap-4 > div.flex-grow.flex.flex-col.gap-2.lg\:gap-4 > div:nth-child(7) > div.options.md\:px-4.flex.flex-col.gap-2.lg\:gap-4",
]

# ── Navigate chapter index → get first question URL ───────────────────────────
def get_first_question_url(driver, chapter_index_url):
    """
    Loads the chapter index page, waits for questions to render,
    then returns the href of the first question link found.
    """
    print(f"  Loading chapter index: {chapter_index_url}")
    driver.get(chapter_index_url)

    # Wait up to 15s for any <a> tag containing '/question/' to appear
    try:
        WebDriverWait(driver, 15).until(
            lambda d: any(
                "/question/" in (a.get_attribute("href") or "")
                for a in d.find_elements(By.TAG_NAME, "a")
            )
        )
    except Exception:
        pass

    time.sleep(2)  # small extra buffer after condition met

    # Collect ALL hrefs for debugging
    all_links = driver.find_elements(By.TAG_NAME, "a")
    all_hrefs = [a.get_attribute("href") or "" for a in all_links]

    # Print a sample so we can see what's on the page
    question_hrefs = [h for h in all_hrefs if "/question/" in h]
    if question_hrefs:
        print(f"  Found {len(question_hrefs)} question links. First: {question_hrefs[0]}")
        return question_hrefs[0]

    # Nothing found — print all non-empty hrefs for diagnosis
    non_empty = [h for h in all_hrefs if h and "examside.com" in h][:10]
    print(f"  No question links found. Sample of links on page:")
    for h in non_empty:
        print(f"    {h}")

    # Last resort: try scrolling and waiting more
    driver.execute_script("window.scrollTo(0, 500);")
    time.sleep(3)
    all_links = driver.find_elements(By.TAG_NAME, "a")
    for a in all_links:
        href = a.get_attribute("href") or ""
        if "/question/" in href:
            print(f"  Found after scroll: {href}")
            return href

    print(f"  ✗ Could not find any question link on {chapter_index_url}")
    return None


# ── Scrape all questions on current question-viewer page ──────────────────────
def scrape_page(driver):
    # Reveal answers — click ALL "Check Answer" buttons on the page (one per question)
    try:
        btns = driver.find_elements(By.CSS_SELECTOR, "button[aria-label='Check Answer Button']")
        for btn in btns:
            try:
                driver.execute_script("arguments[0].click();", btn)
                time.sleep(1)
            except Exception:
                pass
        time.sleep(1)  # wait for all answers to render
    except Exception:
        pass

    page_data = []
    for idx in range(4):
        q = {
            "question": None,
            "option 1": None, "option 2": None,
            "option 3": None, "option 4": None,
            "answer": None, "correct_option": None,
        }

        # Question
        try:
            el = driver.find_element(By.CSS_SELECTOR, QUESTION_SEL[idx])
            html = el.get_attribute('outerHTML').replace('"', "'").replace("\n", "")
            if '<img>' in html:
                continue
            q["question"] = html
        except Exception:
            continue

        # Options
        try:
            container = driver.find_element(By.CSS_SELECTOR, OPTIONS_SEL[idx])
            options = container.find_elements(By.CSS_SELECTOR, r"div.grow.question.xl\:text-lg")
            if len(options) != 4:
                continue
            has_image = False
            for i, opt in enumerate(options):
                opt_html = opt.get_attribute('outerHTML').replace('"', "'").replace("\n", "")
                if '<img>' in opt_html:
                    has_image = True
                    break
                q[f"option {i + 1}"] = opt_html
                # Check green color — correct option highlighted in green after answer reveal
                color = opt.value_of_css_property("color")
                # Accept any greenish color (site uses rgb(34,197,94) but may vary slightly)
                if "34, 197, 94" in color or "0, 214" in color or "0, 255" in color:
                    q["correct_option"] = str(i + 1)
            if has_image:
                continue
        except Exception:
            continue

        # Answer / explanation
        try:
            ans_el = driver.find_element(By.CSS_SELECTOR, ANSWER_SEL[idx])
            ans_html = ans_el.get_attribute('outerHTML').replace('"', "'").replace("\n", "")
            if '<img>' in ans_html:
                continue
            q["answer"] = ans_html
        except Exception:
            pass

        if q["question"] and q["option 1"]:
            page_data.append(q)

    return page_data


# ── Click NEXT, return False if no more pages ─────────────────────────────────
def go_to_next_page(driver):
    try:
        nxt = driver.find_element(By.LINK_TEXT, "NEXT")
        driver.execute_script("arguments[0].click();", nxt)
        time.sleep(WAIT)
        return True
    except Exception:
        return False


# ── Scrape one chapter ────────────────────────────────────────────────────────
def scrape_chapter(driver, exam, subject, chapter, chapter_index_url):
    collection_name = f"{exam}_{subject}_{chapter}"

    existing = db[collection_name].count_documents({})
    if existing > 0:
        print(f"  ⏭  Skipping {collection_name} — already has {existing} questions")
        return 0

    print(f"\n{'='*60}")
    print(f"  Scraping: {collection_name}")
    print(f"{'='*60}")

    # Step 1: get first question URL from chapter index page
    first_url = get_first_question_url(driver, chapter_index_url)
    if not first_url:
        print(f"  ✗ Cannot find starting URL for {collection_name}")
        return 0

    # Step 2: navigate to first question and start scraping
    driver.get(first_url)
    time.sleep(WAIT)

    all_data = []
    for page_num in range(1, PAGES_PER_CHAPTER + 1):
        page_questions = scrape_page(driver)
        all_data.extend(page_questions)
        print(f"  Page {page_num:>2}: {len(page_questions)} questions  |  total: {len(all_data)}")

        if not go_to_next_page(driver):
            print(f"  No more pages after page {page_num}.")
            break

    if all_data:
        db[collection_name].insert_many(all_data)
        print(f"  ✓ Saved {len(all_data)} questions → {collection_name}")
    else:
        print(f"  ✗ No questions scraped for {collection_name}")

    return len(all_data)


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    options = webdriver.ChromeOptions()
    # Uncomment to run without a browser window:
    # options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1400,900")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    total_saved = 0
    failed = []

    try:
        for exam, subject, chapter, url in CHAPTERS:
            try:
                saved = scrape_chapter(driver, exam, subject, chapter, url)
                total_saved += saved
            except Exception as e:
                print(f"  ✗ Error on {exam}_{subject}_{chapter}: {e}")
                failed.append(f"{exam}_{subject}_{chapter}")
    finally:
        driver.quit()
        client.close()

    print(f"\n{'='*60}")
    print(f"  DONE — total questions saved: {total_saved}")
    if failed:
        print(f"  Failed chapters:")
        for f in failed:
            print(f"    - {f}")
    print(f"{'='*60}")