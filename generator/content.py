"""Everything the profile says lives in this file. Edit it, then run:

    pip install pillow
    python3 generator/build.py

Three languages are built, nothing else: English (README.md), Arabic (README.ar.md), Turkish (README.tr.md).

How the file is organised
    SITE        links and contact details
    ACTIVITY    GitHub statistics settings (section 06)
    PROJECTS    language-neutral project data (add a project here, then add its texts under LANGS[..]["projects"])
    SKILLS      skill categories (only technologies backed by real projects or experience)
    EXPLORING   topics currently being learned (language-neutral keys; names are translated under LANGS)
    LANGS       every visible word, per language

Rule for this file: only facts that are verified. Anything optional that is still unconfirmed is None
and is simply not shown (see the TODO notes).
"""

SITE = dict(
    name="Azza Almousli",
    github_user="Azzaalmousli",
    github="https://github.com/Azzaalmousli",
    github_txt="github.com/Azzaalmousli",
    linkedin_url="https://www.linkedin.com/in/azaa-almousli-4227872b8",
    linkedin_txt="linkedin.com/in/azaa-almousli",
    email="azzamousli123@gmail.com",
)

# GitHub statistics (section 06). The snake comes from .github/workflows/snake.yml (branch "output").
# The three cards are rendered by public services; if a service is down the README still reads fine
# (alt text + the link line under the cards). Set a key to False to hide it.
ACTIVITY = dict(
    snake=True,
    stats=True,
    top_langs=True,
    contribution_graph=True,
    langs_count=6,
    colors=dict(bg="231952", title="ffb3e6", text="fff4ff", icon="b99ae0", line="b99ae0", point="fff4ff"),
)

# ---------------------------------------------------------------- projects
# featured=True  -> big banner + full case study. featured=False -> compact banner + short case study.
# tags: chips on the banner. tech: full list in the case study.
# icons: names from generator/icons/ used for the banner illustration (an illustration, not a screenshot).
# role / challenges / learned: TODO(Azza) - fill these per language under LANGS[..]["projects"][id]
# to show them; while they are missing they are not shown.
PROJECTS = [
    dict(id="aerosmart", n="01", title="AeroSmart", repo="aerosmart-airline-reservation", featured=True,
         tags=["React", "Flask", "MySQL"], icons=["mdi-send", "mdi-database"],
         tech="React · Vite · JavaScript · Python · Flask · MySQL · REST · Swagger"),
    dict(id="movie", n="02", title="Movie Recommendation", repo="movie-recommendation-ml", featured=True,
         tags=["Python", "Scikit-learn", "Streamlit"], icons=["mdi-brain", "simple-python"],
         tech="Python · Scikit-learn · Pandas · NumPy · Streamlit · Jupyter"),
    dict(id="mlops", n="03", title="MLOps CI/CD Pipeline", repo="mlops-cicd-pipeline", featured=True,
         tags=["FastAPI", "Docker", "GitHub Actions"], icons=["simple-docker", "simple-github"],
         tech="Python · FastAPI · Uvicorn · Pytest · Flake8 · Docker · GitHub Actions"),
    dict(id="fashion", n="04", title="Fashion-MNIST CNN", repo="fashion-mnist-cnn", featured=True,
         tags=["TensorFlow", "Keras", "CNN"], icons=["mdi-chip", "simple-python"],
         tech="Python · TensorFlow · Keras · NumPy · Scikit-learn · Matplotlib · Seaborn · Jupyter"),
    dict(id="hotel", n="05", title="Hotel Reservation System", repo="hotel-reservation-system", featured=False,
         tags=["Flask", "MySQL", "Auth"], icons=["mdi-database", "mdi-account"],
         tech="Python · Flask · MySQL · Jinja2 · HTML · CSS"),
    dict(id="chat", n="06", title="Java Network Chat Room", repo="java-network-chat-room", featured=False,
         tags=["Java", "Sockets", "Swing"], icons=["fa-java", "mdi-email-outline"],
         tech="Java · TCP Sockets · Multithreading · Swing · NetBeans"),
]

