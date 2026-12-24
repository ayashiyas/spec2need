# Spec2Need: AI Shopping Agent (text + photo + voice)

Say the problem. Get the product. A person types, snaps a photo, or speaks. The system works out **what kind of
product** solves it, finds matching products in a **real catalogue**, reads reviews, flags odd ones, and explains each
pick, including what is not so good. Nothing is invented: every product shown comes from your data.

```
 type / photo / voice
        |
   [1 understand]  budget + priorities           s2n/extract.py   (rules, or an LLM if you add a key)
        |
   [2 map to types] "my cable breaks" -> braided cable   s2n/taxonomy.py + s2n/embed.py
        |           (photo mode: CLIP guesses the type)  s2n/vision.py
   [3 candidates]  products of those types       s2n/pipeline.py
        |
   [4 hard limits] drop anything over budget     s2n/pipeline.py
        |
   [5 reviews]     aspect sentiment + suspicious flags   s2n/reviews.py
        |
   [6 rank]        price, stars, reviews, match; sliders = What-If   s2n/rank.py
        |
   [7 explain]     reasons + drawbacks from facts only   s2n/explain.py   -> app.py (Streamlit), s2n/voice.py
```

## The look
Editorial e-commerce with Memphis accents: white page, pastel sky blue (#A8D8EA), near-black (#121212) bars, buttons and
type, sharp edges, hollow plus solid display headings, triangles, hatching and dot grids. Sections: split header (black
menu and logo on the left, nav and cart counter on the right), asymmetric hero, how it works, the recommender (type /
photo / voice, quick budget, use and style tags, What-If ranking), shopping cart (demo, no payments), categories,
contact, footer.

Where to change things (each file does one job):
| To change | Edit |
|---|---|
| Colours, fonts, spacing, animations | `assets/style.css` (colours are variables at the top) |
| Hero picture | `assets/hero.svg`, or drop a real photo named `assets/hero.jpg` (or .png) and it is used instead |
| Brand, URL, email, team, nav, quick tags, example problems | `s2n/site.py` |
| HTML of header, cards, footer | `s2n/ui.py` |
| Page layout and flow | `app.py` |
| Cart behaviour | `s2n/cart.py` |
| Recommendation logic and data | `s2n/` (pipeline, rank, reviews, extract) and `data/` |
Budget tags set a hard limit. Use and style tags add the words in `site.py` to the need text before matching, so edit
those words to tune results. Change the footer URL and email in `site.py` before you submit. Fonts load from Google
Fonts and need internet. Animations switch off for people who set "reduce motion". Product names and review text are
HTML-escaped before display (there is a test).

## Five shopping tools (see PLAN.md for the 10-day plan, which replaces the weekly plan below)
| Tool | What it does | Code | Data |
|---|---|---|---|
| Price Drop Intelligence | Track a product, optional target price, alert in the app | `watch.py` | `products.csv` |
| Best Time to Buy | Today's price against recorded prices: buy / usual / wait / not enough history | `timing.py`, `history.py` | `price_history.csv` |
| AI Alternative Finder | Cheaper product of the same type, what you keep and give up | `alternatives.py` | `features` column, `related` in taxonomy |
| AI Shopping Memory | Devices, owned things, priorities, purchases. Saved only with permission | `memory.py`, `compat.py` | `devices.json`, `connector` column |
| AI Budget Optimiser | Best set within one budget (knapsack, never over) | `budget.py` | `setups.json` |

Screens for these are in `s2n/tools_ui.py`.

**Limits to state in your report**
- The price history in the sample is **made up**. Real advice needs at least 8 records over 30 days, per product.
- Past prices never guarantee future prices.
- Alerts show only inside the app (or with `python scripts/check_alerts.py`). No email or push.
- Prices are typed in by hand (`scripts/update_price.py`). Nothing is scraped.
- Memory is one local file for one user. Set `S2N_MEMORY=session` if you host the app online.
- "AI" here means text matching, review analysis and optimisation. The budget step is a classic algorithm, not an LLM.
- A brand we do not stock (such as Dyson) is matched to a product TYPE, and compared with our top-priced item of that type.
- Device fit uses only the `connector` column. A blank means not checked.

**Demo a price drop:** turn on My memory > Remember me, press Track price on a product, then run
`python scripts/update_price.py P048 950` and refresh the page.

## What was tested (and what was not)
Tested by the author, offline, Python 3.12: the whole text pipeline (TF-IDF matcher + rule extraction + lexicon review
analysis + ranking + explanations), 7 unit tests, the evaluation script, and the Streamlit app loading and answering a
query using Streamlit's headless test runner, and screenshots of the running app in Chromium (layout, animations
starting, tabs, cards).

