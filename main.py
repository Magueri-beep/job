"""
main.py
-----------
نقطة انطلاق المشروع. هاد الملف كيدير الـ workflow الكامل:
1. يفتح المتصفح ويفتح Indeed
2. يستنى تسجيل الدخول اليدوي
3. يبحث بالكلمة المفتاحية والمكان
4. لكل وظيفة: يجيب المعطيات، يحسب match score
5. إذا التطابق مزيان، يعرض ليك المعطيات + Cover Letter ويسولك (y/n)
6. إذا قلتي y، يعمر الاستمارة ويوقف قبل Submit النهائي
7. يسجل كل شي فـ applied_jobs.csv
"""

import logging

from config import SEARCH_KEYWORD, SEARCH_LOCATION, MIN_MATCH_SCORE, LOG_FILE
from browser import JobBrowser
from matcher import calculate_match_score, generate_cover_letter
from apply import fill_application
from storage import save_job

# ============ إعداد logging ============
# كل شي غادي يتسجل فـ ملف job_assistant.log وفـ الـ terminal بزوج
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("job_assistant.main")


def main():
    browser = JobBrowser()
    try:
        browser.start()
        browser.open_indeed()
        browser.wait_for_manual_login()
        browser.search_jobs(SEARCH_KEYWORD, SEARCH_LOCATION)

        cards = browser.get_job_cards()
        logger.info(f"تم العثور على {len(cards)} وظيفة فالصفحة")

        for card in cards:
            job = browser.extract_job_data(card)
            if not job or not job["link"]:
                logger.warning("تخصرنا وظيفة بلا رابط صحيح")
                continue

            description = browser.get_job_description(job["link"])
            score = calculate_match_score(description)

            print(f"\n--- {job['title']} | {job['company']} | Match: {score}% ---")

            # إذا التطابق ضعيف، خصرها بلا ما نسولو حتى حاجة
            if score < MIN_MATCH_SCORE:
                logger.info(f"Skip: {job['title']} (score={score}%)")
                save_job(job["title"], job["company"], score, job["link"], "skipped")
                continue

            cover_letter = generate_cover_letter(job["title"], job["company"])

            # نعرضو المعطيات قبل أي قرار
            print(f"Job Title: {job['title']}")
            print(f"Company: {job['company']}")
            print(f"Match Score: {score}%")
            print(f"Cover Letter:\n{cover_letter}")

            answer = input("\nApply? (y/n): ").strip().lower()

            if answer == "y":
                job_page = browser.browser.new_page()
                job_page.goto(job["link"])
                fill_application(job_page, cover_letter)
                # نوقفو حتى تأكد المستخدم بيدو
                input("\n✅ دوز Enter ملي تأكد التقديم بيدك من المتصفح...")
                save_job(job["title"], job["company"], score, job["link"], "applied")
            else:
                logger.info(f"المستخدم رفض التقديم لـ {job['title']}")
                save_job(job["title"], job["company"], score, job["link"], "rejected_by_user")

    except Exception as e:
        logger.error(f"خطأ عام فـ main: {e}")
    finally:
        browser.close()


if __name__ == "__main__":
    main()
