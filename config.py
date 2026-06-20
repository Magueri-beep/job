"""
config.py
-----------
هاد الملف فيه كل الإعدادات والثوابت ديال المشروع فبلاصة واحدة.
إذا بغيتي تبدل شي حاجة (الكلمة المفتاحية، المكان، نسبة التطابق...) بدلها من هنا فقط.
"""

import os

# ============ معطيات البحث ============
SEARCH_KEYWORD = "Software Developer"
SEARCH_LOCATION = "Remote"

# ============ Indeed ============
INDEED_URL = "https://www.indeed.com"
INDEED_URL ="https://mail.google.com/mail/u/0/#inbox/FMfcgzQgMVZKFVzQZmHqGWTXWcNfcNnH"

# ============ نسبة التطابق الأدنى باش نقدمو على الوظيفة ============
MIN_MATCH_SCORE = 70  # %  -> تحت هاد النسبة كنعملو Skip

# ============ مسارات الملفات (نسبية لمكان المشروع) ============
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CV_PATH = os.path.join(BASE_DIR, "cv.pdf")
APPLIED_JOBS_CSV = os.path.join(BASE_DIR, "applied_jobs.csv")
LOG_FILE = os.path.join(BASE_DIR, "job_assistant.log")

# ============ إعدادات Playwright ============
HEADLESS = False     # خاصو يبقى False باش تشوف المتصفح وتسجل الدخول بيدك
SLOW_MO = 150         # تأخير صغير (بالميلي ثانية) بين كل حركة فالمتصفح
NAV_TIMEOUT = 30000   # 30 ثانية كحد أقصى لتحميل أي صفحة

# ============ إعدادات الـ retry (عند فشل أي عملية) ============
MAX_RETRIES = 3
RETRY_DELAY = 2  # ثواني بين كل محاولة