The five shopping tools have 9 more tests (17 in total) and were driven with Streamlit's test runner.

**NOT tested** (they need downloads, a GPU-free but internet-connected machine, or API keys): sentence-transformers
embeddings, CLIP photo mode, Whisper voice input, gTTS spoken answers, the Claude API calls, the Amazon data download
script, and the camera/microphone widgets in a real browser. The code follows the libraries' documented usage, but
expect to fix small things. Section 12 lists likely problems.

---
## Step 1. Install tools (Day 1)
1. **Python 3.10 or newer** from python.org (the code uses `float | None`). Check: `python --version`.
2. **VS Code** (code.visualstudio.com) and **Git** (git-scm.com).
3. Make a **private GitHub repo**, add your teammates, push this folder. Commit small and often.

## Step 2. Run it (Day 1, 15 minutes)
```bash
cd spec2need
python -m venv .venv
# Windows: .venv\Scripts\activate      Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
python scripts/make_sample_data.py     # creates MADE-UP data. WARNING: overwrites everything in data/
python -m pytest -q tests              # should say 17 passed
python scripts/evaluate.py             # baseline vs matcher accuracy
streamlit run app.py                   # opens http://localhost:8501
```
Try: "my phone cable keeps breaking where it bends", "my back hurts when I sit at my desk, under AED 700".
Move the Fine-tune sliders and watch the ranking change (that is the What-If feature).

## Step 3. Know the code (read before you edit)
| File | Job |
|---|---|
| `app.py` | Streamlit screens: Type / Photo / Voice tabs, sliders, result cards |
| `s2n/pipeline.py` | Connects all steps. `Spec2Need().recommend(text, weights, top_k, type_override, budget)` |
| `s2n/extract.py` | Budget and priorities from text. Rules by default, Claude if `ANTHROPIC_API_KEY` is set |
| `s2n/taxonomy.py` + `data/taxonomy.json` | Problems and names for each product type. The "what is this called?" brain |
| `s2n/embed.py` | Meaning vectors. sentence-transformers if installed, TF-IDF otherwise |
| `s2n/reviews.py` | Aspect sentiment (durability, comfort, battery, value, ease, build) and suspicious-review flags |
| `s2n/rank.py` | Scoring and weights |
| `s2n/explain.py` | "Why it fits / not so good / warnings", built only from facts |
| `s2n/vision.py` | CLIP photo identification |
| `s2n/voice.py` | Whisper speech-to-text, gTTS text-to-speech |
| `scripts/` | sample data, Amazon download, image download, evaluation |

## Step 4. Split the work (matches your roles)
- **Hisana and Angel (build):** Steps 5 to 8 below.
- **Ayash (testing, validating, quality):** Step 9. Write the labelled need sentences, photo set and voice clips, run
  `evaluate.py` after every change, keep a bug list, check every claim in the report against a number.
- **All three:** report, demo, viva. Keep the project diary weekly (it is graded for deadlines).

## Step 5. Get real data (Weeks 1 to 2). This is the hardest part, start now
You need three things: **products.csv**, **reviews.csv**, **taxonomy.json** in `data/`.

