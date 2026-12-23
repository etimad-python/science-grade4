
import streamlit as st
import random
import importlib
import hmac

# ==========================================
# إعدادات المنصة
# ==========================================

st.set_page_config(
    page_title="منصة العلوم التفاعلية - الصف الرابع الابتدائي",
    page_icon="🔬",
    layout="centered"
)

# ==========================================
# بيانات التواصل والاشتراكات
# ==========================================

WHATSAPP_NUMBER = "01212450623"
PAYMENT_NUMBER = "01227125491"

WHATSAPP_LINK = "https://wa.me/201212450623"

# ==========================================
# التصميم وتكبير الخط
# ==========================================

st.markdown("""
<style>

.stApp {
    direction: rtl;
}

h1, h2, h3 {
    text-align: right;
    line-height: 1.6 !important;
}

/* السؤال العلمي */
div[data-testid="stRadio"] > label p {
    font-size: 30px !important;
    font-weight: 700 !important;
    line-height: 1.8 !important;
}

/* الاختيارات */
div[data-testid="stRadio"] div[role="radiogroup"] label p {
    font-size: 26px !important;
    font-weight: 500 !important;
    line-height: 1.7 !important;
}

div[data-testid="stRadio"] div[role="radiogroup"] {
    gap: 12px;
}

/* الأزرار */
div.stButton > button,
div[data-testid="stFormSubmitButton"] button {
    width: 100%;
    min-height: 55px;
    font-size: 21px !important;
    font-weight: bold !important;
}

/* حقول الإدخال */
div[data-testid="stSelectbox"] label p,
div[data-testid="stTextInput"] label p {
    font-size: 20px !important;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# الفصول والدروس
# ==========================================

curriculum = {

    "الفصل الأول: الطبيعة من حولنا": [
        "البحث عن الكائنات الحية",
        "كيف نلاحظ؟",
        "ألوان وأشكال الكائنات الحية",
        "أماكن مختلفة، كائنات حية مختلفة",
        "الكائنات الحية الصحراوية"
    ],

    "الفصل الثاني: كيف تنمو الحشرات؟": [
        "البيض واليرقات",
        "الشرنقة والحشرات البالغة",
        "تركيب جسم الحشرات البالغة"
    ],

    "الفصل الثالث: كيف تنمو النباتات؟": [
        "زراعة البذور",
        "بدء الإنبات",
        "الأزهار والثمار",
        "أجزاء النبات"
    ],

    "الفصل الرابع: خصائص الضوء": [
        "كيف ينتقل ضوء الشمس؟",
        "تجميع الضوء",
        "الظلال والشمس (1)",
        "الظلال والشمس (2)",
        "الشمس والظل"
    ],

    "الفصل الخامس: خصائص الصوت": [
        "كيف ينتج الصوت؟",
        "شدة الصوت والاهتزاز",
        "كيف ينتقل الصوت؟",
        "الأوتار والكمان"
    ],

    "الفصل السادس: قوة الرياح": [
        "السيارات التي تعمل بقوة الرياح",
        "حجم الشراع"
    ],

    "الفصل السابع: قوة المطاط": [
        "السيارات التي تعمل بقوة المطاط",
        "قوة الأشرطة المطاطية"
    ],

    "الفصل الثامن: التربة والماء والحياة في مصر": [
        "العلاقة بين اليابسة والماء",
        "نقل التماثيل الحجرية الضخمة"
    ]
}

# ==========================================
# استيراد ملفات الأسئلة
# ==========================================

unit_files = [
    "unit1_data",
    "unit2_data",
    "unit3_data",
    "unit4_data",
    "unit5_data",
    "unit6_data",
    "unit7_data",
    "unit8_data"
]

unit_questions = {}
loading_errors = []

for unit_index, module_name in enumerate(
    unit_files,
    start=1
):
    try:
        module = importlib.import_module(module_name)

        data = getattr(module, "questions")

        if not isinstance(data, dict):
            raise ValueError(
                "المتغير questions يجب أن يكون قاموسًا"
            )

        unit_questions[unit_index] = data

    except ModuleNotFoundError as error:

        if error.name == module_name:
            unit_questions[unit_index] = {}

            loading_errors.append(
                f"ملف {module_name}.py غير موجود"
            )
        else:
            raise

    except (AttributeError, ValueError) as error:

        unit_questions[unit_index] = {}

        loading_errors.append(
            f"مشكلة في {module_name}.py: {error}"
        )

# ==========================================
# تنظيم الأسئلة حسب الدروس
# ==========================================

chapter_questions = {}

for chapter_index, (chapter, lessons) in enumerate(
    curriculum.items(),
    start=1
):

    data = unit_questions.get(chapter_index, {})

    chapter_questions[chapter] = {}

    for lesson in lessons:

        lesson_data = data.get(lesson, [])

        valid_questions = []

        if not isinstance(lesson_data, list):
            loading_errors.append(
                f"أسئلة درس {lesson} ليست قائمة"
            )
            continue

        for question in lesson_data:

            if not isinstance(question, dict):
                continue

            required = {"q", "options", "answer"}

            if not required.issubset(question):
                continue

            text = question["q"]
            options = question["options"]
            answer = question["answer"]

            if not isinstance(text, str):
                continue

            if not text.strip():
                continue

            if not isinstance(options, list):
                continue

            if len(options) < 2:
                continue

            if not all(
                isinstance(option, str) and option.strip()
                for option in options
            ):
                continue

            if len(set(options)) != len(options):
                continue

            if answer not in options:
                continue

            valid_questions.append({
                "q": text,
                "options": options.copy(),
                "answer": answer,
                "topic": lesson
            })

        chapter_questions[chapter][lesson] = valid_questions


# ==========================================
# دوال إدارة الأسئلة
# ==========================================

def collect_questions(lessons_map):

    pool = []

    for chapter, lessons in lessons_map.items():

        for lesson in lessons:

            pool.extend(
                chapter_questions.get(
                    chapter, {}
                ).get(lesson, [])
            )
    return pool


def prepare_quiz(pool, count):

    selected = random.sample(
        pool,
        min(count, len(pool))
    )

    quiz = []

    for item in selected:

        new_item = item.copy()

        new_item["options"] = random.sample(
            item["options"],
            len(item["options"])
        )

        quiz.append(new_item)

    return quiz


def reset_quiz(pool, count, selection_id):

    st.session_state.quiz = prepare_quiz(
        pool,
        count
    )

    st.session_state.selection_id = selection_id

    st.session_state.quiz_version = (
        st.session_state.get("quiz_version", 0) + 1
    )

    st.session_state.result = None

# ==========================================
# قراءة أكواد الاشتراك بصورة آمنة
# ==========================================

def load_student_codes():

    try:
        codes = dict(st.secrets["student_codes"])

        return {
            str(code).strip(): str(name)
            for code, name in codes.items()
        }

    except (KeyError, FileNotFoundError):
        return {}


VALID_CODES = load_student_codes()


def verify_code(entered_code):

    for code, name in VALID_CODES.items():

        if hmac.compare_digest(
            entered_code,
            code
        ):
            return name

    return None


# ==========================================
# واجهة المنصة
# ==========================================

st.title("🔬 منصة العلوم التفاعلية")

st.subheader(
    "📚 الصف الرابع الابتدائي | المنهج المصري"
)

st.success(
    "🌟 أهلًا بك في عالم العلوم الممتع!"
)
# ==========================================
# بيانات التواصل
# ==========================================

with st.expander("📱 التواصل والدفع والاشتراك"):

    st.write(
        f"📱 واتساب التواصل والاستفسارات: {WHATSAPP_NUMBER}"
    )

    st.write(
        f"💳 رقم الدفع والاشتراك: {PAYMENT_NUMBER}"
    )

    st.link_button(
        "💬 تواصل عبر واتساب",
        WHATSAPP_LINK
    )

# ==========================================
# اختيار طريقة الدخول
# ==========================================

mode = st.radio(
    "اختر طريقة الدخول:",
    [
        "🎁 تجربة مجانية (3 أسئلة)",
        "🔐 دخول المشتركين (كود التفعيل)"
    ],
    horizontal=True
)


is_demo = mode.startswith("🎁")

subscriber_name = None

if not is_demo:

    entered_code = st.text_input(
        "🔑 أدخل كود التفعيل الخاص بك:",
        type="password"
    ).strip()

    if not entered_code:

        st.info(
            "أدخل كود الاشتراك لفتح الاختبارات الكاملة."
        )

        st.stop()

    subscriber_name = verify_code(entered_code)

    if subscriber_name is None:

        st.warning(
            "⚠️ كود التفعيل غير صحيح. "
            f"للحصول على كود اشتراك تواصل عبر واتساب: "
            f"{WHATSAPP_NUMBER}"
        )

        st.info(
            f"💳 رقم الدفع والاشتراك: {PAYMENT_NUMBER}"
        )

        st.stop()

    st.success(
        f"✅ أهلًا بك يا {subscriber_name}! "
        "تم التحقق من كود الاشتراك بنجاح."
    )

else:

    st.info(
        "🎁 أنت الآن في وضع التجربة المجانية. "
        "يمكنك الإجابة عن 3 أسئلة من الفصل الأول."
    )

    st.write(
        f"📱 للاشتراك تواصل عبر واتساب: {WHATSAPP_NUMBER}"
    )

    st.write(
        f"💳 رقم الدفع والاشتراك: {PAYMENT_NUMBER}"
    )

# ==========================================
#
# ==========================================

student_name = st.text_input(
    "✏️ اكتب اسمك الثلاثي:"
)

# ==========================================
# اختيار الاختبار
# ==========================================

selected_chapter = None
selected_lesson = None

if is_demo:

    exam_type = "تجربة مجانية"

    first_chapter = list(curriculum.keys())[0]

    selected_lessons = {
        first_chapter: curriculum[first_chapter]
    }

else:

    exam_type = st.selectbox(
        "📝 اختر نوع الاختبار:",
        [
            "اختبار على درس",
            "اختبار على فصل كامل",
            "اختبار شامل على المنهج"
        ]
    )

    if exam_type == "اختبار على درس":

        selected_chapter = st.selectbox(
            "📘 اختر الفصل:",
            list(curriculum.keys())
        )

        selected_lesson = st.selectbox(
            "📖 اختر الدرس:",
            curriculum[selected_chapter]
        )

        selected_lessons = {
            selected_chapter: [selected_lesson]
        }

    elif exam_type == "اختبار على فصل كامل":

        selected_chapter = st.selectbox(
            "📘 اختر الفصل:",
            list(curriculum.keys())
        )

        selected_lessons = {
            selected_chapter: curriculum[selected_chapter]
        }

    else:

        selected_lessons = curriculum

# ==========================================
# تجهيز بنك الأسئلة
# ==========================================
 
# ==========================================
# تجهيز بنك الأسئلة
# ==========================================

pool = collect_questions(selected_lessons)

available_count = len(pool)

if is_demo:

    num_questions = min(3, available_count)

else:

    st.info(
        f"📚 عدد الأسئلة المتاحة: {available_count}"
    )

    if available_count > 0:

        count_options = [
            n for n in [5, 10, 20, 30, 50]
            if n <= available_count
        ]

        if available_count not in count_options:
            count_options.append(available_count)

        count_options = sorted(set(count_options))

        num_questions = st.selectbox(
            "🔢 اختر عدد أسئلة الاختبار:",
            count_options,
            index=len(count_options) - 1
        )

    else:
        num_questions = 0

# ==========================================
# التحقق من وجود الأسئلة
# ==========================================

# ==========================================
# التحقق من وجود الأسئلة
# ==========================================

if available_count == 0:

    st.warning(
        "⚠️ لا توجد أسئلة متاحة لهذا الاختيار حاليًا."
    )

    if loading_errors:

        with st.expander("تفاصيل ملفات الأسئلة"):

            for error in loading_errors:
                st.write(error)

    st.stop()

# ==========================================
# إدارة الاختبار
# ==========================================

selection_id = (
    mode,
    exam_type,
    selected_chapter,
    selected_lesson,
    num_questions,
    subscriber_name
)

if (
    "quiz" not in st.session_state
    or st.session_state.get("selection_id") != selection_id
):

    reset_quiz(
        pool,
        num_questions,
        selection_id
    )

# ==========================================
# بدء اختبار جديد
# ==========================================

if st.button("🔄 بدء اختبار جديد"):

    reset_quiz(
        pool,
        num_questions,
        selection_id
    )

    st.rerun()
 
# ==========================================
# عرض الاختبار
# ==========================================

st.markdown("## 🧪 الاختبار العلمي")

st.write(
    f"📌 عدد الأسئلة: {len(st.session_state.quiz)}"
)

with st.form(
    key=f"science_exam_{st.session_state.quiz_version}"
):

    user_answers = []

    for index, item in enumerate(
        st.session_state.quiz
    ):

        st.subheader(
            f"🔬 السؤال {index + 1}"
        )

        st.caption(
            f"📖 {item['topic']}"
        )

        choice = st.radio(
            item["q"],
            item["options"],
            index=None,
            key=(
                f"q_{st.session_state.quiz_version}_{index}"
            )
        )

        user_answers.append(choice)

        st.divider()

    submitted = st.form_submit_button(
        "✅ تسليم الإجابات وعرض النتيجة"
    )

# ==========================================
# التصحيح التلقائي
# ==========================================

if submitted:

    unanswered = [
        index + 1
        for index, answer in enumerate(user_answers)
        if answer is None
    ]

    if unanswered:

        st.warning(
            "⚠️ من فضلك أجب عن الأسئلة التالية: "
            + "، ".join(map(str, unanswered))
        )

    else:

        score = sum(


            answer == item["answer"]
            for answer, item in zip(
                user_answers,
                st.session_state.quiz
            )
        )

        st.session_state.result = {
            "score": score,
            "total": len(st.session_state.quiz),
            "answers": user_answers.copy()
        }

if st.session_state.result is not None:

    result = st.session_state.result

    score = result["score"]
    total = result["total"]

    percentage = round(
        score / total * 100
    )

    display_name = (
        student_name.strip()
        or subscriber_name
        or "بطل العلوم"
    )

    st.markdown("## 🏆 نتيجة الاختبار")

    st.success(
        f"أحسنت يا {display_name}!"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "الدرجة",
            f"{score} / {total}"
        )

    with col2:

        st.metric(
            "النسبة المئوية",
            f"{percentage}%"
        )

    st.progress(
        percentage / 100
    )

    # ======================================
    # تقييم مستوى الطالب
    # ======================================

    if percentage == 100:

        st.balloons()

        st.success(
            "🌟 ممتاز! جميع إجاباتك صحيحة."
        )

    elif percentage >= 80:

        st.success(
            "👏 رائع جدًا! أنت متفوق في العلوم."
        )

    elif percentage >= 60:
    
# ======================================
# مراجعة الإجابات
# ======================================

        st.markdown("## 📋 مراجعة الإجابات")

    for index, item in enumerate(st.session_state.quiz):

        answer = result["answers"][index]

        with st.expander(
            f"السؤال {index + 1}: {item['q']}"
        ):

            st.write(
                f"إجابتك: {answer}"
            )

            if answer == item["answer"]:

                st.success(
                    "✅ إجابة صحيحة"
                )

            else:

                st.error(
                    "❌ إجابة غير صحيحة"
                )

                st.success(
                    f"✅ الإجابة الصحيحة: {item['answer']}"
                )

    # ======================================
    # دعوة للاشتراك بعد التجربة
    # ======================================

    if is_demo:

        st.warning(
            "🌟 أعجبتك التجربة؟ "
            "اشترك الآن لفتح جميع الفصول "
            "والاختبارات الشاملة."
        )

        st.write(
            f"📱 واتساب التواصل: {WHATSAPP_NUMBER}"
        )

        st.write(
            f"💳 رقم الدفع والاشتراك: {PAYMENT_NUMBER}"
        )

        st.link_button(
            "💬 اشترك عبر واتساب",
            WHATSAPP_LINK
        )

# ==========================================
# تذييل المنصة
# ==========================================

st.divider()

st.caption(
    "🔬 منصة العلوم التفاعلية | الصف الرابع الابتدائي"
)


st.caption(
    f"📱 للتواصل: {WHATSAPP_NUMBER} | "
    f"💳 الدفع والاشتراك: {PAYMENT_NUMBER}"
)