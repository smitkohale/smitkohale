<!-- The artwork in assets/art is drawn by scripts/build.py. To change a card, edit scripts/content.py and run: python scripts/build.py -->

<p align="center">
  <img src="assets/art/hero.svg" width="100%" alt="Smit Kohale: Data Analyst, Data Engineer, Applied ML. I turn messy, real-world data into systems that catch what people miss.">
</p>

<p align="center">
  <a href="#"><img src="assets/art/theme-button.svg" width="320" alt="Grace, a small robot in a witch hat, waving next to a speech bubble: click me to change the theme"></a>
</p>

<p align="center">
  <a href="https://smitportfolio-six.vercel.app/"><img src="assets/art/chip-portfolio.svg" height="40" alt="Portfolio"></a>&nbsp;
  <a href="https://www.linkedin.com/in/smit-kohale/"><img src="assets/art/chip-linkedin.svg" height="40" alt="LinkedIn"></a>&nbsp;
  <a href="mailto:smit.v.kohale@gmail.com"><img src="assets/art/chip-email.svg" height="40" alt="Email"></a>
</p>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/art/h-about-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/art/h-about-light.svg">
  <img src="assets/art/h-about-light.svg" width="100%" alt="About me">
</picture>

I'm a data analyst and data engineer from Nagpur, India. I turn messy, real-world data (satellite pixels, e-commerce reviews, accounts-payable ledgers) into systems that catch what people miss.

I build the whole pipeline, not just the notebook: the schema, the ETL, the model on top, and the screen a non-technical person can act on. I also check my own results. When an audit of my review-fraud model showed its headline numbers were inflated, I rebuilt the project around what actually holds up.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/art/h-experience-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/art/h-experience-light.svg">
  <img src="assets/art/h-experience-light.svg" width="100%" alt="Experience">
</picture>

**Research Data Analyst** · Maharashtra Remote Sensing Application Centre (MRSAC) · Dec 2025 – Mar 2026

- Mapped urban growth with multi-temporal land-use change detection on Google Earth Engine, across 15+ Maharashtra districts over five years.
- Built an early-warning module for encroachment hotspots that surfaces only the highest-priority areas for review.
- Piped live AQI, thermal-anomaly and UV feeds into an analytics backend, with a natural-language query layer (OpenAI) for non-technical staff.

**Data Analyst Intern** · Dealintra Infotech Pvt. Ltd. · May – Jun 2025

- Built an NLP pipeline (preprocessing, TF-IDF, model evaluation) over 50,000+ e-commerce reviews to predict authenticity.
- Combined review timing, seller relationships and language patterns to expose coordinated manipulation, not just single suspicious reviews.
- Shipped dashboards with authenticity scores, seller-credibility metrics and flagged activity for fraud investigators.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/art/h-work-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/art/h-work-light.svg">
  <img src="assets/art/h-work-light.svg" width="100%" alt="Featured work">
</picture>

<table>
<tr>
<td width="50%" valign="top">

<a href="https://github.com/smitkohale/APGuard"><img src="assets/art/card-apguard.svg" width="100%" alt="APGuard, audit analytics: finds duplicate bills, off-contract prices and three-way match failures in accounts-payable ledgers. 11 control rules, 96%+ precision on every rule, 102 tests."></a>

[Code](https://github.com/smitkohale/APGuard) · [Dashboard](https://apguard.streamlit.app) · [API](https://apguard.onrender.com/docs) · [Case study](https://github.com/smitkohale/APGuard/blob/main/docs/CASE_STUDY.md)<br>
<sub>Flags 0 of 1,663 legitimate look-alikes in a 54,514-record synthetic test ledger.</sub>

</td>
<td width="50%" valign="top">

<a href="https://github.com/smitkohale/review-authenticity-engine"><img src="assets/art/card-review-authenticity-engine.svg" width="100%" alt="Review Authenticity Engine, fraud detection with NLP and graphs: hunts fake-review rings with a text model and a reviewer graph, then audits its own results. Graph features add 14.9 points of recall; ROC-AUC 0.967 on YelpChi; 6 self-audit findings."></a>

[Code](https://github.com/smitkohale/review-authenticity-engine) · [Live demo](https://review-trust-engine.streamlit.app/) · [Model card](https://github.com/smitkohale/review-authenticity-engine/blob/main/MODEL_CARD.md)<br>
<sub>My own audit caught inflated early results; the write-up shows what holds up.</sub>

</td>
</tr>
<tr>
<td width="50%" valign="top">

<a href="https://github.com/smitkohale/Sentrascope"><img src="assets/art/card-sentrascope.svg" width="100%" alt="SentraScope, environmental data: live air quality, fire and UV layers for India, plus Sentinel-2 urban growth for Nagpur. 4 map layers, 5 open data sources, every number with a source."></a>

[Code](https://github.com/smitkohale/Sentrascope) · [Live site](https://sentrascope.onrender.com) · [Changelog](https://github.com/smitkohale/Sentrascope/blob/main/CHANGELOG.md)<br>
<sub>Work in progress. Missing data shows as “No data”, never as an estimate.</sub>

</td>
<td width="50%" valign="top">

<a href="https://github.com/smitkohale/grace"><img src="assets/art/card-grace.svg" width="100%" alt="Grace, local-first AI tooling: write your rules once; Grace carries them to every AI and proves where any rule got lost. Free, Apache-2.0, no accounts or telemetry."></a>

[Code](https://github.com/smitkohale/grace) · [Status](https://github.com/smitkohale/grace/blob/main/docs/STATUS.md)<br>
<sub>Early development, not ready to install yet. Grace is also the mascot up top.</sub>

</td>
</tr>
<tr>
<td colspan="2">

<a href="https://github.com/smitkohale/Fern-Fable"><img src="assets/art/card-fern-fable.svg" width="100%" alt="Fern and Fable, a Shopify theme with hand-written WebGL2: a hand-built Online Store 2.0 theme for a demo linen brand, with a 3D hero in about 7 KB and no three.js. 0 axe violations, Lighthouse accessibility 100, SEO 100."></a>

[Code](https://github.com/smitkohale/Fern-Fable)<br>
<sub>Fern & Fable is a made-up brand; its products and copy are sample content.</sub>

</td>
</tr>
</table>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/art/h-toolkit-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/art/h-toolkit-light.svg">
  <img src="assets/art/h-toolkit-light.svg" width="100%" alt="Toolkit">
</picture>

<p align="center">
  <img src="assets/art/toolkit.svg" width="100%" alt="Toolkit. Data and analytics: Python, SQL, PostgreSQL, pandas, SQLAlchemy, Plotly, Power BI, Tableau, Excel. Machine learning: scikit-learn, PyTorch, Hugging Face, SHAP, NetworkX. Geospatial: Google Earth Engine, Sentinel-2, Leaflet. Build and ship: FastAPI, Streamlit, TypeScript, React, Node.js, Rust, pytest, Docker, GitHub Actions.">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/art/h-certs-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/art/h-certs-light.svg">
  <img src="assets/art/h-certs-light.svg" width="100%" alt="Certifications">
</picture>

- **Ask Questions to Make Data-Driven Decisions** · Coursera · Oct 2025
- **Big Data Computing** · NPTEL (IIT) · 78%

<br>

<p align="center">
  <img src="assets/art/footer.svg" width="100%" alt="Thanks for stopping by! A row of glowing jack-o'-lanterns on a hill under the stars.">
</p>

<p align="center">
  <img src="https://komarev.com/ghpvc/?username=smitkohale&label=profile%20visits&color=ff7a1a&style=flat-square" alt="Profile visits">
</p>
