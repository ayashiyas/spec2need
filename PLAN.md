# 10-day plan (Wed 23 Dec 2026 to Fri 1 Jan 2027)
Ayash = testing. Hisana and Angel = build. "Send" = upload to Claude with the latest zip.

| Day | Date | Do | Send |
|---|---|---|---|
| 1 | Wed 23 | All: install, run, click every button. Push to GitHub | Error text, screenshots, deadline, marking rubric, report template |
| 2 | Thu 24 | Choose data: keep sample, or hand-pick 80 to 150 real UAE products. Start the sheet | Team email, GitHub link, data choice |
| 3 | Fri 25 | Finish products sheet and 8+ reviews per product (write down where from) | The sheet (CSV) |
| 4 | Sat 26 | Load data. `pip install -r requirements-full.txt`. Start daily price check | Errors, odd results |
| 5 | Sun 27 | Ayash: 50 need sentences in friends' own words. Test photo and voice | Sentences, evaluate.py output |
| 6 | Mon 28 | Ayash: test five tools (list below). Others: 20 to 30 photos, 20 voice clips | Bug list |
| 7 | Tue 29 | 8 to 10 people do 3 tasks each, rate 1 to 5. **Feature freeze** tonight | Ratings and comments |
| 8 | Wed 30 | Report draft | All numbers, screenshots |
| 9 | Thu 31 | Slides, rehearse, record backup video | Draft report for review |
| 10 | Fri 1 | Buffer. Submit early if allowed | |

## Daily price check (from Day 4)
Change any price that moved: `python scripts/update_price.py P007 550`, then `python scripts/update_price.py --snapshot`.
Ten days is NOT enough for real "Best Time to Buy" advice (needs 30). Demo it on sample history and say so.

## Product sheet columns
products.csv: product_id, name, product_type, price_aed, avg_rating, rating_count, description, image_path, url, updated,
features (split with ;), connector (usb-c or lightning, else blank).
reviews.csv: product_id, rating, text.
Product types must match taxonomy.json and setups.json.

## Ayash test list
1. Budget 50, 500, 4000: total never above budget.
2. Add "gaming monitor" to owned things: setup skips it.
3. Pick iPhone 15: Lightning items are hidden or warned.
4. "I want a Dyson Airwrap but my budget is AED 500": all results 500 or less.
5. Track, lower price with update_price.py, refresh: alert shows.
6. Untick Remember me: user_data/profile.json is gone.