`products.csv` columns: `product_id, name, product_type, price_aed, avg_rating, rating_count, description,
image_path, url, updated` (optional `image_url`). `reviews.csv`: `product_id, rating, text`.

**Option A: the included sample.** Made-up, 42 products. Good for building and demos. Say so in your report.

**Option B: Amazon Reviews 2023 (McAuley Lab).** Real reviews and product metadata, organised by category.
- Home: https://amazon-reviews-2023.github.io/  Data: https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023
- Pick small, photo-friendly categories: `Cell_Phones_and_Accessories`, `Office_Products`, `Home_and_Kitchen`,
  `Electronics`. Metadata has title, price (USD), average rating, features and image links. Reviews have rating and text.
- The dataset page notes its old Python loading script is no longer supported by the `datasets` library, so do **not**
  use `trust_remote_code`. `scripts/build_from_amazon.py` instead streams the raw `.jsonl` files:
  `pip install datasets huggingface_hub requests`, then
  `python scripts/build_from_amazon.py --category Office_Products --items 300`
  It writes products.csv and reviews.csv. File paths are from the docs but untested, so if one 404s, open the dataset's
  Files tab and fix the `META` and `REVIEW` lines. If few products come out, raise `--meta-rows` and `--review-rows`.
- Prices are USD in the source and are converted (default 3.67). Say that in your report.
- **Read and cite the licence/terms.** Cite: Hou, Li, He, Yan, Chen, McAuley (2024), *Bridging Language and Items for
  Retrieval and Recommendation*, arXiv:2403.03952.

**Option C: build your own catalogue by hand** (best for UAE prices and for photo mode). 100 to 200 products from
store pages into a spreadsheet, plus a few reviews you collect yourselves. Slow but fully legal and local. Mix with B.
Do not scrape stores that forbid it.

**Then write `data/taxonomy.json`** (and fill `product_type` in products.csv):
```json
[{"type": "braided charging cable", "aliases": ["reinforced cable"],
  "problems": ["my phone cable keeps breaking", "charging wire frays where it bends"]}]
```
Rules: 15 to 40 types, 2 to 5 real problem sentences each, written in the words people actually use. Assign
`product_type` by keyword on the title first (`df.name.str.contains("braided")`) then fix by hand. This file is your
biggest accuracy lever.

**Photos (for photo mode).** Run `python scripts/download_images.py` after your CSV has an `image_url` column.
Also take **60 to 100 photos of everyday objects yourselves** (different angles and light) for testing.

## Step 6. Better understanding with an LLM (optional, Week 3)
`cp .env.example .env`, add `ANTHROPIC_API_KEY` (console.anthropic.com), `pip install anthropic`. Extraction then uses
Claude; on any error it falls back to rules. Check current model names and prices at docs.claude.com before use, and set
`S2N_LLM_MODEL`. The explanation text never needs an LLM. `explain.polish()` can reword the facts but may only use them.

## Step 7. Photo mode: "what is this object, and can I buy more?" (Weeks 3 to 4)
`pip install -r requirements-full.txt` (installs PyTorch, large; first run also downloads the CLIP model).
`vision.py` does **zero-shot CLIP**: it compares the photo with the sentence "a photo of a {type}" for every type in
your taxonomy and returns the top 3 with probabilities. The app lets the user **confirm** the guess, then shows
"Buy more" products of that type. If product photos are in `data/images`, it also lists the closest catalogue photos.
Improve it: add descriptive prompts per type (edit `vision.py`), add more types, compare against a vision-capable LLM,
and report both. Aim at the product **type**, not the exact brand. That is a realistic claim.

## Step 8. Voice mode (Weeks 4 to 5)
`pip install faster-whisper gTTS`. The app uses `st.audio_input` (recent Streamlit) to record, Whisper `base` to
transcribe (auto language, English and Arabic), and gTTS (needs internet) to read the top answer. Use
`S2N_WHISPER=small` for better accuracy. Always show the transcript so the user can correct it. Test with accents,
noise, and Arabic. Report the errors honestly.

