# Method

## Collection (Sept 9 – Dec 8, 2026)

**TikTok.** I ran keyword searches through Monid's `scrapecreators /tiktok/search-keyword`, with a regional proxy and local-language queries, across 37 markets. I usually fetched two pages per query and kept videos posted in the last 3 months. Transcripts came from TikTok's own captions (`litescrape /tiktok/transcript`). For the few uncaptioned videos I used a free speech-to-text tool. 515 unique videos, 400 with transcripts.

**YouTube.** I searched through `litescrape /youtube/search` with a country (`gl`) and interface language (`hl`) set for 30 markets. I downloaded captions with yt-dlp, in the original language only, prioritising the most-viewed videos in each market. 383 videos, 195 with captions.

**X.** I used `anyapi /twitter.search` with X's advanced syntax and a `lang:` filter for 18 languages, pulling Top and Latest results with up to three pages each. I also ran six extra English queries on specific complaints. 1,642 posts.

**Reddit.** I used `scrapecreators /reddit/search` (sorted by relevance, top, new and most comments), `/reddit/subreddit-search` on the Duo subreddits, r/iphone, r/apple and others, and 32 country subreddits. I kept posts from Sept 1 2026 onward that mention the Duo. For the 40 most-discussed threads I fetched the top 50 comments with the free comments tool. 376 posts and 914 comments.

## Region

Each platform gives a different kind of location signal:

| Platform | What "region" means |
|---|---|
| TikTok | The account's registered country |
| YouTube | The market the search ran in, not the creator's nationality |
| X | The post's language (English counts as Anglosphere, Spanish and Portuguese as Latin America, Arabic and Turkish as the Middle East, and so on) |
| Reddit | The country subreddit, if there is one; otherwise "Global (Reddit)", which is left out of the regional tests |

Countries are grouped into 8 regions: Anglosphere, Europe, East Asia, Southeast Asia, South Asia, Middle East & North Africa, Sub-Saharan Africa, and Latin America.

## Coding

Gemini (via `litescrape /google/gemini`) read each item in its original language, in batches. It tagged the author's stance on each topic in `codebook.md`:

- C: complaint
- P: praise
- M: mixed
- left blank if not discussed

It also tagged an overall verdict, the post type (review, news, unboxing, ad, question, joke or other), and the language. The exact prompts are in `scripts/03_code_with_gemini.py` and `scripts/03b_code_new_topics.py`.

An **opinion post** is a review or unboxing with a positive, mixed or negative verdict. There are 1,330.

A **complaint rate** is the share of opinion posts coded C or M for that topic.

On hand checks of random samples, I agreed with the model's codes about 85 to 90% of the time. The usual miss was a news post coded as an opinion.

## Statistics

- **Region effect:** a logistic regression of complaint on region plus platform, compared with a model on platform alone using a likelihood-ratio test.
- **Pilot hypotheses:** the same model with a single group dummy. I report odds ratios with 95% confidence intervals.
- **Launch vs later:** posts before Nov 1 compared with posts from Nov 1, using chi-square tests.
- **Durability check:** complaint rates recomputed for all platforms, for all but Reddit, for video only, and for Reddit only.

## Cost

About US$0.49 on Monid, plus free tools. That's 341 paid calls in the pilot and roughly 450 more for this version.
