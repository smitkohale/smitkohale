"""What the artwork says. Every number here is copied from the project's own README;
update it here when a project changes, then run scripts/build.py."""

PROJECTS = [
    {
        "slug": "apguard",
        "title": "APGuard",
        "kicker": "AUDIT ANALYTICS",
        "scene": "lighthouse",
        "tagline": ["Finds duplicate bills, off-contract prices and",
                    "three-way match failures in AP ledgers."],
        "stats": [("11", "control rules"), ("96%+", "precision, every rule"), ("102", "tests")],
        "tags": ["Python", "PostgreSQL", "FastAPI", "Streamlit"],
        "status": ("LIVE", True),
    },
    {
        "slug": "review-authenticity-engine",
        "title": "Review Authenticity",
        "kicker": "FRAUD DETECTION · NLP + GRAPHS",
        "scene": "snowflakes",
        "tagline": ["Hunts fake-review rings with a text model and",
                    "a reviewer graph, then audits its own results."],
        "stats": [("+14.9", "pts recall from graph"), ("0.967", "ROC-AUC on YelpChi"), ("6", "self-audit findings")],
        "tags": ["PyTorch", "DistilBERT", "NetworkX", "SHAP"],
        "status": ("LIVE", True),
    },
    {
        "slug": "sentrascope",
        "title": "SentraScope",
        "kicker": "ENVIRONMENTAL DATA · GEOSPATIAL",
        "scene": "satellite",
        "tagline": ["Live air quality, fire and UV layers for India,",
                    "plus Sentinel-2 urban growth for Nagpur."],
        "stats": [("4", "map layers"), ("5", "open data sources"), ("100%", "numbers with a source")],
        "tags": ["React", "TypeScript", "Leaflet", "Earth Engine"],
        "status": ("LIVE · WIP", False),
    },
    {
        "slug": "grace",
        "title": "Grace",
        "kicker": "LOCAL-FIRST AI TOOLING",
        "scene": "sled",
        "tagline": ["Write your rules once. Grace carries them to",
                    "every AI and proves where any rule got lost."],
        "stats": [("Free", "Apache-2.0"), ("0", "accounts or telemetry"), ("Local", "sessions stay local")],
        "tags": ["Rust", "TypeScript", "Python"],
        "status": ("BUILDING", False),
    },
]

ALSO_BUILT = {
    "slug": "fern-fable",
    "title": "Fern & Fable",
    "kicker": "SHOPIFY THEME · HAND-WRITTEN WEBGL2",
    "scene": "shop",
    "tagline": ["A hand-built Online Store 2.0 theme for a demo linen brand,",
                "with a 3D hero in about 7 KB of WebGL2 and no three.js."],
    "stats": [("0", "axe violations"), ("100", "Lighthouse a11y"), ("100", "Lighthouse SEO")],
    "tags": ["Liquid", "JavaScript", "WebGL2", "CSS"],
    "status": ("DEMO STORE", False),
}

TOOLKIT = [
    ("Data & analytics", ["Python", "SQL", "PostgreSQL", "pandas", "SQLAlchemy", "Plotly", "Power BI", "Tableau", "Excel"]),
    ("Machine learning", ["scikit-learn", "PyTorch", "Hugging Face", "SHAP", "NetworkX"]),
    ("Geospatial", ["Google Earth Engine", "Sentinel-2", "Leaflet"]),
    ("Build & ship", ["FastAPI", "Streamlit", "TypeScript", "React", "Node.js", "Rust", "pytest", "Docker", "GitHub Actions"]),
]

# title, and the small scene that stands beside it (scripts/art/headings.py)
HEADINGS = {
    "about": ("About me", "cabin"),
    "experience": ("Experience", "climb"),
    "work": ("Featured work", "globe"),
    "toolkit": ("Toolkit", "cable car"),
    "certs": ("Certifications", "podium"),
}

CHIPS = {
    "portfolio": ("Portfolio", "web"),
    "linkedin": ("LinkedIn", "linkedin"),
    "email": ("Email", "mail"),
}
