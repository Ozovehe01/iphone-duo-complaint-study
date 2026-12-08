# Decisions log

A record of the times I changed my mind, and why. I'm writing it down because the final report only shows where I ended up, not how I got there.

## 1. Three videos weren't a finding

The starting point was three critical TikToks, from the US, the UK and Korea. Each seemed to have its own angle: money, social awkwardness, and handling. It was a nice story, but three videos can't support it.

## 2. The pilot (120 TikToks) looked like it confirmed it

I pulled 205 TikToks from 25 countries, and 120 of them had a real opinion. East Asia scored high on handling and the US on price. The UK pattern was already shaky, because it came from one creator. Even then I flagged that each region had only 10 to 20 videos.

## 3. Keyword matching was misleading, so I switched to reading stance

My first coding pass used keywords, and it went wrong in two ways:

- "Lag" matched the Indonesian word *lagi*, which means "again".
- The matte screen was mostly praised, but every mention counted as a complaint.

So I moved to having a model read each transcript and tag the stance: complaint, praise or both. I checked samples by hand.

## 4. Going cross-platform and multilingual

TikTok alone over-represents a few huge creators, so I added:

- YouTube, searched by country and language
- X, searched in 18 languages
- Reddit: the Duo communities, country subreddits and comment threads

The total grew to 3,522 items.

## 5. Controlling for platform changed the regional story

Reddit is far more negative than YouTube (52% negative vs 8%). Without a control, any region whose posts happen to come mostly from Reddit looks angrier. I added platform to every regression. After that:

- The "West complains about price" pattern disappeared.
- East Asia's handling difference weakened to borderline.
- The broader handling split (Asia and the Middle East vs Europe and Latin America) held.

## 6. Durability as the headline was too simple

In version 1, durability was the top complaint at 30%. In version 2 I split the data by platform and found that the number leans heavily on Reddit. Without Reddit, durability is fourth. On video platforms, handling, apps and price lead. I rewrote the report around "two conversations" instead.

## 7. Checking for fake crack posts

Reporters found AI-generated fake crack posts, so I checked the 18 biggest crack threads in my data. No reply called any of them fake. YouTube, where people physically show the phone, has a durability rate just as high (37%). I decided the durability signal is real. I can't rule out a few fakes among the small posts.

## 8. Two topics added after reading the news

Teardowns and repair reports kept mentioning hinge bumps, lost resistance and the repair experience, and my codebook had no place for these. I added two topics:

- **hinge feel**
- **repair and replacement experience**

Then I re-coded every post for them. Neither varies by region.

## 9. Things I chose not to do

- I didn't analyse silent videos. They have no transcript, and watching them frame by frame was slower and more expensive than the question was worth.
- I didn't download YouTube videos at scale. I used captions only.
- I didn't put raw videos in this repo. They're the creators' content, and they're large.
