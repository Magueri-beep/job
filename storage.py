"""
storage.py
-----------
المسؤول الوحيد على القراءة والكتابة فـ ملف applied_jobs.csv
هاد الملف كيحتفظ بتاريخ كل وظيفة تعالجنا معها: قدمنا عليها، خصرناها (skip)، أو رفضناها بيدينا.
"""

import csv
import os
import logging
from datetime import datetime

from config import APPLIED_JOBS_CSV

logger = logging.getLogger("job_assistant.storage")

FIELDNAMES = ["date", "title", "company", "match_score", "link", "status"]


def init_csv():
    """إذا ملف CSV ماكاينش، نخلقوه ونزيدو الـ header"""
    if not os.path.exists(APPLIED_JOBS_CSV):
        with open(APPLIED_JOBS_CSV, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()
        logger.info(f"تم إنشاء ملف جديد: {APPLIED_JOBS_CSV}")


def save_job(title, company, match_score, link, status):
    """
    نزيدو سطر جديد فـ CSV.
    status ممكن تكون: 'applied' / 'skipped' / 'rejected_by_user'
    """
    init_csv()
    try:
        with open(APPLIED_JOBS_CSV, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writerow({
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "title": title,
                "company": company,
                "match_score": match_score,
                "link": link,
                "status": status,
            })
        logger.info(f"تم التسجيل فـ CSV: {title} -> {status}")
    except Exception as e:
        # نسجلو الخطأ ولكن ما نوقفوش البرنامج كامل بسبب CSV
        logger.error(f"خطأ فـ التسجيل فـ CSV: {e}")