# ---------------------------------------------------------------- skills
# category key -> list of (label, icon file or None, brand colour, link). A link starting with repo: points to that repository of mine
# (a project that demonstrates the skill); the others go to the official documentation.  The colour is the technology's own brand colour.
# "py" and "java" are two-tone gradients defined in build.py. icon None -> hexagon monogram / glyph (no official logo).
SKILLS = [
    ("lang", [("Python", "simple-python", "py", "https://docs.python.org/3/"), ("Java", "fa-java", "java", "https://docs.oracle.com/en/java/"),
              ("C++", "simple-cplusplus", "#3d8fd1", "https://en.cppreference.com/"), ("JavaScript", "simple-javascript", "#f7df1e", "https://developer.mozilla.org/docs/Web/JavaScript"),
              ("SQL", "mdi-database", "#7cc4ff", "repo:hotel-reservation-system")]),
    ("web", [("React", "simple-react", "#61dafb", "https://react.dev/"), ("Flask", "simple-flask", "#f2f2f2", "https://flask.palletsprojects.com/"),
             ("FastAPI", "simple-fastapi", "#05b3a3", "https://fastapi.tiangolo.com/"), ("HTML/CSS", "simple-html5", "#e34f26", "https://developer.mozilla.org/docs/Learn_web_development"),
             ("REST APIs", "simple-swagger", "#85ea2d", "repo:aerosmart-airline-reservation"), ("Vite", "simple-vite", "#a78bfa", "https://vite.dev/"),
             ("Jinja", "simple-jinja", "#ff9fd8", "https://jinja.palletsprojects.com/")]),
    ("ai", [("Scikit-learn", "simple-scikitlearn", "#f7931e", "https://scikit-learn.org/stable/"), ("TensorFlow", "simple-tensorflow", "#ff6f00", "https://www.tensorflow.org/"),
            ("Keras", "simple-keras", "#ff4a4a", "https://keras.io/"), ("Pandas", "simple-pandas", "#e70488", "https://pandas.pydata.org/docs/"),
            ("NumPy", "simple-numpy", "#4dabcf", "https://numpy.org/doc/"), ("Streamlit", "simple-streamlit", "#ff4b4b", "https://docs.streamlit.io/")]),
    ("data", [("MySQL", "simple-mysql", "#5b9bd5", "https://dev.mysql.com/doc/"), ("Stored procedures & triggers", None, "#ffb3e6", "repo:aerosmart-airline-reservation"),
              ("Jupyter", "simple-jupyter", "#f37626", "https://docs.jupyter.org/")]),
    ("ops", [("Docker", "simple-docker", "#2496ed", "https://docs.docker.com/"), ("GitHub Actions", "simple-githubactions", "#2088ff", "repo:mlops-cicd-pipeline"),
             ("Pytest", "simple-pytest", "#0a9edc", "https://docs.pytest.org/"), ("Flake8", None, "#ffd98a", "https://flake8.pycqa.org/"),
             ("Git", "simple-git", "#f05032", "https://git-scm.com/doc"), ("VS Code", "mdi-microsoft-visual-studio-code", "#2fa1ec", "https://code.visualstudio.com/docs")]),
]

# topics being learned / built with. Order = order on the page.
EXPLORING = ["ml", "mlops", "fullstack", "nlp", "llm", "genai", "cv"]

# Timeline facts. TODO(Azza): confirm the internship dates and tasks, then fill `dates` (and later add `tasks`).
TIMELINE = dict(
    graduation_year="2027",          # expected; the start year is intentionally left out until confirmed
    internship_dates=None,           # e.g. "Summer 2025" - None = not shown
)

# Hero: "embedded" = the animated GIF lives inside assets/hero.svg with the name written over the scene (preferred).
#       "banner"   = fallback layout: GIF in a window frame with the name banner under it (use it if GitHub ever fails to animate the embedded GIF).
HERO = dict(mode="embedded", encoding="frames")   # encoding: "frames" (9 JPEG frames, smaller) or "gif" (the original GIF embedded)

LANGS = {}

