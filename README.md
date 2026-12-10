# Jagapathi Rama Rao Namala

I'm a computer science student building AI agents and full-stack apps.

[Projects](#projects) · [Problem solving](#problem-solving) · [Tools](#tools) · [GitHub activity](#github-activity)

## Projects

### [Deal Pilot](https://github.com/jagapathi8877/Deal-Pilot)

A wedding-planning demo with English and Telugu Telegram intake and a dashboard for reviewing quotes.

<details>
<summary>Follow a quote from enquiry to approval</summary>

In the demo, a family raises its guest count from 500 to 700. LangGraph routes the revised request to venue selection, the pricing engine recalculates the package from stored rates, and the owner reviews the counteroffer in Next.js.

[Run trace](https://github.com/jagapathi8877/Deal-Pilot/blob/main/evals/live-trace.json) · [Quote PDF](https://github.com/jagapathi8877/Deal-Pilot/blob/main/evals/GE-2027-001.pdf) · [Workflow map](https://github.com/jagapathi8877/Deal-Pilot/blob/main/docs/TRACEABILITY.md)

</details>

### [Vision Assistant](https://github.com/jagapathi8877/Vision-Assistant)

A voice-controlled accessibility project that describes camera scenes, reads text aloud, and identifies Indian currency.

<details>
<summary>See how camera frames become spoken updates</summary>

The browser sends frames to FastAPI for Gemini to interpret. Observation memory and a speech cooldown help avoid repeated announcements. The browser can also speak a response to a question about the current frame.

[Camera loop](https://github.com/jagapathi8877/Vision-Assistant/blob/main/frontend/js/awareness-loop.js) · [Observation memory](https://github.com/jagapathi8877/Vision-Assistant/blob/main/backend/core/observation_memory.py) · [Setup](https://github.com/jagapathi8877/Vision-Assistant/blob/main/README.md)

</details>

### [Fake News Detection using ML](https://github.com/jagapathi8877/FAKE_NEWS_DETECTION_ML)

An English-language article classifier. It shows which terms affected the prediction and can withhold a label when the model is uncertain.

<details>
<summary>Open the model evaluation and reliability audit</summary>

TF-IDF and a calibrated linear SVM scored **0.9702 macro F1** on 5,000 held-out articles from the historical WELFake dataset. The model predicts dataset labels from text patterns. Fact-checking an article still requires independent sources.

[Model evaluation](https://github.com/jagapathi8877/FAKE_NEWS_DETECTION_ML/blob/main/docs/reports/MODEL_EVALUATION_REPORT.md) · [Reliability audit](https://github.com/jagapathi8877/FAKE_NEWS_DETECTION_ML/blob/main/docs/reports/PREDICTION_RELIABILITY_REPORT.md) · [Training notebook](https://github.com/jagapathi8877/FAKE_NEWS_DETECTION_ML/blob/main/notebooks/Fake_News_Model_Evaluation.ipynb)

</details>

### [Grainly](https://github.com/jagapathi8877/Harvest-APP)

An offline Android ledger for harvesting-machine owners. It calculates bills from machine time and breaks, records partial payments, and exports work records as PDFs.

<details>
<summary>See how the offline ledger is built</summary>

The app uses Kotlin and Jetpack Compose. Room stores work and payment records on the device.

[Room database](https://github.com/jagapathi8877/Harvest-APP/blob/main/app/src/main/java/com/example/data/AppDatabase.kt) · [PDF export code](https://github.com/jagapathi8877/Harvest-APP/blob/main/app/src/main/java/com/example/util/PdfExporter.kt)

</details>

## Problem solving

<!-- codolio:start -->
<a href="https://codolio.com/profile/jagapathi8877/problemSolving">
<picture>
  <source media="(max-width: 550px) and (prefers-color-scheme: dark)" srcset="assets/practice-mobile-dark.svg">
  <source media="(max-width: 550px)" srcset="assets/practice-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/practice-dark.svg">
  <img src="assets/practice-light.svg" width="100%" alt="1,543 problems solved, 118 contests, 578 active days, 111-day longest streak">
</picture>
</a>

<details>
<summary>LeetCode difficulty and streaks</summary>

**968 solved** · 446 easy · 489 medium · 33 hard

**LeetCode Knight** · peak contest rating **1,929**

Codolio's latest recorded cross-platform streak is **12 days**.

</details>

<details>
<summary>Compare all six platforms</summary>

| Platform | Solved | Contests | Rating | Peak |
| --- | ---: | ---: | ---: | ---: |
| LeetCode | 968 | 58 | 1,852 | 1,929 |
| CodeChef | 403 | 55 | 1,592 | 1,598 |
| GeeksforGeeks | 61 | — | — | — |
| HackerRank | 89 | — | — | — |
| Codeforces | 22 | 4 | 1,027 | 1,027 |
| AtCoder | — | 1 | 146 | 146 |

Codolio adds solved counts across platforms and leaves the AtCoder solved count blank.

</details>

*Codolio snapshot captured 10 December 2026.* [View the live Codolio profile](https://codolio.com/profile/jagapathi8877/problemSolving)
<!-- codolio:end -->

## Tools

`Python` `FastAPI` `LangGraph` `TypeScript` `React` `Next.js` `Kotlin` `PostgreSQL`

## GitHub activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/github-streak-dark.svg">
  <img src="assets/github-streak-light.svg" width="495" alt="GitHub contributions, current streak, and longest streak">
</picture>

<details>
<summary>GitHub stats and repository languages</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/github-stats-dark.svg">
  <img src="assets/github-stats-light.svg" width="440" alt="GitHub stars, commits, pull requests, and issues">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/github-languages-dark.svg">
  <img src="assets/github-languages-light.svg" width="340" alt="Most-used languages in my public GitHub repositories">
</picture>

</details>

<details>
<summary>Play the contribution snake</summary>

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/contributions-still-dark.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/contributions-still-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/contributions-dark.svg">
  <img src="assets/contributions-light.svg" width="100%" alt="Snake game drawn from my GitHub contribution calendar">
</picture>

</details>

[Contribution history](https://github.com/jagapathi8877?tab=overview#js-contribution-activity)
