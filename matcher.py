"""
matcher.py
-----------
هاد الملف عندو جوج مهام:
1. قراءة الـ CV (PDF) واستخراج النص منه.
2. حساب نسبة التطابق بين الوصف ديال الوظيفة والـ CV (TF-IDF + Cosine Similarity).
3. خلق Cover Letter بسيط (template) كيدخل فيه عنوان الوظيفة والشركة.

ملاحظة: التقنية المستعملة هنا (TF-IDF) بسيطة وسريعة، كتقارن الكلمات المهمة
فالنص. ماشي AI متقدم، ولكن كافية باش تعطيك تقدير مقبول للتطابق.
"""

import logging
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from pypdf import PdfReader

from config import CV_PATH

logger = logging.getLogger("job_assistant.matcher")

# كنخزنو نص الـ CV هنا باش ما نقراوهش من جديد كل مرة (cache)
_cv_text_cache = None


def extract_cv_text():
    """نقراو ملف CV (PDF) ونرجعو النص ديالو كـ string"""
    global _cv_text_cache
    if _cv_text_cache is not None:
        return _cv_text_cache

    try:
        reader = PdfReader(CV_PATH)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        _cv_text_cache = text
        logger.info("تم قراءة CV بنجاح")
        return text
    except Exception as e:
        logger.error(f"ما قدرنا نقراو CV من {CV_PATH}: {e}")
        return ""


def _clean_text(text):
    """تنضيف بسيط: نحيدو الرموز ونحولو لـ lowercase باش المقارنة تكون أدق"""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def calculate_match_score(job_description):
    """
    نحسبو نسبة التشابه بين الـ CV والوصف ديال الوظيفة.
    نرجعو رقم بين 0 و 100.
    """
    cv_text = extract_cv_text()
    if not cv_text or not job_description:
        return 0.0

    texts = [_clean_text(cv_text), _clean_text(job_description)]

    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        tfidf_matrix = vectorizer.fit_transform(texts)
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return round(similarity * 100, 1)
    except Exception as e:
        logger.error(f"خطأ فـ حساب match score: {e}")
        return 0.0


def generate_cover_letter(job_title, company):
    """
    خلق Cover Letter بسيط على شكل template.
    تقدر تبدل النص كيفما بغيتي، أو تربطو مع أي API ديال AI إذا بغيتي
    Cover Letter أكثر تخصيص.
    """
    cv_text = extract_cv_text()
    summary = cv_text.strip().replace("\n", " ")[:200]  # ملخص بسيط من أول 200 حرف

    letter = f"""Dear Hiring Manager,

I am excited to apply for the {job_title} position at {company}.
Based on my background and experience ({summary}...),
I believe I would be a strong fit for this role.

I would welcome the opportunity to discuss how my skills align with your team's needs.

Best regards,
[Your Name]
"""
    return letter
