# دليل المشروع الكامل — نظام الاختبارات وإدارة التعلّم

- **المشروع:** Online Quiz & Learning Management System (LMS)
- **الهدف من هذا الملف:** شرح بنية المشروع ومسار عمله وبياناته، ثم توضيح وظيفة كل ملف موجود في مستودع المشروع.
- **اللغة:** الشرح بالعربية، مع إبقاء أسماء الملفات والكلاسات والـroutes كما هي في الكود.

> هذا الدليل يشرح الملفات الموجودة فعليًا، ولا يعني أن كل تقرير أو إعداد نشر قد اعتُمد رسميًا أو جُرّب على خادم إنتاج. مجلد `docs/drafts/` يحتوي مستندات مراجعة، لا مستندات معتمدة للتسليم. كما أن ملفات PDF الأصلية محفوظة كما هي.

## المحتويات

1. [فكرة النظام والوظائف](#1-فكرة-النظام-والوظائف)
2. [تقسيم التطبيق ومسار الطلب](#2-تقسيم-التطبيق-ومسار-الطلب)
3. [الأدوار والصلاحيات ومسارات الاستخدام](#3-الأدوار-والصلاحيات-ومسارات-الاستخدام)
4. [قاعدة البيانات والعلاقات](#4-قاعدة-البيانات-والعلاقات)
5. [الأنماط التصميمية الموجودة](#5-الأنماط-التصميمية-الموجودة)
6. [تشغيل المشروع والاختبارات](#6-تشغيل-المشروع-والاختبارات)
7. [شرح الملفات واحدًا واحدًا](#7-شرح-الملفات-واحدًا-واحدًا)
8. [ملاحظات وحدود التحقق](#8-ملاحظات-وحدود-التحقق)

## 1. فكرة النظام والوظائف

النظام تطبيق ويب باستخدام Flask لإدارة مقررات ومحتوى تعليمي وأسئلة واختبارات قصيرة. يوجد نوعان من الحسابات:

- **Admin:** يدير حسابات الطلاب والمقررات والفصول والموضوعات والموارد والأسئلة والاختبارات والإعلانات، ويراجع النتائج.
- **Student:** يستعرض المقررات النشطة ومحتواها، يبحث عن المحتوى، يبدأ الاختبارات المتاحة، يحفظ الإجابات، يسلّم المحاولة، ويرى النتائج التي سمح إعداد الاختبار بعرضها.

الخصائص الموجودة تشمل:

- تسجيل الدخول والتسجيل والخروج والتحقق من الدور.
- إدارة الطلاب والمقررات والمحتوى والموارد من لوحة Admin.
- بنك أسئلة من نوعي MCQ وTrue/False.
- إعداد اختبار من أسئلة البنك، مع ترتيب الأسئلة ونقاطها، حدّ للوقت والمحاولات، سياسة إظهار النتيجة، وخيار auto-submit.
- بدء محاولة، حفظ الإجابات، إيقاف مؤقت/استكمال، تسليم يدوي أو معالجة انتهاء الوقت وفق إعداد الاختبار، وتصحيح النتيجة على الخادم. فحص انتهاء المهلة يتم ضمن الطلبات، وليس عبر عامل خلفي مستقل.
- عرض النتائج للطالب وفق إعداد visibility، وعرض شامل للإدارة.
- إعلانات يكتبها Admin ويقرأها الطالب.
- إضافات بحث/فلترة في النسخة الموجودة في هذا الفرع: المقررات والمحتوى والاختبارات والنتائج والإعلانات. ملخصها في `README.md` ومتطلباتها المقترحة في `docs/drafts/SRS_v2.0_REVIEW.md`.

## 2. تقسيم التطبيق ومسار الطلب

التطبيق **Monolith** واحد، لكنه مقسّم إلى طبقات حتى لا يحتوي الـroute على منطق العمل أو SQL مباشرة:

```text
المتصفح / HTML
    ↓
Flask Blueprint (استقبال URL وقراءة الطلب)
    ↓
Service (قواعد العمل والتحقق)
    ↓
RepositoryFactory → Repository (الاستعلام والحفظ)
    ↓
SQLAlchemy Models / Flask-SQLAlchemy
    ↓
SQLite
```

الاستجابة تسير بالعكس: الخدمة تعيد البيانات، ثم الـBlueprint يختار Jinja template أو redirect/JSON. ملفات CSS وJavaScript تكمّل عرض الصفحة وسلوك المتصفح، لكن القرار الأمني والتصحيح والنتيجة تظل في الخادم.

### ما دور كل طبقة؟

| الطبقة | مكانها | مسؤوليتها |
|---|---|---|
| التطبيق والإعداد | `app/__init__.py`, `config.py`, `app/extensions.py` | إنشاء تطبيق Flask، تهيئة الامتدادات، تسجيل Blueprints، إعداد قاعدة البيانات ومعالجات الأخطاء. |
| Controller / Blueprint | `app/blueprints/` | ربط URL بدالة، فحص الدور، قراءة form/query params، استدعاء الخدمة، ثم عرض template أو تحويل المستخدم. |
| Service | `app/services/` | قواعد العمل والتحقق من صحة البيانات والسياسات، مثل حدّ المحاولات وتصحيح الإجابات. |
| Repository | `app/repositories/` | قراءة وكتابة البيانات عبر SQLAlchemy؛ الخدمات لا تحتاج تفاصيل الاستعلامات. |
| Model | `app/models/` | تعريف جداول SQLite وعلاقاتها وقيودها باستخدام Flask-SQLAlchemy. |
| View | `app/templates/` | صفحات Jinja2 التي تظهر للـAdmin والـStudent. |
| أصول المتصفح | `app/static/` | CSS للتصميم وJavaScript للتفاعلات مثل المؤقّت والحفظ التلقائي. |
| الاختبارات | `tests/` | اختبارات وحدات وتكامل ومسارات وصلاحيات وقاعدة بيانات وتزامن. |

### مثال لمسار تسليم اختبار

1. صفحة `student/quiz_attempt.html` ترسل الاختيارات إلى `/attempt/<attempt_id>/submit`.
2. `app/blueprints/attempt_bp.py` يقرأ إجابات النموذج ويتحقق من الدور، ثم يستدعي `AttemptService.submit`.
3. `AttemptService` يتحقق من ملكية المحاولة وحالتها، يحفظ الإجابات ويتأكد من الإكمال.
4. عند التصحيح، `GradingService` يختار استراتيجية MCQ أو True/False ويحسب المجموع من نقاط الاختبار ومفتاح الإجابة المحفوظ على الخادم.
5. `AttemptRepository` يحفظ حالة المحاولة والدرجة، ثم يوجّه الـBlueprint المستخدم إلى النتائج.

## 3. الأدوار والصلاحيات ومسارات الاستخدام

### حماية الصفحات

- `@role_required('admin')` يحمي صفحات الإدارة.
- `@role_required('student')` يحمي صفحات الطالب.
- الصفحات المشتركة تستخدم `login_required` أو تفحص الدور داخل route.
- النماذج POST تستخدم CSRF token من Flask-WTF.
- نتائج ومحاولات الطالب تُحمى بملكية `student_id`؛ لا يُسمح للطالب باستعراض محاولة طالب آخر.
- صفحة الطالب لا تستقبل علامة الإجابة الصحيحة عند عرض سؤال الاختبار.

### عائلات المسارات (Routes)

| العائلة | أمثلة URL | ملفات التحكم | الوظيفة |
|---|---|---|---|
| دخول وحسابات | `/auth/login`, `/auth/register`, `/auth/logout` | `auth_bp.py`, `AuthService`, `UserService` | الدخول والتسجيل والخروج وإنشاء session على الخادم. |
| إدارة الطلاب | `/admin/users`, `/admin/users/new`, `/admin/users/<id>/edit` | `admin_bp/users.py` | إنشاء وتعديل وتفعيل/تعطيل الطالب. |
| إدارة المقررات | `/admin/courses`, `/admin/courses/new`, `/admin/courses/<id>/edit` | `admin_bp/courses.py` | إضافة/تعديل المقرر وحالته. لا يحذف المقرر إذا كان مرتبطًا بمحتوى/اختبارات. |
| إدارة المحتوى | `/admin/courses/<id>/content`, `/admin/chapters/...`, `/admin/topics/...`, `/admin/resources/...` | `admin_bp/content.py` | إدارة الفصول والموضوعات والموارد المتفرعة منها. |
| بنك الأسئلة | `/admin/questions`, `/admin/questions/new?type=MCQ` | `admin_bp/questions.py` | إدارة MCQ وTrue/False والبحث بنص السؤال. |
| الاختبارات | `/quizzes/`, `/quizzes/new`, `/quizzes/<id>/edit` | `quiz_bp.py` | قائمة الإدارة أو قائمة الطالب، بناء الاختبار ونشره وإلغاء نشره. |
| المحاولات | `/attempt/start/<quiz_id>`, `/attempt/<attempt_id>`, `/attempt/<attempt_id>/save`, `/attempt/<attempt_id>/hold`, `/attempt/<attempt_id>/submit` | `attempt_bp.py` | بدء المحاولة وعرضها وحفظها وإيقافها وتسليمها. |
| النتائج | `/results/`, `/results/<attempt_id>`, `/results/quiz/<quiz_id>/release` | `result_bp.py` | نتائج الطالب الخاصة، النتائج الشاملة للإدارة، وإظهار النتائج المخفية. |
| الإعلانات | `/announcements/`, `/announcements/new`, `/announcements/<id>/edit` | `announcement_bp.py` | عرض الإعلانات؛ Admin ينشئ/يعدل/يحذف، والطالب يقرأ المنشور فقط. |
| واجهات المقررات | `/student/`, `/student/courses`, `/student/courses/<id>`, `/student/topics/<id>` | `student_bp/` | لوحة الطالب وعرض المقرر والموضوع والمحتوى. |
| بحث الطالب | `/student/content/search`, query params مثل `q`, `state`, `status` | `student_bp/content.py`, `student_bp/courses.py`, `quiz_bp.py`, `result_bp.py` | بحث وفلاتر قراءة فقط، مع إبقاء قيود الحالة والملكية. |

## 4. قاعدة البيانات والعلاقات

المخطط الموجود في `database/schema.sql` يعرّف 13 جدولًا، والنماذج المناظرة موجودة في `app/models/`:

| الجدول / Model | البيانات التي يخزنها |
|---|---|
| `users` / `User` | حساب Admin أو Student، البريد، hash كلمة المرور، الدور وحالة الحساب. |
| `sessions` / `UserSession` | token جلسة الدخول وتاريخ إنشائها وانتهائها. |
| `courses` / `Course` | اسم المقرر ووصفه وحالته ACTIVE/INACTIVE. |
| `chapters` / `Chapter` | فصل داخل مقرر وترتيبه. |
| `topics` / `Topic` | موضوع داخل فصل، نصه وترتيبه. |
| `resources` / `LearningResource` | مورد PDF أو URL مرتبط بموضوع ومكان حفظه/رابطه. |
| `questions` / `Question` | نص السؤال، نوعه ونقاطه الافتراضية. |
| `question_options` / `QuestionOption` | خيارات السؤال وعلامة الخيار الصحيح، وتبقى العلامة في بيانات الخادم. |
| `quizzes` / `Quiz` | إعدادات الاختبار: المقرر، الوقت، حد المحاولات، إظهار النتيجة، auto-submit والحالة. |
| `quiz_questions` / `QuizQuestion` | جدول ربط Quiz مع Question، ويحفظ ترتيب السؤال ونقاطه داخل الاختبار. |
| `quiz_attempts` / `QuizAttempt` | الطالب والاختبار والحالة والوقت والدرجة ووقت الإيقاف `paused_at`. |
| `student_answers` / `StudentAnswer` | إجابة الطالب المختارة وصحة الإجابة بعد التصحيح. |
| `announcements` / `Announcement` | إعلان Admin وحالته وتاريخ نشره. |

العلاقات الأساسية: Course يحتوي Chapters؛ Chapter يحتوي Topics؛ Topic قد يحتوي Resources؛ Course له Quizzes؛ Quiz يرتبط بأسئلة عبر `quiz_questions`؛ الطالب والاختبار لهما محاولات؛ والمحاولة لها إجابات.

**مهم:** لا يوجد حقل تاريخ بداية/نهاية لإتاحة الاختبار في نموذج Quiz الحالي؛ وثائق المراجعة تشير إلى أن هذا جانب غير مكتمل مقارنة بنص FR-14 القديم. كذلك `paused_at` موجود في model/schema ويُضاف لقواعد البيانات القديمة عبر `upgrade_database()`.

## 5. الأنماط التصميمية الموجودة

| النمط | مكانه | كيف يظهر في الكود |
|---|---|---|
| MVC / Layered | Blueprints + Services + Repositories + Models + Templates | فصل استقبال HTTP عن قواعد العمل والوصول للبيانات والعرض. |
| Blueprint | `app/blueprints/` | تجميع routes بحسب المجال، مثل auth/admin/student/quiz/attempt. |
| Repository | `app/repositories/` | كلاس لكل مجال بيانات لتنظيم الاستعلامات والحفظ. |
| Factory | `app/repositories/repository_factory.py` | `RepositoryFactory.get_repository(name)` يختار repository المناسب. |
| Singleton | `app/core/db_singleton.py` | `DatabaseConnection` يعيد instance واحدة ويقدّم Flask-SQLAlchemy session/engine. |
| Decorator | `app/utils/decorators.py` | `role_required(role)` يلف route ويمنع الدخول عند غياب الجلسة أو عدم تطابق الدور. |
| Strategy | `app/services/grading_strategies.py` | `strategy_for()` يختار منطق تقييم MCQ أو True/False؛ `GradingService` لا يحمل تفاصيل كل نوع في كتلة if طويلة. |
| Adapter | `app/services/resource_access.py` | `ResourceAccessAdapter` يقدّم واجهة واحدة لفتح PDF محلي أو تحويل المتصفح إلى URL خارجي. |

`builder()` في `quiz_bp.py` دالة مساعدة لتجميع نموذج quiz وحفظه، وليست كلاس Builder مستقلًا. لا يوجد نمط Observer ظاهر في الكود الحالي.

## 6. تشغيل المشروع والاختبارات

### تشغيل تطويري

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python run.py
```

يفتح الخادم التطويري عادةً على `http://127.0.0.1:5000`. `run.py` يشغّل debug mode ويضيف بيانات المثال تلقائيًا إذا لم يكن هناك مقرر؛ لذلك لا تستخدمه كخادم إنتاج.

### تشغيل الاختبارات

```bash
python -m pytest
```

ملف `pytest.ini` يحدد مجلد `tests/` واكتشاف الملفات `test_*.py`. `requirements-dev.txt` يضم متطلبات المشروع بالإضافة إلى `pytest-flask`.

### بيانات المثال

- `python seed.py` يضيف البيانات إذا كانت القاعدة خالية من المقررات.
- `python seed.py --reset` يمسح الجداول ثم يعيد seed البيانات؛ هذا أمر هدّام لبيانات قاعدة التطوير.
- `python show_data.py` يطبع أعداد الصفوف وملخص المقررات والاختبارات والنتائج.

### تشغيل الإنتاج/الحاوية

`wsgi.py` ينشئ التطبيق باستخدام `ProductionConfig` ولا يزرع بيانات Demo. `Dockerfile` يستخدم Gunicorn ومجلد `/data` المقترح للقاعدة والملفات. راجع `deployment/README.md` للإعدادات والأسرار والـvolume. وجود هذه الملفات لا يعني أن تشغيل الحاوية أو TLS أو الاستعادة من نسخة احتياطية قد تم التحقق منها.

## 7. شرح الملفات واحدًا واحدًا

### 7.1 ملفات الجذر والإعداد

| الملف | وظيفته |
|---|---|
| `.dockerignore` | يستبعد ملفات Git والـ`.env` وقواعد البيانات المحلية والكاش من سياق بناء Docker حتى لا تدخل أسرار أو بيانات محلية للصورة. |
| `.env.example` | أسماء متغيرات البيئة المطلوبة للنشر دون قيم سرية: `SECRET_KEY`, `ADMIN_SIGNUP_CODE`, `DATABASE_URL`, `UPLOAD_FOLDER`. |
| `.gitignore` | يستثني الأسرار وقاعدة `instance/` وقواعد البيانات والكاش وبيئات Python والتغطية والأرشيفات المحلية. |
| `README.md` | دليل التشغيل السريع، بيانات Demo، نظرة هيكل MVC، ربط المتطلبات والقرارات التشغيلية. روابط مستندات v2 تشير إلى مسودات مراجعة. |
| `config.py` | إعدادات Flask الأساسية، إعدادات Production التي تُقرأ من البيئة وتتطلب أسرارًا خاصة، وإعدادات Test داخل SQLite مؤقتة مع تعطيل CSRF للاختبارات المعتادة. |
| `requirements.txt` | الحزم المثبتة بإصدارات محددة: Flask، Flask-Login، Flask-WTF، Flask-SQLAlchemy، SQLAlchemy، Werkzeug، pytest وGunicorn. |
| `requirements-dev.txt` | يضم `requirements.txt` ويضيف `pytest-flask` لمساعدة اختبارات Flask. |
| `pytest.ini` | يجعل pytest يبحث في `tests/` عن الملفات التي تبدأ بـ`test_`. |
| `run.py` | نقطة تشغيل التطوير: ينشئ التطبيق، يزرع المثال إذا لم يوجد مقرر، ثم يبدأ Flask مع `debug=True`. لا يستخدم للإنتاج. |
| `wsgi.py` | نقطة دخول WSGI للإنتاج؛ ينشئ التطبيق باستخدام `ProductionConfig` من دون seed تلقائي. |
| `seed.py` | ينسق ملفات seed، ويتحقق من عدم وجود مقررات قبل الإضافة؛ خيار `--reset` يحذف بيانات قاعدة التطوير أولًا. |
| `show_data.py` | أداة CLI تطبع عدد السجلات للنماذج التي تستوردها (ولا تعرض جدول `sessions`)، وملخص المقررات والاختبارات ودرجات الطلاب. |
| `Dockerfile` | يبني صورة Python 3.11، يثبت dependencies، ينشئ مستخدمًا غير root، يحدد `/data` للتخزين، ويشغّل `wsgi:app` عبر Gunicorn على المنفذ 8000 بعامل واحد. |
| `CORE_CHANGE_REPORT.md` | تقرير مراجعة تاريخي عن تغييرات الأمان/التزامن/الإنتاج والاختبارات في مرحلة سابقة؛ ليس توثيقًا نهائيًا لكل الملفات الحالية. |
| `CORE_IMPLEMENTATION_PLAN.md` | قائمة تخطيط/مراجعة للعمل الأساسي والاختبارات والتحقق والتسليم؛ ليس برنامجًا يُشغّل. |
| `CSAI203_Phase3_Design_Document_Flask.pdf` | ملف Phase 3 التصميمي الأصلي المرجعي؛ ملفات المراجعة الجديدة لا تستبدله تلقائيًا. |
| `Online_Quiz_LMS_SRS_and_Design_Specification.pdf` | ملف PDF مجمّع يحوي SRS/تصميم baseline القديم؛ يشرح FR-01–FR-20 وNFRs ومحتوى التصميم. |
| `Phase 2.pdf` | ملف PDF منفصل لمرحلة المتطلبات/Phase 2، محفوظ كمرجع للمراجعة. |
| `database/schema.sql` | DDL مكتوب لـSQLite يعرّف الجداول الـ13 ومفاتيحها الأجنبية وقيودها؛ مرجع مستقل يختبره `tests/test_schema_alignment.py`، بينما التطبيق ينشئ جداول ORM عبر `db.create_all()`. |
| `deployment/README.md` | تعليمات وملاحظات نشر Docker/WSGI والتخزين المستمر وإعدادات HTTPS والأسرار، مع حدود ما تم التحقق منه. |
| `.github/workflows/core-checks.yml` | GitHub Actions: يعمل عند push أو pull request، يثبت المتطلبات، يشغّل pytest مع تغطية `app`، ثم يحاول بناء صورة Docker. نجاحه يجب التحقق منه لكل commit في Actions. |

### 7.2 نقطة إنشاء التطبيق والامتدادات

| الملف | وظيفته |
|---|---|
| `app/__init__.py` | مصنع Flask `create_app`: تحميل config، فحص الأسرار في Production، إنشاء مجلد uploads، تهيئة `db` وCSRF وLoginManager، إنشاء الجداول وترقية `paused_at` القديمة، تسجيل Blueprints، تعريف الصفحة الرئيسية ومعالجات 403/404/413/500 وأمر `flask init-db`. كما يفعّل foreign keys في كل اتصال SQLite. |
| `app/extensions.py` | ينشئ كائنات الامتدادات المشتركة `db`, `login_manager`, `csrf` كي تستوردها أجزاء التطبيق من مكان واحد. |

### 7.3 Controllers / Blueprints

| الملف | وظيفته |
|---|---|
| `app/blueprints/__init__.py` | ملف package فارغ لتجميع حزمة الـBlueprints. |
| `app/blueprints/admin_bp/__init__.py` | ينشئ `admin_bp` ببادئة `/admin` ويستورد وحدات dashboard/users/courses/content/questions حتى تُسجّل routes. |
| `app/blueprints/admin_bp/dashboard.py` | يبني إحصاءات لوحة الإدارة، بما فيها الطلاب والمقررات والأسئلة والاختبارات والمحاولات والإعلانات ومتوسط الدرجة، ويعرض المحاولات الأخيرة والاختبارات Draft. |
| `app/blueprints/admin_bp/users.py` | Routes إدارة الطالب: القائمة، الإنشاء، التعديل، التفعيل والتعطيل. يعتمد قواعد التحقق على `UserService`. |
| `app/blueprints/admin_bp/courses.py` | Routes إدارة المقررات: قائمة/إنشاء/تعديل/حذف، مع رسائل flash وتوجيه المستخدم. |
| `app/blueprints/admin_bp/content.py` | Routes إدارة الفصول والموضوعات والموارد؛ كل عملية تستدعي `ContentService`، ويتعامل مع ملفات PDF عبر الخدمة. |
| `app/blueprints/admin_bp/questions.py` | Routes بنك الأسئلة وعمليات الإضافة/التعديل/الحذف؛ يجهّز خيارات النموذج ويستدعي `QuestionService`. |
| `app/blueprints/student_bp/.gitkeep` | ملف فارغ يحافظ على مجلد الطالب في Git. |
| `app/blueprints/student_bp/__init__.py` | ينشئ `student_bp` ببادئة `/student` ويستورد dashboard/courses/content لتسجيل routes. |
| `app/blueprints/student_bp/dashboard.py` | يجمع للمستخدم الحالي المقررات النشطة، الاختبارات التي يمكن بدءها/استكمالها، النتائج الظاهرة، المتوسط، وأحدث الإعلانات لعرض لوحة الطالب. |
| `app/blueprints/student_bp/courses.py` | يعرض المقررات النشطة؛ يقرأ `q` ويطبّع نص البحث قبل استدعاء الخدمة. |
| `app/blueprints/student_bp/content.py` | يعرض المقرر والموضوع، ينفّذ بحث المحتوى، ويفتح الموارد عبر Adapter بعد تحقق الخدمة من نشاط المقرر. |
| `app/blueprints/announcement_bp.py` | Routes عرض الإعلانات وإنشائها وتعديلها وحذفها؛ مسار العرض يعطي Admin كل الحالات والطالب المنشور فقط. |
| `app/blueprints/auth_bp.py` | Routes login/register/logout؛ ينسق بين `AuthService` وFlask-Login/session ويعرض رسائل الخطأ. |
| `app/blueprints/quiz_bp.py` | يعرض قائمة الاختبارات المناسبة للدور، ويعالج إنشاء/تعديل الاختبار ونشره وإلغاء نشره وحذفه؛ يحتوي مساعد تجهيز أسئلة النموذج. |
| `app/blueprints/attempt_bp.py` | Routes بدء المحاولة، عرضها، الحفظ AJAX، الإيقاف، والتسليم. `read_answers()` يحول مفاتيح `q_<id>` إلى معرفات. |
| `app/blueprints/result_bp.py` | Routes النتائج: يختار بيانات Admin أو Student، يعرض تفاصيل المحاولة للطالب، ويتيح Admin نشر النتائج المخفية. |
| `app/blueprints/admin_bp/.gitkeep` | ملف فارغ يحافظ على المجلد؛ ملفات routes الحقيقية بجواره. |

### 7.4 Models — تمثيل جداول البيانات

| الملف | الكلاس / الجدول | وظيفته |
|---|---|---|
| `app/models/__init__.py` | استيراد النماذج | يستورد كل كلاس Model حتى يتعرف SQLAlchemy إلى الجداول قبل `create_all()`. |
| `app/models/user.py` | `User` / `users` | حساب مستخدم، الدور والحالة، `UserMixin` و`get_id()` لعمل Flask-Login. |
| `app/models/user_session.py` | `UserSession` / `sessions` | token الجلسة ووقت الإنشاء والانتهاء المرتبط بالمستخدم. |
| `app/models/course.py` | `Course` / `courses` | مقرر ووصفه وحالته؛ علاقة بالفصول والاختبارات. |
| `app/models/chapter.py` | `Chapter` / `chapters` | فصل تابع لمقرر وله ترتيب وعلاقة بالموضوعات. |
| `app/models/topic.py` | `Topic` / `topics` | موضوع تابع لفصل، نص ومكان ترتيب، وله موارد. |
| `app/models/learning_resource.py` | `LearningResource` / `resources` | رابط أو PDF مرتبط بموضوع؛ يقيّد النوع إلى `PDF` أو `URL`. |
| `app/models/question.py` | `Question` / `questions` | نص السؤال ونوع MCQ/True-False ونقاط؛ علاقة بالخيارات وروابط الاختبار. |
| `app/models/question_option.py` | `QuestionOption` / `question_options` | نص الخيار وراية `is_correct` المحفوظة في الخادم. |
| `app/models/quiz.py` | `Quiz` / `quizzes` | إعدادات الاختبار، العلاقة بالمقرر والأسئلة والمحاولات، وحساب `total_points`. |
| `app/models/quiz_question.py` | `QuizQuestion` / `quiz_questions` | كيان الربط المركب بين الاختبار والسؤال ويخزن الترتيب ونقاط هذا الاختبار. |
| `app/models/quiz_attempt.py` | `QuizAttempt` / `quiz_attempts` | محاولة طالب: الحالة، الوقت، الدرجة، `paused_at`، علاقات بالاختبار والإجابات. |
| `app/models/student_answer.py` | `StudentAnswer` / `student_answers` | إجابة واحدة لسؤال ضمن محاولة، مع الخيار المختار ونتيجة التصحيح. |
| `app/models/announcement.py` | `Announcement` / `announcements` | عنوان ورسالة وحالة وتاريخ نشر وإدارة الكاتب. |
| `app/models/.gitkeep` | ملف فارغ | يحافظ على مجلد النماذج في Git، وليس كودًا ينفذ منطقًا. |

### 7.5 Repositories — الوصول إلى البيانات

| الملف | وظيفته |
|---|---|
| `app/repositories/__init__.py` | Package marker. |
| `app/repositories/base_repository.py` | الأساس المشترك: يأخذ session من `DatabaseConnection` ويوفر `add/delete/commit/rollback`. |
| `app/repositories/user_repository.py` | جلب مستخدم بالبريد أو المعرّف، قائمة الطلاب، قراءة session وحذف جلسات مستخدم. |
| `app/repositories/course_repository.py` | جلب/قائمة المقررات؛ بحث الطالب يطابق العنوان والوصف ويقصر النتائج على ACTIVE. |
| `app/repositories/content_repository.py` | قراءة الفصل/الموضوع/المورد، البحث في موضوعات وموارد المقررات النشطة، وحساب ترتيب الفصل/الموضوع التالي. |
| `app/repositories/question_repository.py` | جلب/قائمة الأسئلة حسب النوع والنص، قفل كتابة قبل تعديل سؤال، ومعرفة ارتباطه باختبار/محاولة. |
| `app/repositories/quiz_repository.py` | جلب/قائمة الاختبارات، تحديث الكائن بعد القفل، قفل التعديل، وقائمة الاختبارات المنشورة بمقررات نشطة مع فلاتر. |
| `app/repositories/attempt_repository.py` | عمليات المحاولات: قفل بدء، حساب المحاولات، جلب الجاري، قوائم المحاولات المنتهية، البحث وقراءة إجابة. |
| `app/repositories/announcement_repository.py` | جلب الإعلان وقوائم البحث: كل الإعلانات مع فلتر حالة لـAdmin، أو المنشور فقط للطالب. |
| `app/repositories/repository_factory.py` | `RepositoryFactory.get_repository(name)` ينشئ Repository مناسبًا للاسم (`user`, `course`, `content`, إلخ) ويرفض الاسم غير المعروف. |
| `app/repositories/.gitkeep` | يحافظ على المجلد؛ الملفات الفعلية هي كلاسّات الـRepository. |

### 7.6 Services — قواعد العمل

| الملف | وظيفته |
|---|---|
| `app/services/__init__.py` | Package marker. |
| `app/services/auth_service.py` | التحقق من كلمة المرور والدور، إنشاء token وتسجيل session، التسجيل مع كود Admin، التحقق من session/logout. |
| `app/services/user_service.py` | قواعد إنشاء وتحديث وتعطيل الطلاب، التحقق من الاسم والبريد وطول كلمة المرور وتجزئتها. |
| `app/services/course_service.py` | التحقق من المقرر، عمليات الإنشاء والتعديل والحذف، وقائمة المقررات النشطة/البحث. |
| `app/services/content_service.py` | قواعد ترتيب وإنشاء وتعديل وحذف الفصول/الموضوعات/الموارد، البحث في محتوى الطالب، التحقق من PDF/URL ومسارات الملفات. |
| `app/services/question_service.py` | حفظ MCQ وTrue/False والتحقق من عدد/نص الخيارات والنقاط، حماية تاريخ السؤال، وتجهيز بيانات السؤال دون مفتاح الإجابة للطالب. |
| `app/services/quiz_service.py` | إنشاء/تعديل الاختبارات، التحقق من المقرر والوقت والمحاولات والنقاط، إدارة نشر/إلغاء/حذف الاختبار ونشر النتائج. |
| `app/services/attempt_service.py` | دورة المحاولة كاملة: المتاح للطالب، البدء والاستكمال، المؤقت والإيقاف، حفظ الإجابة والتسليم والنتائج والإحصاءات. |
| `app/services/grading_service.py` | تصحيح الإجابات، تثبيت الدرجة والحالة، وإنهاء المحاولات المنتهية عند طلب البيانات. |
| `app/services/grading_strategies.py` | العقد `GradingStrategy` واستراتيجيتا MCQ وTrue/False ودالة اختيار الاستراتيجية حسب نوع السؤال. |
| `app/services/announcement_service.py` | قواعد إنشاء/تعديل/حذف الإعلان والتحقق من العنوان والرسالة والحالة، وقوائم البحث. |
| `app/services/resource_access.py` | Adapter يفتح موردًا محفوظًا: يرسل PDF من مجلد الرفع المضبوط أو يتحقق من URL خارجي عند الفتح ثم يعيد redirect؛ يرفض النوع غير المعروف. |
| `app/services/.gitkeep` | يحافظ على المجلد في Git؛ لا ينفذ منطقًا. |

### 7.7 أدوات مساعدة ومجلد النواة

| الملف | وظيفته |
|---|---|
| `app/core/db_singleton.py` | `DatabaseConnection` يطبق Singleton wrapper ويعيد `db.session` و`db.engine`. |
| `app/core/__init__.py` | Package marker. |
| `app/core/.gitkeep` | placeholder للمجلد. |
| `app/utils/decorators.py` | `role_required(role)` يتحقق أن المستخدم مسجّل ودوره صحيح، وإلا يعيد التحويل للدخول أو 403. |
| `app/utils/errors.py` | استثناءا قواعد الخدمة `ValidationError` و`NotFoundError`. |
| `app/utils/helpers.py` | `now()` يعيد الوقت الحالي UTC بشكل datetime بلا tzinfo لتوافق أعمدة DB الحالية. |
| `app/utils/search.py` | يطبّع نص البحث بقصّ المسافات وتحديده بـ120 حرفًا، ويبني نمط `LIKE` مع تهريب الشرطة العكسية وعلامتي `%` و`_` حتى تُعامل أحرف البدل التي يكتبها المستخدم كنص حرفي. |
| `app/utils/__init__.py` | Package marker. |
| `app/utils/.gitkeep` | placeholder للمجلد. |

### 7.8 صفحات Jinja2 (Views)

#### قوالب عامة ومشتركة

| الملف | وظيفته |
|---|---|
| `app/templates/base.html` | التخطيط المشترك: روابط خطوط Google وBootstrap 5 وBootstrap Icons من CDN، ملف CSS المحلي، شريط التنقل، زر السمة، sidebar، رسائل flash، محتوى الصفحة وملف JavaScript العام. تتطلب موارد CDN اتصالًا بالإنترنت. |
| `app/templates/_macros.html` | macros متكررة: CSRF hidden field، رسائل flash، tiles إحصاء، وبطاقة المقرر. |
| `app/templates/_sidebar.html` | روابط القوائم المختلفة؛ يختار مجموعة Admin أو Student ويعلّم الصفحة الحالية. |
| `app/templates/login.html` | نموذج الدخول واختيار نوع الحساب وعرض رسالة الخطأ. |
| `app/templates/register.html` | نموذج التسجيل؛ يكشف حقل كود Admin عند اختيار Admin. |
| `app/templates/error.html` | صفحة أخطاء عامة لرموز 403/404/413/500 دون تفاصيل تقنية. |
| `app/templates/announcements.html` | قائمة الإعلانات والبحث؛ يظهر أدوات الإدارة لـAdmin ويعرض المنشور فقط للطالب وفق route. |
| `app/templates/.gitkeep` | placeholder لمجلد القوالب. |

#### قوالب الإدارة

| الملف | وظيفته |
|---|---|
| `app/templates/admin/dashboard.html` | لوحة أرقام للطلاب والمقررات والأسئلة والاختبارات والنتائج والإعلانات، مع أحدث المحاولات والاختبارات Draft. |
| `app/templates/admin/users.html` | جدول الطلاب وأزرار الإضافة والتعديل والتفعيل/التعطيل. |
| `app/templates/admin/user_form.html` | نموذج إنشاء/تعديل اسم وبريد وكلمة مرور الطالب. |
| `app/templates/admin/courses.html` | جدول المقررات وحالتها وعدد فصولها وروابط إدارتها. |
| `app/templates/admin/course_form.html` | نموذج اسم/وصف/حالة مقرر. |
| `app/templates/admin/content_manage.html` | شجرة محتوى المقرر: الفصول ثم الموضوعات ثم الموارد وروابط عملياتها. |
| `app/templates/admin/chapter_form.html` | نموذج عنوان الفصل وترتيبه. |
| `app/templates/admin/topic_form.html` | نموذج عنوان الموضوع ومحتواه وترتيبه داخل الفصل. |
| `app/templates/admin/resource_form.html` | نموذج مورد PDF أو URL وبيانات موقعه/ملفه. |
| `app/templates/admin/question_bank.html` | قائمة أسئلة الإدارة مع فلتر النوع وبحث نصي وأدوات تعديل/حذف. |
| `app/templates/admin/question_form.html` | نموذج إنشاء/تعديل سؤال MCQ أو True/False؛ يعرض خيارات النوع المختار. |
| `app/templates/admin/quiz_builder.html` | نموذج إعداد الاختبار واختيار المقرر والأسئلة وترتيبها ونقاطها وقيوده. |
| `app/templates/admin/quizzes.html` | قائمة اختبارات Admin وإظهار حالتها وإعداداتها وإجراءات نشر/إلغاء/حذف. |
| `app/templates/admin/results.html` | ملخص إحصائي للنتائج وقائمة المحاولات مع فلاتر الإدارة وزر إطلاق النتيجة. |
| `app/templates/admin/announcement_form.html` | نموذج إنشاء/تعديل إعلان ونشره أو حفظه Draft. |
| `app/templates/admin/.gitkeep` | placeholder للمجلد. |

#### قوالب الطالب

| الملف | وظيفته |
|---|---|
| `app/templates/student/dashboard.html` | لوحة ترحيب وإحصاءات ومقررات واختبارات قابلة للبدء/الاستكمال وإعلانات. |
| `app/templates/student/courses.html` | كتالوج المقررات النشطة وبحث العنوان/الوصف. |
| `app/templates/student/course_view.html` | عرض فصول المقرر وموضوعاته وموارده بترتيبها. |
| `app/templates/student/topic_view.html` | نص الموضوع وروابط موارده مع مسار رجوع للمقرر. |
| `app/templates/student/content_search.html` | بحث الطالب في عناوين/نصوص الموضوعات وعناوين الموارد بالمقررات النشطة. |
| `app/templates/student/quizzes.html` | قائمة الطالب مع البحث حسب الاختبار/المقرر والفلترة بالحالة، وزري Start/Resume. |
| `app/templates/student/quiz_attempt.html` | نموذج الإجابة لكل سؤال وأزرار التسليم والإيقاف، ومعلومات المؤقت والتقدم. |
| `app/templates/student/results.html` | نتائج الطالب الخاصة مع فلترة العنوان والحالة واحترام إخفاء الدرجات. |
| `app/templates/student/result_detail.html` | تفاصيل إجابة كل سؤال ودرجته والإجابة الصحيحة عند السماح بعرضها؛ تظهر رسالة إذا كانت النتيجة مخفية. |
| `app/templates/student/.gitkeep` | placeholder للمجلد. |

### 7.9 CSS وJavaScript

| الملف | وظيفته |
|---|---|
| `app/static/css/style.css` | ألوان التطبيق والثيم الفاتح/الداكن وتنسيق الـnavbar والـsidebar والبطاقات والجداول والنماذج والرسائل والحركات والاستجابة للشاشات. |
| `app/static/js/app.js` | تبديل الثيم وحفظه محليًا، ripple للأزرار، عدّادات أرقام إحصائية، إخفاء flash، إظهار كلمة المرور، وتفعيل tooltips. |
| `app/static/js/register_form.js` | يبدل ظهور حقل كود Admin عند تغيير نوع الحساب في نموذج التسجيل. |
| `app/static/js/question_form.js` | إضافة/حذف خيار MCQ وإعادة ترقيم الخيارات مع حد أدنى 2 وأقصى 6. |
| `app/static/js/quiz_timer.js` | عدّاد الاختبار، تقدم الإجابة، حفظ تلقائي عبر endpoint، منع التسليم قبل إكمال الإجابات، وإرسال إشارات timeout/hold بحسب عناصر الصفحة. |
| `app/static/.gitkeep`, `app/static/css/.gitkeep`, `app/static/js/.gitkeep` | placeholders لحفظ مجلدات الأصول حتى لو لم تكن فيها ملفات أخرى. |

### 7.10 Seed scripts وملفات البيانات

| الملف | وظيفته |
|---|---|
| `app/seeds/__init__.py` | Package marker. |
| `app/seeds/seed_users.py` | يضيف حسابات Admin/Students التجريبية ومعلوماتها. |
| `app/seeds/seed_courses.py` | يضيف عينة المقررات وحالاتها. |
| `app/seeds/seed_content.py` | يضيف الفصول والموضوعات والموارد التعليمية التجريبية. |
| `app/seeds/seed_questions.py` | يضيف أسئلة MCQ وTrue/False وخياراتها. |
| `app/seeds/seed_quizzes.py` | يربط الأسئلة بالمقررات ويضيف اختبارات العينة وإعداداتها. |
| `app/seeds/seed_attempts.py` | ينشئ محاولات/إجابات/درجات تاريخية للتجربة والعرض. |
| `app/seeds/seed_announcements.py` | يضيف إعلانات تجريبية منشورة أو Draft. |
| `app/seeds/.gitkeep` | placeholder للمجلد. |

### 7.11 الملفات الإضافية الفارغة `.gitkeep`

هذه الملفات لا تحتوي منطقًا؛ وجودها فقط يجعل Git يحتفظ بمجلد فارغ:

- `database/.gitkeep`
- `app/blueprints/admin_bp/.gitkeep`
- `app/blueprints/student_bp/.gitkeep`
- `app/core/.gitkeep`
- `app/models/.gitkeep`
- `app/repositories/.gitkeep`
- `app/seeds/.gitkeep`
- `app/services/.gitkeep`
- `app/static/.gitkeep`
- `app/static/css/.gitkeep`
- `app/static/js/.gitkeep`
- `app/templates/.gitkeep`
- `app/templates/admin/.gitkeep`
- `app/templates/student/.gitkeep`
- `app/utils/.gitkeep`
- `tests/.gitkeep`

### 7.12 وثائق المراجعة والأدلة

الوثائق التالية تساعد على مراجعة المشروع لكنها ليست كلها وثائق تسليم معتمدة. بعض صفحاتها تسجل لقطة/فرع/Commit تاريخي سابق؛ اقرأ عنوانها وتاريخها وسياقها قبل اعتبارها حالة حديثة.

| الملف | ما الذي يشرحه؟ |
|---|---|
| `docs/PROJECT_GUIDE_AR.md` | هذا الدليل نفسه: بنية المشروع ومساراته وشرح ملفات المستودع. |
| `docs/ACCEPTANCE_TEST_UPDATE.md` | ملخص أدلة اختبارات focused لملكية المحاولات وقيودها وحدود التحقق اليدوي. |
| `docs/CORE_COMPLIANCE_REVIEW.md` | مراجعة متطلبات المقرر الأساسية وماذا هو موجود أو جزئي أو غير متحقق. |
| `docs/DESIGN_REVIEW.md` | ملاحظات مسارات الكود الحالية والفجوات المتبقية بين الكود وتصميم Phase 3. |
| `docs/MANUAL_VERIFICATION_CHECKLIST.md` | خطوات اختبار يدوية للنشر والـDocker والاستمرارية والأداء وقابلية الاستخدام؛ القائمة بروتوكول وليست دليل نجاح. |
| `docs/MVC_DESIGN_REVIEW.mmd` | مصدر Mermaid لمخطط فئات/مسارات MVC مختار؛ مراجعة وليست ادعاء أنها UML نهائية كاملة. |
| `docs/NFR_EVIDENCE_REVIEW.md` | تقييم أنواع أدلة NFR وحدودها وما لم يتم اختباره. |
| `docs/NFR_EVIDENCE_UPDATE.md` | تحديث مراجعة أدلة NFR وخطة استكمالها، لا شهادة قبول. |
| `docs/PHASE3_CURRENT_DESIGN_COMPARISON.md` | مقارنة أسماء/مسارات المخططات الستة في Phase 3 القديمة مع الكود الجاري. |
| `docs/PHASE4_TRACEABILITY_REVIEW.md` | جدول ربط FR-01–FR-20 بالكود والاختبارات كوثيقة مراجعة حالية/تاريخية. |
| `docs/PROJECT_VS_COURSE_REPORT_AR.md` | تقرير عربي يقارن الحالة وملخص متطلبات المقرر والبونص بحسب مصدر سابق؛ لا يستبدل دليل المقرر الأصلي. |
| `docs/REPRESENTATIVE_REVIEW_STATUS.md` | يسجل حالة مراجعة ممثل المشروع للمواد التي يحددها الملف، وليس موافقة مدرس أو عضو فريق آخر. |
| `docs/TEAM_DETAILS_REVIEW.md` | بيانات فريق ذكرها الممثل مع إشارات إلى الحقول التي لم تُتحقق. تعامل معها باعتبارها معلومات مراجعة. |
| `docs/TEAM_RESPONSIBILITY_EVIDENCE.md` | سجل تاريخي لتوزيع المسؤوليات وأدلة GitHub مع تنبيه أن assignment أو رفع ملف لا يثبت التأليف الفردي. |
| `docs/USER_MANUAL_TEST_EVIDENCE.md` | ما قال المستخدم إنه اختبره يدويًا وما بقي بلا سجل قبول مستقل. |
| `docs/VERIFICATION_UPDATE.md` | ملخص تحقق/اختبارات سابق وحدودها وخطوات مراجعة لازمة. |
| `docs/evidence/local_latency.json` | قياسات محلية متسلسلة على Flask `test_client` ببيانات اصطناعية؛ الملف نفسه يصرح أنها ليست اختبار تحميل أو قبول NFR-01. |
| `docs/drafts/CORE_FINAL_REPORT_REVIEW_DRAFT.pdf` | مسودة مراجعة تقرير النواة؛ ليس تقريرًا نهائيًا معتمدًا. |
| `docs/drafts/PHASE3_DESIGN_UPDATED_REVIEW.pdf` | نسخة مراجعة من Phase 3 الأصلية مع صفحات تصحيح/ملاحظات؛ لا تستبدل مراجعة الفريق. |
| `docs/drafts/PHASE4_TRACEABILITY_REVIEW_DRAFT.pdf` | مسودة PDF مختصرة لربط المتطلبات بالكود. |
| `docs/drafts/PHASE5_TEAM_REVIEW_NOT_SUBMISSION.pdf` | مسودة مراجعة Phase 5 معلّمة أنها ليست تسليمًا نهائيًا. |
| `docs/drafts/TEAM_WORKLOAD_REVIEW_DRAFT.pdf` | ملحق مراجعة للأدوار/عبء العمل؛ لا يثبت قبول كل عضو أو نسبة مساهمة. |
| `docs/drafts/SRS_v2.0_REVIEW.md` | مسودة v2 تضيف FR-21–FR-25 إلى baseline وتربط الإضافات بالكود؛ نسخة مراجعة وليست SRS معتمدة. |
| `docs/drafts/PHASE3_SDD_v2.0_REVIEW.md` | مراجعة تصميم Phase 3 فيها مخطط class وsequence من Mermaid لتدفقات التطبيق الحالية وإضافات v2. |
| `docs/drafts/BONUS_REPORT_v2.0_REVIEW.md` | مسودة تجمع ميزات v2 والأنماط والاختبارات والقيود؛ هيكلها لم يطابق قالب PDF رسمي داخل هذا checkout. |

### 7.13 Scripts ومجلد الاختبارات

| الملف | وظيفته |
|---|---|
| `scripts/benchmark_core.py` | ينفذ قياسًا محليًا متسلسلًا لعينة طلبات؛ لا يمثل حملًا حقيقيًا على شبكة أو قبول الأداء. |
| `scripts/create_phase3_review.py` | ينشئ PDF مراجعة لملف Phase 3 الأصلي بإضافة صفحات ملاحظات؛ يحتاج PyMuPDF، ولا يعدّل PDF الأصل مباشرة. |
| `tests/__init__.py` | Package marker للاختبارات. |
| `tests/conftest.py` | Fixtures لإنشاء Flask app وقاعدة SQLite مؤقتة ومستخدم Admin/Student/Inactive، وعمل clients مسجلين للدخول. |
| `tests/helpers.py` | أدوات بناء اختبار/أسئلة وإجابات ومحاولات وإضافة طالب آخر لتجارب التكامل. |
| `tests/test_announcements.py` | نشر/قراءة/تعديل/حذف الإعلانات والتحقق من عدم كشف Draft أو صلاحيات الطالب. |
| `tests/test_attempt_ownership_evidence.py` | اختبار وصول طالب آخر إلى محاولة حية/التعديل عليها، ومنع الحفظ الجزئي عند وجود إجابة خاطئة. |
| `tests/test_attempt_route_regression.py` | انحدارات route للإيقاف المؤقت ولرسائل المحاولة المنتهية. |
| `tests/test_attempts.py` | بدء المحاولات والحفظ والتسليم والدرجة والحدود والوقت والملكية. |
| `tests/test_auth.py` | الدخول والخروج والتسجيل والأدوار والجلسات ورسائل بيانات الدخول. |
| `tests/test_bonus_search.py` | تكامل FR-21–FR-25: بحث المقرر/المحتوى/الاختبار/النتيجة/الإعلان وصلاحياته. |
| `tests/test_concurrent_attempts.py` | تجربة بدءين متزامنين لمحاولة الاختبار من جلستين SQLite. |
| `tests/test_content.py` | ترتيب الفصول والموضوعات وإنشاء الموارد وفتح PDF/URL والحدود والصلاحيات. |
| `tests/test_content_security_regression.py` | رفض روابط غير سليمة/بيانات اعتماد داخل URL، والتحقق من عدم حذف ملف خارج مجلد uploads أو اتباع symlink. |
| `tests/test_content_transaction_regression.py` | اختبار تنظيف ملفات PDF الجديدة إذا فشل commit عند الإنشاء أو الاستبدال. |
| `tests/test_controllers.py` | يثبت أن routes محددة تستدعي services بدل وضع منطق البيانات داخل controller. |
| `tests/test_core_nfr_evidence.py` | أدلة مركزة لـCSRF وصلاحية Admin وقيود foreign key وبقاء نتيجة بعد إعادة تشغيل التطبيق. |
| `tests/test_courses.py` | إنشاء/تعديل/حذف المقررات والتحقق من أن الطالب يرى النشطة فقط. |
| `tests/test_error_handling.py` | التحقق من 404 ورسائل validation وصفحة 500 غير الكاشفة للتفاصيل. |
| `tests/test_factory.py` | أنواع `RepositoryFactory` وإرجاع Repository صحيح والتعامل مع الاسم غير المعروف. |
| `tests/test_grading_strategies.py` | اختيار Strategy حسب النوع وصحة MCQ وTrue/False ورفض نوع غير مدعوم. |
| `tests/test_hold.py` | حفظ الإجابات والإيقاف/الاستكمال والتسليم؛ ويتحقق أيضًا من إضافة عمود `paused_at` عند ترقية قاعدة قديمة. |
| `tests/test_integration_users.py` | مسارات تكامل تجمع controller/service/factory/repository في صفحات مختارة. |
| `tests/test_models.py` | إنشاء النماذج والعلاقات وحساب نقاط الاختبار من أسئلته. |
| `tests/test_production_config.py` | رفض الأسرار الافتراضية/الفارغة في production والتحقق من خصائص cookies الآمنة. |
| `tests/test_question_history_regression.py` | منع تعديل سؤال استُخدم في محاولة مع السماح بتعديل سؤال لم تتم محاولته. |
| `tests/test_question_start_race.py` | تزامن تعديل سؤال مع بدء اختبار مربوط به. |
| `tests/test_questions.py` | إنشاء/تعديل/حذف أسئلة MCQ وTrue/False وبحث البنك وحماية المفتاح. |
| `tests/test_quiz_availability_race.py` | التأكد من إعادة فحص نشر الاختبار/نشاط المقرر بعد قفل البدء. |
| `tests/test_quiz_delete_start_race.py` | ترتيب تزامن حذف الاختبار مع بدء محاولة. |
| `tests/test_quiz_start_edit_race.py` | ترتيب تعديل إعداد الاختبار مع بدء المحاولة. |
| `tests/test_quizzes.py` | بناء الاختبار والتحقق من الأسئلة والنقاط والنشر والحذف وحدود الأسئلة بعد المحاولة. |
| `tests/test_repositories.py` | اختبارات مباشرة لعمليات Repository والاستعلامات الأساسية. |
| `tests/test_resource_access_adapters.py` | تحويل URL الخارجي إلى redirect، رفض URL المخزن غير السليم، ورفض نوع resource غير مدعوم. |
| `tests/test_results.py` | إظهار/إخفاء النتائج وملكية الطالب وإطلاق Admin للفئات/الإحصاءات. |
| `tests/test_schema_alignment.py` | يقارن مخطط SQLite الموثق مع ORM في أسماء الجداول والأعمدة وأنواعها وخصائصها الأساسية والمفاتيح الأجنبية والفهارس الفريدة؛ لا يقارن كل قيود `CHECK` أو إعدادات العلاقات في ORM. |
| `tests/test_seed.py` | يختبر أن seed يضيف البيانات مرة واحدة ولا يعيد بناءها فوق بيانات موجودة. |
| `tests/test_singleton.py` | يختبر سلوك Singleton لـ`DatabaseConnection` ومشاركته كائنات Flask-SQLAlchemy. |
| `tests/test_ui.py` | يختبر عناصر UI الرئيسية وملفات static والصفحات وأجزاء لوحة المعلومات. |
| `tests/test_users.py` | إنشاء الطالب وhash كلمة المرور وتكرار البريد والتعديل والتعطيل والجلسات. |
| `tests/.gitkeep` | placeholder للحفاظ على مجلد الاختبارات لو أزيلت الملفات لاحقًا. |

### 7.14 ملفات PDF المرجعية

ملفات PDF ليست Python modules، لكنها جزء من مواد المشروع:

- `CSAI203_Phase3_Design_Document_Flask.pdf`: تصميم Phase 3 الأصلي.
- `Online_Quiz_LMS_SRS_and_Design_Specification.pdf`: ملف SRS/Design مرجعي مجمّع.
- `Phase 2.pdf`: وثيقة Phase 2 منفصلة.
- ملفات `docs/drafts/*.pdf`: نُسخ مراجعة موجودة تحت `drafts`؛ لا تتعامل معها كنسخ Moodle/تسليم نهائية دون مطابقتها مع ملف التسليم الفعلي.

## 8. ملاحظات وحدود التحقق

1. `run.py` للتطوير ويشغّل Debug ويضيف بيانات مثال؛ الإنتاج يبدأ من `wsgi.py`/`ProductionConfig` أو Docker مع أسرار وvolume مضبوطين.
2. لا يوجد تسجيل بريد أو SSO أو نظام محادثة/منتدى؛ لا تفترض وجود خدمات خارج النطاق الموصوف في الكود.
3. بعض ملفات `docs/` تقارير مراجعة تاريخية وتذكر commits أو أفرع أقدم؛ هي ليست سجلًا لحظيًا لحالة الفرع الحالي.
4. FR-14 في وثيقة SRS الأصلية يتضمن فترات إتاحة زمنية. نموذج `Quiz` الحالي لا يحتوي حقلي بداية/نهاية؛ لذلك لا نصف هذا الجزء كميزة مكتملة.
5. الاختبار المحلي أو تقرير تغطية لا يساوي اختبار نشر Docker/TLS/استعادة backup أو دراسة مستخدمين أو قبول NFR رسمي.
6. `docs/drafts/SRS_v2.0_REVIEW.md`, `PHASE3_SDD_v2.0_REVIEW.md`, و`BONUS_REPORT_v2.0_REVIEW.md` مسودات عمل موجودة في `drafts`. استعملها كبداية لفهم العمل، لا كبديل آلي عن المستند الرسمي أو قرار الفريق.