## Step 9. Upgrade matching to meaning (Week 3)
`pip install sentence-transformers torch`. `S2N_EMBEDDER=auto` then uses it with no code change. For Arabic or mixed
input set `S2N_SBERT_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (verify the name on Hugging Face).
Re-run `evaluate.py` and keep both numbers. TF-IDF vs embeddings is a result for your report.

## Step 10. Evaluate (Ayash leads, Weeks 4 to 7)
Put your own numbers in the report. Do not reuse the sample ones. The sample evaluation sentences overlap the sample
taxonomy wording, so they flatter the scores.
1. **Need to type:** write 50+ sentences in `eval/needs_labelled.csv` in people's own words, not copied from the
   taxonomy. Ask friends to write some. Report top-1 and top-3, keyword baseline vs your matcher.
2. **Photo:** 60 to 100 own photos. Top-1 and top-3 accuracy, CLIP vs LLM-vision if you try it.
3. **Voice:** 20 to 30 clips. Word error rate (`pip install jiwer`).
4. **Reviews:** hand-label ~100 review sentences for aspect and sentiment. Report precision, recall, F1 of `reviews.py`.
   Try a transformer sentiment model and compare.
5. **Suspicious flags:** label 100 reviews as odd or normal and report precision and recall. Say "flags", never "fake".
6. **Hard limits and honesty:** automatically check that every product shown exists in `products.csv` and that none
   exceeds the budget. Report the count (this is your measured version of "no invented products").
7. **People:** 8 to 10 users do 3 tasks each, then rate usefulness and trust 1 to 5.

## Step 11. Weekly plan (7 weeks)
| Week | Goal |
|---|---|
| 1 | Install, run sample, read the code. Choose 1 or 2 categories. Start catalogue and taxonomy |
| 2 | Real catalogue and reviews loaded. 20+ types in taxonomy. Photos taken |
| 3 | Embeddings on. Need-to-type evaluation. Optional LLM extraction |
| 4 | Mid-semester progress report. Photo mode working and measured |
| 5 | Voice mode. Review and suspicious-flag evaluation |
| 6 | Polish UI, What-If sliders, user study, fix bugs |
| 7 | Report, demo rehearsal, viva questions |
Cut features before you cut evaluation. Finish text mode first, then photo, then voice.

## Step 12. Troubleshooting
- `streamlit: command not found` -> activate the venv, or `python -m streamlit run app.py`.
- `TypeError: unsupported operand | for float` -> Python older than 3.10.
- Slow first start with embeddings or CLIP -> models are downloading once.
- `st.audio_input` missing -> upgrade Streamlit, or use the upload fallback in the app.
- Camera blocked -> allow it in the browser. Use the upload box meanwhile.
- Photo guesses are wrong -> add or rename types, improve prompts, always keep the "confirm" step.
- Budget removes everything -> the app widens to the next closest types. With TF-IDF those can be odd. Embeddings help.
- Amazon script returns few products -> raise `--meta-rows` and `--review-rows`, or try another category.
- LLM errors -> the app silently falls back to rules. Check the key and model name.

## Step 13. Safety and ethics (put this in your report)
- No medical or safety advice. If a user describes pain or danger, add a "see a professional" message. Easy extension:
  a keyword check in `pipeline.recommend`.
- Do not store photos, voice clips or typed text. Tell users before any outside API is used.
- Reviews can be fake. The app flags, never accuses.
- Respect dataset licences and site terms. Cite every source. Say clearly which data is made up.
- Say what it cannot do: it is not a store, prices change, the catalogue is a dated snapshot.

## Step 14. Demo checklist
Run on your own laptop (no live deployment needed). Prepare 4 scripted examples (one per mode plus a budget case).
Have the evaluation table ready. Keep a recorded backup video in case Wi-Fi fails.
Optional online hosting: Streamlit Community Cloud (share.streamlit.io). Put keys in its Secrets, never in GitHub.