# ================================================================ ENGLISH
LANGS["en"] = dict(
    term_exploring="NLP  ·  LLMs  ·  Generative AI  ·  Computer Vision", cases="Case Studies", inventory_title="Skills Inventory", exp_chip="Internship",
    traits=["Developer", "Problem Solver", "Lifelong Learner", "Dreamer"],
    rtl=False, file="README.md", switch_label="English",
    tagline="Software Engineering Student", subline="SWE + MIS  |  AI & Machine Learning",
    term_role="Software Engineering Student · SWE + MIS", term_interests="AI/ML  ·  software development",
    nav=dict(about="About", projects="Projects", skills="Skills",
             activity="GitHub Activity", exploring="Exploring", contact="Contact"),
    cta=dict(projects="View Projects", github="GitHub Profile", contact="Get in Touch"),
    head=dict(about=("About", "A short introduction"),
              projects=("Featured Projects", "Six projects, from machine learning to full-stack"), skills=("Skills", "Only what my projects use"),
              activity=("GitHub Activity", "Contributions, stats and languages"), exploring=("Currently Exploring", "What I'm learning right now"), contact=("Let's Connect", "Collaboration, opportunities or a tech chat")),
    sheet_tab="Character Sheet",
    sheet=[("University", "İstinye University"), ("Major", "Software Engineering + MIS"), ("Graduation", "Expected 2027"),
           ("Experience", "Web programming internship, Technia Systems İç ve Dış Ticaret"), ("Focus", "AI, ML and software development"), ("Location", "Istanbul, Türkiye"), ("Languages", "Arabic, English, Turkish")],
    about=["My projects so far include a full-stack airline booking system, a movie recommender, an image classifier and a CI/CD pipeline. I'm especially drawn to machine learning and AI."],
    lbl=dict(view_repo="View Repository", more="open case study", purpose="Purpose", arch="Architecture", features="Features", highlights="Highlights",
             role="My role", challenges="Challenges", learned="What I learned", tech="Tech", source="Source code"),
    projects=dict(
        aerosmart=dict(desc="Airline booking system: search, book, cancel and pay for flights, plus an AI assistant that interprets user intent. React front end, Flask REST API, MySQL with stored procedures.",
            tagline="Full-stack airline reservation system with an AI intent assistant.",
            purpose="A web app where users search flights, book and cancel reservations, view itineraries and pay, backed by a MySQL schema that carries a lot of the logic.",
            arch="React (Vite) front end → Flask REST API (auth, flights, reservations, AI, payments) → MySQL.",
            features=["Registration, login and flight search by departure, destination and date", "Reservations, ticket generation, itinerary management, cancellation and payment processing",
                      "Database logic in stored procedures, functions, triggers, views and transactions", "Swagger API documentation, system health monitoring and an AI assistant that interprets user intent"],
            highlights=["8 documented REST endpoints", "Screenshots of search, itinerary, checkout and the API docs are in the repository"]),
        movie=dict(desc="Movie recommender built by a team of three for a Machine Learning course. Compares six models with TF-IDF features and leave-one-out validation; Top-N results in a Streamlit app.",
            tagline="Personalized movie recommender comparing six regression models.",
            purpose="Generates personalized movie recommendations from a user's own train and test data, then lets you explore the results in a Streamlit app.",
            arch="Data collection → preprocessing and EDA → feature engineering → model training and evaluation → Streamlit app.",
            features=["Six models: KNN, SVR, Ridge, Random Forest, Extra Trees and Gradient Boosting", "TF-IDF and multi-label encoding for genres, directors and actors",
                      "Evaluation with MSE, RMSE and leave-one-out cross-validation", "Configurable hyperparameters, adjustable feature weights and Top-N recommendations"],
            highlights=["Team project: built by three students for a Machine Learning course", "Sample user data and screenshots are included in the repository"]),
        mlops=dict(desc="FastAPI service behind a full CI pipeline: every push runs Pytest, Flake8 and a Docker build, then smoke-tests /predict. The API is a deterministic demo, not a trained model.",
            tagline="FastAPI service with a full CI pipeline: tests, lint, Docker and a smoke test.",
            purpose="A small demonstration of an automated CI/CD workflow. The API is a demo (deterministic feature hashing), not a trained model.",
            arch="On every push to main: install → Pytest → Flake8 → Docker build → run the container → smoke test /predict. A failing step stops the pipeline.",
            features=["GET /predict returns a deterministic bucket using MD5 feature hashing, with input validation", "Unit tests for determinism, value range and invalid bucket counts",
                      "Containerized with Docker and exercised end to end inside the pipeline"],
            highlights=["Fail-fast pipeline: any failing step stops the line"]),
        fashion=dict(desc="Compares a simple CNN (about 225K parameters) with a VGG-like CNN (about 871K) on Fashion-MNIST: 90.32% vs 91.61% test accuracy, with confusion matrices and training curves.",
            tagline="Simple CNN versus VGG-like CNN on Fashion-MNIST.",
            purpose="Compares how network depth and complexity affect accuracy when classifying 10 categories of clothing images.",
            arch=None,
            features=["60,000 training and 10,000 test images (28×28 grayscale), normalized and one-hot encoded", "Simple CNN (about 225K parameters) versus VGG-like CNN (about 871K)",
                      "Evaluation with precision, recall, F1, confusion matrices and training curves"],
            highlights=["Test accuracy: 90.32% (Simple CNN) and 91.61% (VGG-like CNN)", "Trade-off: the deeper model is more accurate but larger and slower to train"]),
        hotel=dict(desc="Hotel reservation system with guest and admin roles: guests search rooms by date and book, admins manage bookings. A MySQL schema with constraints and triggers prevents overlaps.",
            tagline="Flask and MySQL hotel booking with guest and admin roles.",
            purpose="Guests search rooms by date and book them; admins manage reservations. Overlapping bookings are prevented.",
            arch=None,
            features=["Registration, login and session-based authentication", "Room search by check-in and check-out dates, with room types and prices",
                      "Role-based admin dashboard that can create reservations for guests", "MySQL schema with constraints, indexes, triggers, scheduled events and an ER model"],
            highlights=["Transaction-based reservation creation"]),
        chat=dict(desc="Concurrent multi-client TCP chat with Swing client and server interfaces. A producer-consumer design with worker threads handles login, real-time broadcast and active-user tracking.",
            tagline="Multi-client TCP chat with Swing interfaces and a producer-consumer core.",
            purpose="A concurrent client-server chat: one handler thread per user, a shared buffer, and a dispatcher with worker threads.",
            arch=None,
            features=["Multiple clients with login, real-time broadcasting and active-user tracking", "Server window to start and stop the server, kick a user or disconnect everyone",
                      "Swing interfaces for both client and server"],
            highlights=["Concepts used: multithreading, thread synchronization, producer-consumer pattern"]),
    ),
    skill_cat=dict(lang="Programming Languages", web="Web Development", ai="AI & Machine Learning", data="Data & Databases", ops="MLOps & Dev Tools"),
    skill_labels={"Stored procedures & triggers": "Procedures & triggers"},
    exploring_note="Learning in progress. Not claiming expertise.",
    exploring=dict(ml=("Machine Learning", "Building with it in projects"), mlops=("MLOps", "CI/CD, Docker and testing"), fullstack=("Full-Stack Development", "React, Flask and MySQL"),
                   nlp=("Natural Language Processing", "Exploring"), llm=("Large Language Models", "Exploring"), genai=("Generative AI", "Exploring"), cv=("Computer Vision", "Exploring")),
    activity=dict(snake_alt="Contribution snake: my GitHub contribution graph as a snake eating the contributions",
                  stats_alt="GitHub stats card for Azzaalmousli", langs_alt="Most used languages on GitHub for Azzaalmousli",
                  graph_alt="GitHub contribution activity graph for Azzaalmousli"),
    motto="Better code. Brighter future.", lv="Lv.", about_tab="About Me", board_title="Quest Board", new_tag="NEW QUEST", thanks="Thanks for visiting!",
    act=dict(snake="Contribution Snake", stats="Stats & Top Languages", graph="Contribution Graph", more="See everything on my GitHub profile"),
    footer="Code. Learn. Build. Grow.",
    alt_hero="Animated pixel-art room: Azza coding on her laptop at night with headphones on, a white cat beside her, blinking and typing.",
    alt_term="Terminal intro: whoami prints Azza Almousli, role is Software Engineering Student, SWE plus MIS, interests are AI, machine learning and software development.",
    contact_alt="Contact", back="Back to top",
)

