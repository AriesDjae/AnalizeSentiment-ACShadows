"""Build the anonymized sample bundle. Usage: python portfolio/scraping-proof/build_samples.py <project_root>"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(sys.argv[1])
RAW = ROOT / "data" / "raw"
OUT = ROOT / "portfolio" / "scraping-proof"
(OUT / "samples").mkdir(parents=True, exist_ok=True)
SEED = 42


# Keep the client-facing sample free of slurs, profanity and troll content
BLOCK = r"(?i)fuck|shit|b\*tch|bitch|cunt|dick|cock|pussy|gay|gae|black|white|race|racis|woke|dei|nigg|retard|porn|sex|pound|ass\b|asses|damn|hell\b|kill yourself|idiot|stupid|diversity|african|politic|sh1t|\*\*|crap|poop|fuk|fck|wtf|lmao|stfu|@"


def clean(df):
    df = df.dropna(subset=["comment"])
    df = df[df["comment"].str.strip().str.len().between(60, 600)]
    df = df[~df["comment"].str.contains(BLOCK, regex=True)]
    # English only: drop comments that contain non-Latin scripts
    df = df[~df["comment"].str.contains(r"[Ѐ-ӿ぀-ヿ一-鿿؀-ۿ⠀-⣿]", regex=True)]
    return df.drop_duplicates(subset=["comment"])


# Steam: drop SteamID, balanced recommended / not recommended
steam = clean(pd.read_csv(RAW / "steam_reviews.csv")).drop(columns=["user"])
steam["date"] = pd.to_datetime(steam["date"], format="%d %B %Y").dt.strftime("%Y-%m-%d")
steam = pd.concat([
    steam[steam.recommended == "Recommended"].sample(30, random_state=SEED),
    steam[steam.recommended == "Not Recommended"].sample(20, random_state=SEED),
]).sort_values("date").reset_index(drop=True)
steam = steam.rename(columns={"helpful": "helpful_votes"})

# Reddit: drop usernames
reddit = clean(pd.read_csv(RAW / "reddit_posts.csv")).drop(columns=["user"])
reddit = pd.concat([
    reddit[reddit.type == "post"].sample(10, random_state=SEED),
    reddit[reddit.type == "comment"].sample(20, random_state=SEED),
]).sort_values("date").reset_index(drop=True)

# YouTube: drop channel names and reply texts (reply authors' content), keep relative time as shown on page
yt = clean(pd.read_csv(RAW / "youtube_comments_full.csv"))
yt = yt.drop(columns=["user", "timestamp_date", "reply_text"]).rename(columns={"timestamp_raw": "posted"})
yt = yt.sample(30, random_state=SEED).reset_index(drop=True)

samples = {"steam_reviews": steam, "reddit_posts": reddit, "youtube_comments": yt}
for name, df in samples.items():
    df.to_csv(OUT / "samples" / f"{name}_sample.csv", index=False, encoding="utf-8-sig")

about = pd.DataFrame({
    "Field": ["Project", "Sources", "Tools", "Anonymization", "Note"],
    "Value": [
        "Player sentiment analysis - Assassin's Creed Shadows",
        "Steam (public review API), Reddit (public JSON), YouTube (dynamic page, Selenium)",
        "Python, requests, Selenium, pandas, PySpark",
        "User IDs, usernames and channel names removed",
        "Random sample from the full scraped dataset",
    ],
})
with pd.ExcelWriter(OUT / "samples" / "scraping_sample.xlsx", engine="openpyxl") as xw:
    about.to_excel(xw, sheet_name="About", index=False)
    for name, df in samples.items():
        df.to_excel(xw, sheet_name=name, index=False)
    for ws in xw.book.worksheets:
        for col in ws.columns:
            width = max(len(str(c.value or "")) for c in col[:50])
            ws.column_dimensions[col[0].column_letter].width = min(max(12, width), 80)
        ws.freeze_panes = "A2"

# Chart: sentiment share per platform (percentages only)
summary = pd.read_csv(ROOT / "output" / "summary.csv")
bearing = summary["positive"] + summary["negative"]
pos = summary["positive"] / bearing * 100
neg = summary["negative"] / bearing * 100
fig, ax = plt.subplots(figsize=(7, 3))
ax.barh(summary["platform"], pos, color="#2f7d5b", label="Positive")
ax.barh(summary["platform"], neg, left=pos, color="#c4543a", label="Negative")
for i, (p, n) in enumerate(zip(pos, neg)):
    ax.text(p / 2, i, f"{p:.0f}%", ha="center", va="center", color="white", fontsize=10)
    ax.text(p + n / 2, i, f"{n:.0f}%", ha="center", va="center", color="white", fontsize=10)
ax.set_xlim(0, 100)
ax.invert_yaxis()
ax.set_xlabel("Share of sentiment-bearing comments (%)")
ax.set_title("Sentiment by platform (scraped data)", loc="left")
ax.legend(loc="lower right", frameon=False, ncol=2, bbox_to_anchor=(1, 1.02))
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "sentiment_by_platform.png", dpi=160)

for name, df in samples.items():
    print(name, df.shape, list(df.columns))
