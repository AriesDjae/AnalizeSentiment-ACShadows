"""Fill page_template.html with rows from samples/ and write index.html."""
import html
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SAMPLES = HERE / "samples"
MAX_CHARS = 230


def shorten(text):
    text = " ".join(str(text).split())
    return text if len(text) <= MAX_CHARS else text[:MAX_CHARS].rsplit(" ", 1)[0] + " …"


def rows(df):
    df = df.copy()
    df["comment"] = df["comment"].map(shorten)
    return df.to_dict(orient="records")


steam = pd.read_csv(SAMPLES / "steam_reviews_sample.csv")
reddit = pd.read_csv(SAMPLES / "reddit_posts_sample.csv")
youtube = pd.read_csv(SAMPLES / "youtube_comments_sample.csv")

steam_pick = pd.concat([
    steam[steam.recommended == "Recommended"].head(5),
    steam[steam.recommended == "Not Recommended"].head(3),
]).sort_values("date")
reddit_pick = pd.concat([reddit[reddit.type == "post"].head(3), reddit[reddit.type == "comment"].head(5)]).sort_values("date")
youtube_pick = youtube.head(8)

data = {"steam": rows(steam_pick), "reddit": rows(reddit_pick), "youtube": rows(youtube_pick)}

# Hero record: a short positive Steam review
hero = steam[(steam.recommended == "Recommended") & (steam.comment.str.len() < 90)].iloc[0]

page = (HERE / "page_template.html").read_text(encoding="utf-8")
page = page.replace("__SAMPLES__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
page = page.replace("__HERO_DATE__", html.escape(hero["date"]))
page = page.replace("__HERO_TEXT__", html.escape(hero["comment"].replace('"', "'")))
page = page.replace("__HERO_VOTES__", str(int(hero["helpful_votes"])))
page = page.replace("__HERO_REC__", html.escape(hero["recommended"]))
(HERE / "index.html").write_text(page, encoding="utf-8")
print("hero:", hero["comment"])
