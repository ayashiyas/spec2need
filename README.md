# ▲ Spec2Need

**Say the problem. Get the product.**

Spec2Need is an AI shopping assistant. Type a problem, take a photo or speak, and it works out what kind of product solves it. It then shows matching products, explains why each one fits, and says what is not so good about it.

> **Demo project.** The products, reviews and price history included here are **made up** for testing. There are no payments, and nothing is scraped from shops.

## Contents
[Why](#why-spec2need) · [Features](#features) · [Quick start](#quick-start) · [User guide](#user-guide) · [How it works](#how-it-works) · [Tech stack](#tech-stack) · [Setup options](#optional-extras) · [Project layout](#project-layout) · [Data](#using-your-own-data) · [Testing](#testing) · [Troubleshooting](#troubleshooting) · [Limitations](#limitations) · [Privacy](#privacy) · [Team](#team)

## Why Spec2Need
Shop search expects you to know the product’s name. People usually know the **problem**: a cable that keeps fraying, an aching back, a budget for a whole desk. Spec2Need starts from the problem, then helps with the decision: which product, what you give up by paying less, and whether today’s price is high or low.

The sample data has **64 products, 932 reviews and 21 product types**.

## Features

### Find a product
- **Type it:** “my phone cable keeps breaking where it bends”
- **Take a photo:** guesses what the object is, and you confirm
- **Speak it:** turns your voice into text
- **Clear answers:** reasons, drawbacks and warnings about odd-looking reviews
- **What-If sliders:** change what matters most and watch the ranking change

### Decide better
| Tool | What it does | Try |
|---|---|---|
| **Budget Optimiser** | Builds a set of products that never goes over your budget | “Gaming setup, my budget is AED 4,000” |
| **Alternative Finder** | Finds cheaper options and shows what you give up | “I want a Dyson Airwrap but my budget is AED 500” |
| **Best Time to Buy** | Compares today’s price with recorded prices | Shown under each product |
| **Price Drop Alerts** | Tracks a product and tells you in the app when it gets cheaper | Press **Track price** |
| **Shopping Memory** | Remembers your devices and purchases, only with permission | Choose **iPhone 15** in **My memory** |

## Quick start

You need **[Python 3.10 or newer](https://www.python.org/downloads/)** and **[Git](https://git-scm.com/downloads)**.

```bash
git clone https://github.com/ayashiyas/spec2need.git
cd spec2need
python -m venv .venv
```

Activate the environment:

```bash
.venv\Scripts\activate        # Windows (Command Prompt)
source .venv/bin/activate     # macOS or Linux
```

Install and run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open http://localhost:8501. Press `Ctrl+C` to stop.

## User guide

### 1. Describe a problem
In **Type it**, write what is going wrong, for example `my back hurts when I sit at my desk, under AED 700`, and press **Find my match**. You can add budget, use and style tags. Each result shows the price, reasons, drawbacks and buttons for **Add to cart**, **Track price** and **I own this**.

### 2. Fine-tune the ranking
Open **Fine-tune the ranking (What-If)**. Pick a preset (Balanced, Cheapest, Top rated, Best reviews, Best fit) or move the sliders. You can also set a hard budget limit and the number of results.

### 3. Build a setup
Under **Smart tools → Build a setup**, choose **gaming setup**, **study desk setup** or **campus kit**, enter a total budget and switch on **Build my setup**. Items you already own are skipped.

### 4. Find something cheaper
In **Find cheaper**, type what you want and your budget, or pick a product from the list. You see what each option keeps, what you give up and how much you save.

### 5. Watch a price
Press **Track price** on a product. In **Price watch**, set an optional target price and see the price chart. To try an alert with the sample data:

1. In **My memory**, tick **Remember me on this computer**.
2. Track the **UltraView 27in QHD** monitor.
3. Run `python scripts/update_price.py P048 950` and refresh the page.

This changes the sample data.

### 6. Set up your memory
In **My memory**, choose your devices, the things you own and what you care about. For example, with **iPhone 15** selected, Lightning-only products are hidden.

## How it works

```mermaid
flowchart TD
    A[Text, photo or voice] --> B[Understand need, budget and priorities]
    B --> C[Match to a product type]
    C --> D[Filter by budget and device fit]
    D --> E[Analyse reviews]
    E --> F[Rank]
    F --> G[Explain the picks]
    G --> H[Build setup, compare, track price]
```

### Understanding the need
Rules read the budget and priorities from your words. The text is then compared with the names and problem sentences of each product type in `data/taxonomy.json`. With the Claude API set up, the model handles this reading step.

### Ranking
| Signal | Default weight |
|---|---|
| What reviewers say | 30% |
| Low price | 25% |
| Star rating | 25% |
| Fit with your need | 20% |

Words about your priorities (such as cheap or durable) and the What-If sliders change these weights.

### Review analysis
Word lists score six aspects: **durability, comfort, battery, value, ease and build**. A review is flagged for checking if it is a near-duplicate, mostly capital letters, short and very excited, or its stars do not match its text.

### Budget Optimiser
It picks at most one product per category using a knapsack method, so the total cannot exceed the budget. It favours covering the important categories, then better ratings and reviews.

### Best Time to Buy
| Result | Rule |
|---|---|
| Not enough history | Fewer than 8 records, or less than 30 days |
| Waiting may be worthwhile | 5% or more above the recorded average |
| Good time to buy | 5% or more below average, or within 2% of the lowest price |
| Usual price | Anything else |

### Alternative Finder
It looks for cheaper products of the same type, ordered by fewest sacrifices, then rating, then price. It can also suggest a different kind of fix, clearly labelled.

## Tech stack

| Area | Tools |
|---|---|
| Language | Python |
| Web app | Streamlit, HTML, CSS |
| Data | CSV and JSON files, pandas, NumPy |
| Text matching | scikit-learn (TF-IDF), optional sentence-transformers |
| Photo | CLIP (optional) |
| Voice | faster-whisper, gTTS (optional) |
| Budget | Knapsack algorithm |
| LLM | Claude API (optional, paid) |
| Testing | pytest |

## Optional extras

### Photo mode (step 7) and voice mode (step 8)
```bash
python -m pip install -r requirements-full.txt
```
This is a large download, and models are fetched on first use. It also switches text matching to sentence-transformers.

### Claude API
Copy `.env.example` to `.env`, add your `ANTHROPIC_API_KEY`, and run `python -m pip install anthropic`. **Never commit `.env`.**

## Configuration
All settings are optional. Put them in `.env`.

| Setting | Default | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | empty | Turns on the Claude API |
| `S2N_LLM_MODEL` | see `.env.example` | Which Claude model to use |
| `S2N_EMBEDDER` | `auto` | `auto`, `tfidf` or `sbert` |
| `S2N_SBERT_MODEL` | `all-MiniLM-L6-v2` | Text matching model |
| `S2N_CLIP_MODEL` | `clip-ViT-B-32` | Photo model |
| `S2N_MEMORY` | `file` | `session` never writes memory to disk |
| `S2N_DATA` | `data` folder | Use a different data folder (set in the terminal) |

## Project layout

```
app.py          Web app
s2n/            Logic and screen parts
data/           Products, reviews, types, prices, setups, devices
scripts/        Sample data, price updates, alerts, evaluation
tests/          Automated tests
eval/           Labelled test sentences
assets/         Styles and hero image
```

### Main modules in `s2n/`
| File | Job |
|---|---|
| `pipeline.py` | Connects all the steps |
| `extract.py` | Reads budget and priorities |
| `taxonomy.py`, `embed.py` | Match words to product types |
| `rank.py`, `explain.py` | Order products and explain them |
| `reviews.py` | Review opinions and flags |
| `vision.py`, `voice.py` | Photo and voice |
| `budget.py`, `alternatives.py` | Setups and cheaper options |
| `timing.py`, `history.py`, `watch.py` | Price advice and alerts |
| `memory.py`, `compat.py` | Memory and device fit |
| `ui.py`, `tools_ui.py`, `site.py` | Screens and wording |
| `cart.py`, `catalogue.py`, `config.py` | Demo cart, data loading, settings |

| To change | Edit |
|---|---|
| Colours and fonts | `assets/style.css` |
| Team name, email, links, examples | `s2n/site.py` |
| Product types and problem sentences | `data/taxonomy.json` |
| Budget setups | `data/setups.json` |
| Devices and plug types | `data/devices.json` |

## Using your own data

| File | Columns |
|---|---|
| `products.csv` | `product_id, name, product_type, price_aed, avg_rating, rating_count, description, image_path, url, updated, features, connector` |
| `reviews.csv` | `product_id, rating, text` |

- Split `features` with `;`. Set `connector` to `usb-c`, `lightning`, both, or leave it empty.
- Product types must match `taxonomy.json` and `setups.json`.
- Delete the sample `price_history.csv` when you switch to real products.
- Record prices with `python scripts/update_price.py P001 99` or `--snapshot` for all products.
- **Do not run `make_sample_data.py` on real data.** It overwrites your files.

An untested import script for [Amazon Reviews 2023](https://amazon-reviews-2023.github.io/) is in `scripts/build_from_amazon.py`. If you use that data, check its terms and cite Hou et al. (2024), arXiv:2403.03952.

## Testing

```bash
python -m pytest -q tests      # 17 tests with the sample data
python scripts/evaluate.py     # matching accuracy
```

Photo mode, voice input, spoken answers, the Claude API and the Amazon import **have not been fully tested yet**. The sample test sentences resemble the sample data, so their scores look better than real use would.

## Troubleshooting
| Problem | Fix |
|---|---|
| `python` is not recognized | Install Python and tick **Add to PATH** |
| `streamlit` is not recognized | Use `python -m streamlit run app.py` |
| DLL error when loading torch (Windows) | Install the [Visual C++ Redistributable](https://aka.ms/vc14/vc_redist.x64.exe) |
| First photo or voice use is slow | The model is downloading |
| Camera or microphone blocked | Allow it in the browser |
| “Not enough history” | Record more prices over at least 30 days |

## Limitations

- Past prices do not predict future prices. Advice needs at least 8 records over 30 days.
- Alerts appear only in the app or through `scripts/check_alerts.py`. No email or push.
- A brand that is not stocked is compared by product type, not by the exact model.
- Device fit checks only the plug type.
- Review flags mean “worth checking”, not “fake”.

## Privacy

Memory is saved to `user_data/profile.json` only if you allow it, and **Forget everything** deletes it. It is made for one user. If you host the app online, set `S2N_MEMORY=session`.

## Responsible use
- The app gives no medical or safety advice.
- Say clearly which data is made up when presenting results.
- Respect the terms of any shop or dataset you take data from.

## Team

| Member | Role |
|---|---|
| Hisana | Development |
| Angel | Development |
| Ayash | Testing and quality |
