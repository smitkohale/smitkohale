"""What the artwork says. Every number here is copied from the project's own README;
update it here when a project changes, then run scripts/build.py."""

PROJECTS = [
    {
        "slug": "apguard",
        "title": "APGuard",
        "kicker": "AUDIT ANALYTICS",
        "icon": "shield",
        "deco": "spider",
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
        "icon": "magnifier",
        "deco": "web",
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
        "icon": "globe",
        "deco": "leaves",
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
        "icon": "grace",
        "deco": "bat",
        "tagline": ["Write your rules once. Grace carries them to",
                    "every AI and proves where any rule got lost."],
        "stats": [("Free", "Apache-2.0 licensed"), ("0", "accounts or telemetry"), ("Local", "sessions stay local")],
        "tags": ["Rust", "TypeScript", "Python"],
        "status": ("BUILDING", False),
    },
]

ALSO_BUILT = {
    "slug": "fern-fable",
    "title": "Fern & Fable",
    "kicker": "SHOPIFY THEME · HAND-WRITTEN WEBGL2",
    "icon": "block",
    "deco": "web",
    "tagline": ["A hand-built Online Store 2.0 theme for a demo linen brand,",
                "with a 3D hero in about 7 KB of WebGL2 and no three.js."],
    "stats": [("0", "axe violations"), ("100", "Lighthouse a11y"), ("100", "Lighthouse SEO")],
    "tags": ["Liquid", "JavaScript", "WebGL2", "CSS"],
    "status": ("DEMO STORE", False),
}

TOOLKIT = [
    ("Data & analytics", "pumpkin", ["Python", "SQL", "PostgreSQL", "pandas", "SQLAlchemy", "Plotly", "Power BI", "Tableau", "Excel"]),
    ("Machine learning", "plum_light", ["scikit-learn", "PyTorch", "Hugging Face", "SHAP", "NetworkX"]),
    ("Geospatial", "#8fbf5a", ["Google Earth Engine", "Sentinel-2", "Leaflet"]),
    ("Build & ship", "#46c7c8", ["FastAPI", "Streamlit", "TypeScript", "React", "Node.js", "Rust", "pytest", "Docker", "GitHub Actions"]),
]

HEADINGS = {
    "about": ("About me", "bat"),
    "experience": ("Experience", "pumpkin"),
    "work": ("Featured work", "bat"),
    "toolkit": ("Toolkit", "pumpkin"),
    "certs": ("Certifications", "bat"),
}

CHIPS = {
    "portfolio": ("Portfolio", "web"),
    "linkedin": ("LinkedIn", "linkedin"),
    "email": ("Email", "mail"),
}
