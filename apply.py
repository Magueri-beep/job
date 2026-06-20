"""
apply.py
-----------
المسؤول على تعمير استمارة التقديم ورفع الـ CV.
القاعدة الأساسية ديال هاد الملف: ما كيدوزش Submit النهائي بشكل تلقائي أبداً.
كيوقف ويسول التأكيد منك قبل أي إرسال نهائي.
"""

import logging

from config import CV_PATH

logger = logging.getLogger("job_assistant.apply")


def fill_application(page, cover_letter):
    """
    نعمرو الحقول المتاحة فـ استمارة التقديم (CV، Cover Letter...).

    ملاحظة مهمة: كل موقع/شركة عندو استمارة مختلفة (بعض الحقول كاينة، أخرين لا).
    هاد الكود هو 'template' أساسي، خاصك تبدلو على حسب الحقول الحقيقية
    لي كاينة فالصفحة لي قدامك (استعمل Inspect Element باش تعرف الـ selectors).
    """
    try:
        # رفع CV إذا كان فالصفحة input ديال نوع file
        file_input = page.query_selector('input[type="file"]')
        if file_input:
            file_input.set_input_files(CV_PATH)
            logger.info("تم رفع CV فالاستمارة")
        else:
            logger.warning("ما لقيتش حقل لرفع CV فهاد الصفحة")

        # تعمير Cover Letter إذا كان فالصفحة textarea مخصص لذلك
        cover_letter_field = page.query_selector('textarea[name="coverletter"]')
        if cover_letter_field:
            cover_letter_field.fill(cover_letter)
            logger.info("تم تعمير Cover Letter فالاستمارة")
        else:
            logger.warning("ما لقيتش حقل ديال Cover Letter فهاد الصفحة")

        logger.info("الاستمارة جاهزة - البرنامج توقف قبل Submit النهائي")
        print("\n📝 الاستمارة تعمرت بالمعطيات المتاحة.")
        print("⚠️  ما غاديش نضغطو Submit بشكل تلقائي.")
        print("تحقق من الاستمارة فالمتصفح، وإذا كل شي مزيان، دوز Submit بيدك.")

    except Exception as e:
        logger.error(f"خطأ فـ تعمير الاستمارة: {e}")
        raise