# ================================================================ TURKISH
LANGS["tr"] = dict(
    term_exploring="NLP  ·  BDM'ler  ·  Üretken YZ  ·  Bilgisayarlı Görü", cases="Vaka Çalışmaları", inventory_title="Beceri Envanteri", exp_chip="Staj",
    traits=["Geliştirici", "Problem Çözücü", "Hayat Boyu Öğrenen", "Hayalperest"],
    rtl=False, file="README.tr.md", switch_label="Türkçe",
    tagline="Yazılım Mühendisliği Öğrencisi", subline="SWE + MIS  |  Yapay Zekâ ve Makine Öğrenmesi",
    term_role="Yazılım Mühendisliği Öğrencisi · SWE + MIS", term_interests="Yapay zekâ/ML  ·  yazılım geliştirme",
    nav=dict(about="Hakkımda", projects="Projeler", skills="Beceriler",
             activity="GitHub Etkinliği", exploring="Keşfettiklerim", contact="İletişim"),
    cta=dict(projects="Projeleri Gör", github="GitHub Profilim", contact="İletişime Geç"),
    head=dict(about=("Hakkımda", "Kısa bir tanışma"),
              projects=("Öne Çıkan Projeler", "Makine öğrenmesinden full-stack'e altı proje"), skills=("Beceriler", "Yalnızca projelerimde kullandıklarım"),
              activity=("GitHub Etkinliği", "Katkılar, istatistikler ve diller"), exploring=("Şu An Keşfettiklerim", "Şu sıralar öğrendiğim konular"), contact=("İletişime Geçelim", "İş birliği, fırsatlar ya da bir teknoloji sohbeti için")),
    sheet_tab="Karakter Kartı",
    sheet=[("Üniversite", "İstinye Üniversitesi"), ("Bölüm", "Yazılım Müh. + Yönetim Bilişim"), ("Mezuniyet", "Beklenen: 2027"),
           ("Deneyim", "Web programlama stajı, Technia Systems İç ve Dış Ticaret"), ("Odak", "YZ, ML ve yazılım geliştirme"), ("Konum", "İstanbul, Türkiye"), ("Diller", "Arapça, İngilizce, Türkçe")],
    about=["Şimdiye kadarki projelerim arasında uçtan uca bir uçak rezervasyon sistemi, bir film öneri sistemi, bir görüntü sınıflandırıcı ve bir CI/CD hattı var. En çok makine öğrenmesi ve yapay zekâ ilgimi çekiyor."],
    lbl=dict(view_repo="Depoyu Görüntüle", more="vaka çalışmasını aç", purpose="Amaç", arch="Mimari", features="Özellikler", highlights="Öne çıkanlar",
             role="Rolüm", challenges="Zorluklar", learned="Öğrendiklerim", tech="Teknolojiler", source="Kaynak kod"),
    projects=dict(
        aerosmart=dict(desc="Uçak rezervasyon sistemi: uçuş arama, rezervasyon, iptal ve ödeme; kullanıcının niyetini anlayan bir yapay zekâ asistanı. React arayüzü, Flask REST API, saklı yordamlı MySQL.",
            tagline="Yapay zekâ destekli niyet asistanı olan, uçtan uca uçak rezervasyon sistemi.",
            purpose="Kullanıcıların uçuş aradığı, rezervasyon yapıp iptal ettiği, yolculuk planını görüntüleyip ödeme yaptığı bir web uygulaması. İşin büyük kısmını MySQL şeması üstleniyor.",
            arch="React (Vite) arayüzü → Flask REST API (kimlik doğrulama, uçuşlar, rezervasyonlar, yapay zekâ, ödemeler) → MySQL.",
            features=["Kayıt, giriş ve kalkış, varış ve tarihe göre uçuş arama", "Rezervasyon, bilet oluşturma, yolculuk planı yönetimi, iptal ve ödeme işlemleri",
                      "Saklı yordamlar, fonksiyonlar, tetikleyiciler, görünümler ve işlemlerle (transaction) veritabanı mantığı", "Swagger API belgeleri, sistem sağlığı izleme ve kullanıcının niyetini anlayan yapay zekâ asistanı"],
            highlights=["Belgelenmiş 8 REST uç noktası", "Arama, yolculuk planı, ödeme ve API belgelerinin ekran görüntüleri depoda yer alıyor"]),
        movie=dict(desc="Makine Öğrenmesi dersi için üç kişilik ekiple geliştirilen film öneri sistemi. Altı modeli TF-IDF özellikleri ve LOOCV ile karşılaştırır; ilk N öneri Streamlit uygulamasında.",
            tagline="Altı regresyon modelini karşılaştıran kişiselleştirilmiş film öneri sistemi.",
            purpose="Kullanıcının kendi eğitim ve test verisinden kişiselleştirilmiş film önerileri üretir; sonuçlar bir Streamlit uygulamasında incelenebilir.",
            arch="Veri toplama → ön işleme ve keşifsel veri analizi → özellik mühendisliği → model eğitimi ve değerlendirme → Streamlit uygulaması.",
            features=["Altı model: KNN, SVR, Ridge, Random Forest, Extra Trees ve Gradient Boosting", "Tür, yönetmen ve oyuncular için TF-IDF ve çoklu etiket kodlama",
                      "MSE, RMSE ve birini dışarıda bırak (LOOCV) çapraz doğrulamasıyla değerlendirme", "Ayarlanabilir hiperparametreler ve özellik ağırlıkları, ilk N öneri"],
            highlights=["Ekip projesi: Makine Öğrenmesi dersi için üç öğrenci geliştirdi", "Örnek kullanıcı verisi ve ekran görüntüleri depoda yer alıyor"]),
        mlops=dict(desc="Tam bir CI hattının arkasındaki FastAPI servisi: her push'ta Pytest, Flake8 ve Docker derlemesi çalışır, ardından /predict duman testi yapılır. API deterministik bir demodur, eğitilmiş model değildir.",
            tagline="Test, lint, Docker ve duman testiyle tam bir CI hattı olan FastAPI servisi.",
            purpose="Otomatik bir CI/CD iş akışının küçük bir gösterimi. API bir demo (deterministik özellik karma işlemi); eğitilmiş bir model değil.",
            arch="Her main push'unda: kurulum → Pytest → Flake8 → Docker derlemesi → konteyneri çalıştırma → /predict duman testi. Başarısız bir adım hattı durdurur.",
            features=["GET /predict, MD5 özellik karmasıyla deterministik bir kova numarası döndürür ve girdiyi doğrular", "Determinizm, değer aralığı ve geçersiz kova sayıları için birim testleri",
                      "Docker ile konteynerleştirilmiş; hat içinde uçtan uca çalıştırılıyor"],
            highlights=["Hızlı başarısız olan hat: başarısız her adım akışı durdurur"]),
        fashion=dict(desc="Fashion-MNIST'te basit CNN'i (~225 bin parametre) VGG benzeri CNN ile (~871 bin) karşılaştırır: test doğruluğu %90,32 ve %91,61; karışıklık matrisleri ve eğitim eğrileri.",
            tagline="Fashion-MNIST üzerinde basit CNN ile VGG benzeri CNN karşılaştırması.",
            purpose="Ağ derinliği ve karmaşıklığının, 10 kıyafet kategorisinin sınıflandırılmasında doğruluğu nasıl etkilediğini karşılaştırır.",
            arch=None,
            features=["60.000 eğitim ve 10.000 test görüntüsü (28×28 gri tonlama), normalize edilmiş ve one-hot kodlanmış", "Basit CNN (yaklaşık 225 bin parametre) ve VGG benzeri CNN (yaklaşık 871 bin)",
                      "Kesinlik, duyarlılık, F1, karışıklık matrisleri ve eğitim eğrileriyle değerlendirme"],
            highlights=["Test doğruluğu: %90,32 (basit CNN) ve %91,61 (VGG benzeri CNN)", "Denge: daha derin model daha doğru, ama daha büyük ve eğitimi daha yavaş"]),
        hotel=dict(desc="Misafir ve yönetici rolleriyle otel rezervasyon sistemi: misafirler tarihe göre oda arayıp rezervasyon yapar, yöneticiler rezervasyonları yönetir. Kısıtlamalı ve tetikleyicili MySQL şeması çakışmaları engeller.",
            tagline="Misafir ve yönetici rolleri olan Flask + MySQL otel rezervasyonu.",
            purpose="Misafirler tarihe göre oda arayıp rezervasyon yapar; yöneticiler rezervasyonları yönetir. Çakışan rezervasyonlar engellenir.",
            arch=None,
            features=["Kayıt, giriş ve oturum tabanlı kimlik doğrulama", "Giriş ve çıkış tarihine göre oda arama; oda tipleri ve fiyatlar",
                      "Misafirler adına rezervasyon oluşturabilen, role dayalı yönetici paneli", "Kısıtlamalar, indeksler, tetikleyiciler, zamanlanmış olaylar ve ER modeli olan MySQL şeması"],
            highlights=["İşlem (transaction) tabanlı rezervasyon oluşturma"]),
        chat=dict(desc="Swing arayüzlü istemci ve sunuculu eşzamanlı çok istemcili TCP sohbeti. Üretici-tüketici yapısı ve işçi iş parçacıkları; giriş, anlık yayın ve aktif kullanıcı takibi.",
            tagline="Swing arayüzlü ve üretici-tüketici çekirdekli çok istemcili TCP sohbeti.",
            purpose="Eşzamanlı bir istemci-sunucu sohbeti: kullanıcı başına bir işleyici iş parçacığı, ortak bir tampon ve işçi iş parçacıklarıyla çalışan bir dağıtıcı.",
            arch=None,
            features=["Giriş yapan birden çok istemci, anlık yayın ve aktif kullanıcı takibi", "Sunucuyu başlatıp durdurma, bir kullanıcıyı atma veya herkesin bağlantısını kesme penceresi",
                      "Hem istemci hem sunucu için Swing arayüzleri"],
            highlights=["Kullanılan kavramlar: çoklu iş parçacığı, iş parçacığı senkronizasyonu, üretici-tüketici deseni"]),
    ),
    skill_cat=dict(lang="Programlama Dilleri", web="Web Geliştirme", ai="Yapay Zekâ ve ML", data="Veri ve Veritabanları", ops="MLOps ve Geliştirici Araçları"),
    skill_labels={"Stored procedures & triggers": "Yordam ve tetikleyici"},
    exploring_note="Öğrenme sürüyor. Uzmanlık iddiam yok.",
    exploring=dict(ml=("Makine Öğrenmesi", "Projelerimde kullanıyorum"), mlops=("MLOps", "CI/CD, Docker ve test"), fullstack=("Full-Stack Geliştirme", "React, Flask ve MySQL"),
                   nlp=("Doğal Dil İşleme", "Keşfediyorum"), llm=("Büyük Dil Modelleri", "Keşfediyorum"), genai=("Üretken Yapay Zekâ", "Keşfediyorum"), cv=("Bilgisayarlı Görü", "Keşfediyorum")),
    activity=dict(snake_alt="Katkı yılanı: GitHub katkı grafiğimi yiyen bir yılan",
                  stats_alt="Azzaalmousli için GitHub istatistik kartı", langs_alt="Azzaalmousli'nin GitHub'da en çok kullandığı diller",
                  graph_alt="Azzaalmousli için GitHub katkı etkinliği grafiği"),
    motto="Daha iyi kod. Daha parlak bir gelecek.", lv="Sv.", about_tab="Hakkımda", board_title="Görev Panosu", new_tag="YENİ GÖREV", thanks="Ziyaretiniz için teşekkürler!",
    act=dict(snake="Katkı Yılanı", stats="İstatistikler ve Diller", graph="Katkı Grafiği", more="Her şeyi GitHub profilimde görün"),
    footer="Kodla. Öğren. Üret. Büyü.",
    alt_hero="Animasyonlu piksel sanat odası: Azza gece kulaklık takıp dizüstünde kod yazıyor, yanında beyaz bir kedi var; göz kırpıyor ve yazıyor.",
    alt_term="Terminal girişi: whoami komutu Azza Almousli yazar; rol Yazılım Mühendisliği Öğrencisi, SWE artı MIS; ilgi alanları yapay zekâ, makine öğrenmesi ve yazılım geliştirme.",
    contact_alt="İletişim", back="Başa dön",
)

