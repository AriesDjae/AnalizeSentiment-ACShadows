# Web Scraping Portfolio: Player Reviews from Steam, Reddit and YouTube

I built Python scrapers that collected player reviews and comments about *Assassin's Creed Shadows*
from three public sources. I then cleaned the data and used it for a sentiment analysis with charts
and a dashboard.

Full project: https://github.com/AriesDjae/AnalizeSentiment-ACShadows

---

## What was scraped

| Source | Method | Fields delivered | Period covered |
|---|---|---|---|
| **Steam** | Public review endpoint (JSON) with `requests` | date, review text, helpful votes, recommended / not recommended | Mar – Nov 2025 |
| **Reddit** | Public JSON endpoints, no API key | date, post / comment text, score, type (post or comment) | Dec 2024 – Dec 2025 |
| **YouTube** | Dynamic page with **Selenium** (infinite scroll, expand replies) | posted time, comment text, like count, reply count, replies | 2025 |

All data comes from public pages only, with no captcha bypass.

## Techniques used

**Steam: cursor-based pagination + retries** ([`scrapers/steam.py`](../../scrapers/steam.py))
- Follows Steam's `cursor` page by page until no new reviews come back
- Removes duplicate reviews by ID (Steam sometimes repeats a page)
- Retries each request up to 5 times and waits 1 second between pages so the server isn't overloaded
- Converts UNIX timestamps into readable dates and removes line breaks so the CSV stays clean

**Reddit: multi-subreddit search + nested comments** ([`scrapers/reddit.py`](../../scrapers/reddit.py))
- Searches several subreddits with several keywords in one run
- Walks reply trees recursively to collect nested comments
- Handles rate limits: on HTTP 429 it waits and retries; randomized delays between requests
- Relevance filter: keeps only text that mentions the game and reads like an opinion
- `--test` / `--fast` / full modes; safe to leave running unattended

**YouTube: JavaScript-rendered page** ([`scrapers/youtube.py`](../../scrapers/youtube.py))
- Drives a real browser with Selenium and scrolls until no new comments load
- Clicks "View replies" to expand each thread
- Converts like counts such as "1.2K" or "1,2 rb" into numbers
- Converts relative times ("3 days ago", "3 hari yang lalu") into approximate dates

## Sample data

Random samples taken from the scraped data. User IDs, usernames and channel names have been
removed, along with offensive or off-topic comments.

| File | Contents |
|---|---|
| [`samples/scraping_sample.xlsx`](samples/scraping_sample.xlsx) | One Excel workbook: About sheet + one sheet per source |
| [`samples/steam_reviews_sample.csv`](samples/steam_reviews_sample.csv) | Steam reviews |
| [`samples/reddit_posts_sample.csv`](samples/reddit_posts_sample.csv) | Reddit posts and comments |
| [`samples/youtube_comments_sample.csv`](samples/youtube_comments_sample.csv) | YouTube comments |

The samples are built by [`build_samples.py`](build_samples.py), so the anonymization steps can be checked and re-run.

## From raw data to insight

The scraped data went through a full pipeline: cleaning, language filter, sentiment labeling with
PySpark, and topic analysis. The results are shown in a Streamlit dashboard.

![Sentiment by platform](sentiment_by_platform.png)

- **Validated:** the sentiment labels matched Steam's own *Recommended / Not Recommended* labels on
  **90.6%** of reviews (macro-F1 0.835).
- **Insight:** most negative reviews were about technical problems (freezes, crashes, DirectX),
  not the core gameplay.

## What this means for your project

- Clean output in **CSV or Excel**, with consistent columns and readable dates
- **Reusable scripts** you can run again later for fresh data
- Static sites (`requests`) and dynamic, JavaScript-heavy sites (browser automation)
- Optional analysis report with charts
