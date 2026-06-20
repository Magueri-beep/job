"""
browser.py
-----------
كل اللي مرتبط بـ Playwright هنا: فتح المتصفح، فتح Indeed، البحث، وجمع معطيات الوظائف.

ملاحظة مهمة جداً:
Indeed كيبدل التصميم (HTML selectors) ديالو من وقت لوقت، وعندو حماية ضد البوتات.
الـ selectors هنا homme starting point - يمكن تحتاج تبدلها على حسب الصفحة لي قدامك
(تقدر تستعمل Inspect Element فالمتصفح باش تشوف الـ selectors الصحيحة).
"""

import logging
import time

from playwright.sync_api import sync_playwright

from config import INDEED_URL, HEADLESS, SLOW_MO, NAV_TIMEOUT, MAX_RETRIES, RETRY_DELAY

logger = logging.getLogger("job_assistant.browser")


def retry(func):
    """
    Decorator بسيط للـ retry: إذا الفنكسيون طاحت بخطأ، نعاودو نحاولو
    MAX_RETRIES مرات قبل ما نرفعو الخطأ بشكل نهائي.
    """
    def wrapper(*args, **kwargs):
        last_error = None
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_error = e
                logger.warning(f"المحاولة {attempt}/{MAX_RETRIES} فشلت فـ {func.__name__}: {e}")
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY)
        logger.error(f"فشل {func.__name__} نهائياً بعد {MAX_RETRIES} محاولات")
        raise last_error
    return wrapper


class JobBrowser:
    """كلاس كيغلف كل التعامل مع المتصفح"""

    def __init__(self):
        self.playwright = None
        self.browser = None
        self.page = None

    def start(self):
        """نبداو Playwright ونفتحو المتصفح (Chromium)"""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=HEADLESS, slow_mo=SLOW_MO)
        self.page = self.browser.new_page()
        self.page.set_default_navigation_timeout(NAV_TIMEOUT)
        logger.info("تم تشغيل المتصفح بنجاح")

    def open_indeed(self):
        """نفتحو الصفحة الرئيسية ديال Indeed"""
        self.page.goto(INDEED_URL)
        logger.info("تم فتح Indeed")

    def wait_for_manual_login(self):
        """
        كنوقفو هنا باش المستخدم يسجل الدخول بيدو فالمتصفح.
        البرنامج كيبقى واقف حتى تدوز Enter فالـ terminal، باش نتأكدو
        أنك سجلتي الدخول قبل ما نكملو.
        """
        print("\n🔐 سجل الدخول يدوياً دابا فالمتصفح.")
        print("ملي تسالا، رجع لهنا ودوز Enter باش نكملو...")
        input()
        logger.info("المستخدم أكد تسجيل الدخول")

    @retry
    def search_jobs(self, keyword, location):
        """نبحثو بالكلمة المفتاحية والمكان"""
        self.page.fill('input[name="q"]', keyword)
        self.page.fill('input[name="l"]', location)
        self.page.keyboard.press("Enter")
        self.page.wait_for_load_state("networkidle")
        logger.info(f"تم البحث: keyword='{keyword}' location='{location}'")

    @retry
    def get_job_cards(self):
        """نرجعو لائحة الـ elements ديال الوظائف فالصفحة الحالية"""
        self.page.wait_for_selector('div.job_seen_beacon', timeout=NAV_TIMEOUT)
        return self.page.query_selector_all('div.job_seen_beacon')

    def extract_job_data(self, card):
        """نستخرجو العنوان، الشركة، والرابط من كل card"""
        try:
            title_el = card.query_selector('h2.jobTitle a')
            company_el = card.query_selector('span[data-testid="company-name"]')

            title = title_el.inner_text().strip() if title_el else "N/A"
            company = company_el.inner_text().strip() if company_el else "N/A"
            link = title_el.get_attribute("href") if title_el else None

            if link and link.startswith("/"):
                link = INDEED_URL + link

            return {"title": title, "company": company, "link": link}
        except Exception as e:
            logger.error(f"خطأ فـ استخراج معطيات الوظيفة: {e}")
            return None

    @retry
    def get_job_description(self, link):
        """نفتحو صفحة الوظيفة فـ tab جديد ونجيبو الوصف الكامل ديالها"""
        job_page = self.browser.new_page()
        try:
            job_page.goto(link)
            job_page.wait_for_selector('#jobDescriptionText', timeout=NAV_TIMEOUT)
            description = job_page.inner_text('#jobDescriptionText')
            return description
        finally:
            job_page.close()

    def close(self):
        """نسدو المتصفح ونوقفو Playwright"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        logger.info("تم إغلاق المتصفح")