# ================================================================ ARABIC
LANGS["ar"] = dict(
    term_exploring="معالجة اللغة  ·  LLMs  ·  الذكاء التوليدي  ·  الرؤية الحاسوبية", cases="دراسات الحالة", inventory_title="قائمة المهارات", exp_chip="تدريب",
    traits=["مطوّرة", "تحلّ المشكلات", "متعلّمة دائمة", "حالمة"],
    rtl=True, file="README.ar.md", switch_label="العربية",
    tagline="طالبة هندسة برمجيات", subline="هندسة البرمجيات + نظم المعلومات  |  الذكاء الاصطناعي وتعلّم الآلة",
    term_role="طالبة هندسة برمجيات · SWE + MIS", term_interests="الذكاء الاصطناعي/ML  ·  تطوير البرمجيات",
    nav=dict(about="نبذة", projects="المشاريع", skills="المهارات",
             activity="نشاط GitHub", exploring="أستكشف حاليًا", contact="تواصل"),
    cta=dict(projects="تصفّح المشاريع", github="حسابي على GitHub", contact="تواصل معي"),
    head=dict(about=("نبذة", "تعريف مختصر"),
              projects=("مشاريع مميزة", "ست مشاريع بين تعلّم الآلة والتطوير المتكامل"), skills=("المهارات", "فقط ما تستخدمه مشاريعي"),
              activity=("نشاط GitHub", "المساهمات والإحصاءات واللغات"), exploring=("أستكشف حاليًا", "ما أتعلمه هذه الأيام"), contact=("لنتواصل", "للتعاون أو الفرص أو دردشة تقنية")),
    sheet_tab="بطاقة الشخصية",
    sheet=[("الجامعة", "جامعة إستينيا"), ("التخصص", "هندسة البرمجيات + MIS"), ("التخرج", "المتوقع: 2027"),
           ("الخبرة", "تدريب في برمجة الويب لدى Technia Systems İç ve Dış Ticaret"), ("الاهتمام", "الذكاء الاصطناعي وتعلّم الآلة وتطوير البرمجيات"), ("الموقع", "إسطنبول، تركيا"), ("اللغات", "العربية، الإنجليزية، التركية")],
    about=["من مشاريعي حتى الآن: نظام متكامل لحجز الطيران، ونظام توصية للأفلام، ومصنِّف للصور، وخط CI/CD. يشدّني تعلّم الآلة والذكاء الاصطناعي أكثر من غيرهما."],
    lbl=dict(view_repo="عرض المستودع", more="افتح دراسة الحالة", purpose="الهدف", arch="البنية", features="المزايا", highlights="أبرز النقاط",
             role="دوري", challenges="التحديات", learned="ما تعلمته", tech="التقنيات", source="الشيفرة المصدرية"),
    projects=dict(
        aerosmart=dict(desc="نظام لحجز الطيران: البحث عن الرحلات والحجز والإلغاء والدفع، مع مساعد ذكي يفهم نية المستخدم. واجهة React وواجهة Flask REST وقاعدة MySQL بإجراءات مخزّنة.",
            tagline="نظام متكامل لحجز الطيران مع مساعد ذكي يفهم نية المستخدم.",
            purpose="تطبيق ويب يبحث فيه المستخدم عن الرحلات، ويحجز ويلغي الحجوزات، ويعرض خط سفره ويدفع. وتتولى قاعدة بيانات MySQL جزءًا كبيرًا من المنطق.",
            arch="واجهة React (Vite) ← واجهة Flask REST (المصادقة، الرحلات، الحجوزات، الذكاء الاصطناعي، المدفوعات) ← MySQL.",
            features=["التسجيل وتسجيل الدخول والبحث عن الرحلات حسب المغادرة والوجهة والتاريخ", "الحجز وإصدار التذاكر وإدارة خط السفر والإلغاء ومعالجة الدفع",
                      "منطق قاعدة البيانات عبر الإجراءات المخزّنة والدوال والمحفّزات والعروض والمعاملات", "توثيق Swagger لواجهة API ومراقبة صحة النظام ومساعد ذكي يفسّر نية المستخدم"],
            highlights=["8 نقاط نهاية REST موثّقة", "لقطات شاشة للبحث وخط السفر والدفع وتوثيق API موجودة في المستودع"]),
        movie=dict(desc="نظام توصية أفلام أنجزه ثلاثة طلاب لمقرر تعلّم الآلة. يقارن ستة نماذج بميزات TF-IDF والتحقق LOOCV، وتظهر أفضل N توصية في تطبيق Streamlit.",
            tagline="نظام توصية أفلام مخصّص يقارن ستة نماذج انحدار.",
            purpose="يولّد توصيات أفلام مخصّصة انطلاقًا من بيانات التدريب والاختبار الخاصة بالمستخدم، ثم تُستعرض النتائج في تطبيق Streamlit.",
            arch="جمع البيانات ← المعالجة المسبقة والتحليل الاستكشافي ← هندسة الميزات ← تدريب النماذج وتقييمها ← تطبيق Streamlit.",
            features=["ستة نماذج: KNN وSVR وRidge وRandom Forest وExtra Trees وGradient Boosting", "TF-IDF والترميز متعدد التسميات للأنواع والمخرجين والممثلين",
                      "التقييم بـ MSE وRMSE والتحقق المتقاطع بترك عيّنة واحدة (LOOCV)", "معاملات قابلة للضبط وأوزان ميزات قابلة للتعديل وأفضل N توصية"],
            highlights=["مشروع جماعي: أنجزه ثلاثة طلاب لمقرر تعلّم الآلة", "بيانات مستخدم تجريبية ولقطات شاشة موجودة في المستودع"]),
        mlops=dict(desc="خدمة FastAPI خلف خط CI كامل: عند كل دفع تعمل Pytest وFlake8 وبناء Docker ثم اختبار دخان للمسار /predict. الواجهة عرض تجريبي حتمي وليست نموذجًا مدرَّبًا.",
            tagline="خدمة FastAPI مع خط CI كامل: اختبارات وفحص للكود وDocker واختبار دخان.",
            purpose="عرض مبسّط لسير عمل CI/CD آلي. الواجهة تجريبية (تجزئة حتمية للميزات) وليست نموذجًا مدرَّبًا.",
            arch="عند كل دفع إلى main: التثبيت ← Pytest ← Flake8 ← بناء Docker ← تشغيل الحاوية ← اختبار دخان لـ /predict. أي خطوة تفشل توقف الخط.",
            features=["GET /predict يعيد رقم سلّة حتميًا باستخدام تجزئة MD5 للميزات مع التحقق من المدخلات", "اختبارات وحدة للحتمية ونطاق القيم وأعداد السلال غير الصالحة",
                      "مُحوَّلة إلى حاوية Docker وتُشغَّل من البداية إلى النهاية داخل الخط"],
            highlights=["خط يفشل مبكرًا: أي خطوة فاشلة توقف المسار"]),
        fashion=dict(desc="يقارن CNN بسيطة (نحو 225 ألف معامل) بـ CNN بنمط VGG (نحو 871 ألفًا) على Fashion-MNIST: دقة الاختبار 90.32% و91.61%، مع مصفوفات الارتباك ومنحنيات التدريب.",
            tagline="مقارنة بين CNN بسيطة وCNN بنمط VGG على Fashion-MNIST.",
            purpose="يقارن تأثير عمق الشبكة وتعقيدها في الدقة عند تصنيف صور الملابس إلى 10 فئات.",
            arch=None,
            features=["60,000 صورة تدريب و10,000 صورة اختبار (28×28 بتدرّج الرمادي) بعد التطبيع والترميز الأحادي", "CNN بسيطة (نحو 225 ألف معامل) مقابل CNN بنمط VGG (نحو 871 ألف)",
                      "التقييم بالدقة الإيجابية والاستدعاء وF1 ومصفوفات الارتباك ومنحنيات التدريب"],
            highlights=["دقة الاختبار: 90.32% (CNN البسيطة) و91.61% (CNN بنمط VGG)", "المقايضة: النموذج الأعمق أدق لكنه أكبر وأبطأ في التدريب"]),
        hotel=dict(desc="نظام حجز فندقي بصلاحيات للضيف وللمدير: يبحث الضيوف عن الغرف حسب التاريخ ويحجزونها، ويدير المديرون الحجوزات. تمنع قاعدة MySQL بقيودها ومحفّزاتها تداخل الحجوزات.",
            tagline="حجز فنادق بـ Flask وMySQL مع صلاحيات للضيف وللمدير.",
            purpose="يبحث الضيوف عن الغرف حسب التاريخ ويحجزونها، ويدير المديرون الحجوزات. ويمنع النظام تداخل الحجوزات.",
            arch=None,
            features=["التسجيل وتسجيل الدخول والمصادقة المعتمدة على الجلسات", "البحث عن الغرف حسب تاريخ الوصول والمغادرة مع أنواع الغرف والأسعار",
                      "لوحة مدير بصلاحيات حسب الدور، تتيح إنشاء حجوزات للضيوف", "قاعدة MySQL بقيود وفهارس ومحفّزات وأحداث مجدولة ونموذج ER"],
            highlights=["إنشاء الحجز عبر معاملة (Transaction)"]),
        chat=dict(desc="دردشة TCP متزامنة متعددة العملاء بواجهات Swing للعميل وللخادم. بنية المنتِج والمستهلِك وخيوط عاملة لتسجيل الدخول والبث الفوري وتتبّع المستخدمين النشطين.",
            tagline="دردشة TCP متعددة العملاء بواجهات Swing وبنية المنتِج والمستهلِك.",
            purpose="تطبيق دردشة متزامن بين عميل وخادم: خيط معالجة لكل مستخدم، ومخزن مشترك، وموزّع مع خيوط عاملة.",
            arch=None,
            features=["عدة عملاء مع تسجيل دخول وبث فوري وتتبّع المستخدمين النشطين", "نافذة للخادم لتشغيله وإيقافه وطرد مستخدم أو فصل الجميع",
                      "واجهات Swing للعميل وللخادم"],
            highlights=["المفاهيم المستخدمة: تعدد الخيوط ومزامنة الخيوط ونمط المنتِج والمستهلِك"]),
    ),
    skill_cat=dict(lang="لغات البرمجة", web="تطوير الويب", ai="الذكاء الاصطناعي وتعلّم الآلة", data="البيانات وقواعد البيانات", ops="MLOps وأدوات التطوير"),
    skill_labels={"Stored procedures & triggers": "الإجراءات والمحفّزات"},
    exploring_note="ما زلت أتعلّم، ولا أدّعي الخبرة.",
    exploring=dict(ml=("تعلّم الآلة", "أستخدمه في مشاريعي"), mlops=("MLOps", "CI/CD وDocker والاختبار"), fullstack=("التطوير المتكامل (Full-Stack)", "React وFlask وMySQL"),
                   nlp=("معالجة اللغة الطبيعية", "أستكشفها"), llm=("النماذج اللغوية الكبيرة", "أستكشفها"), genai=("الذكاء الاصطناعي التوليدي", "أستكشفه"), cv=("الرؤية الحاسوبية", "أستكشفها")),
    activity=dict(snake_alt="ثعبان المساهمات: مخطط مساهماتي على GitHub كثعبان يلتهم المساهمات",
                  stats_alt="بطاقة إحصاءات GitHub للحساب Azzaalmousli", langs_alt="أكثر اللغات استخدامًا على GitHub للحساب Azzaalmousli",
                  graph_alt="مخطط نشاط المساهمات على GitHub للحساب Azzaalmousli"),
    motto="كود أفضل. مستقبل أكثر إشراقًا.", lv="المستوى", about_tab="نبذة عني", board_title="لوحة المهام", new_tag="مهمة جديدة", thanks="شكرًا لزيارتك!",
    act=dict(snake="ثعبان المساهمات", stats="الإحصاءات واللغات", graph="مخطط المساهمات", more="شاهد كل شيء على حسابي في GitHub"),
    footer="برمج. تعلّم. ابنِ. تقدّم.",
    alt_hero="غرفة بكسل متحركة: Azza تبرمج على اللابتوب ليلًا مع سماعات، وقطة بيضاء بجانبها، ترفّ بعينيها وتكتب.",
    alt_term="مقدمة على شكل طرفية: الأمر whoami يطبع Azza Almousli، الدور طالبة هندسة برمجيات، SWE زائد MIS، والاهتمامات الذكاء الاصطناعي وتعلّم الآلة وتطوير البرمجيات.",
    contact_alt="تواصل", back="العودة للأعلى",
)
