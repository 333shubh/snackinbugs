# How we post

Facts here were checked on 27 December 2026. Instagram changes often, so recheck every few months.

## What moves reach

Instagram's head, Adam Mosseri, has named three signals as the most important: **watch time, likes and sends** (people sharing it in DMs). Sends matter a bit more for reaching people who don't follow you, which is nearly everyone right now.

So every post gets judged on one question first: **who would someone send this to, and why?** If there is no answer, the idea needs work. No caption or hashtag fixes that.

## 1. Pick the format

| Use | When | Job |
|---|---|---|
| **Reel** | It moves, or can be played with | Reach new people |
| **Carousel** | There is thinking or detail to show | Saves, and proof of skill |
| **Single poster** | One idea lands in one look | Quick shares, reposts by design pages |
| **Sheet** | 9-12 versions of one thing | Saves, comments about favourites |
| **Stories** | Polls, work in progress, site links | Keep followers close |

A big idea becomes about three posts: the reel, a carousel, then a making-of or split-screen reel.

### Reel types

1. **The piece:** only the finished concept, 8-20 seconds.
2. **Split screen:** the piece on top, code, sketch or layers below.
3. **Play it:** a hand using the site, best interaction first.
4. **How it was made:** result first, then idea, ugly version, fix.
5. **One thing, many styles:** quick switches on the beat.

### Sizes

- **Reel:** 1080 x 1920. Keep titles inside the middle 1080 x 1440, because the profile grid crops the cover.
- **Carousel and poster:** 1080 x 1350.
- Keep text away from the bottom fifth and right edge of a reel, where Instagram's buttons sit.

## 2. The first two seconds

- Open on the most surprising frame. No logo, no title card, no fade in.
- Something is already moving.
- It makes sense with the sound off.
- Loops end where they began, so people watch twice without noticing.

For carousels, slide 1 makes a promise and slide 2 starts paying it off.

## 3. The caption

```
Line 1       The hook. Under 125 characters, because the rest hides behind "more".
Body         One to three short lines: the idea, or why it exists.
             The main search term appears here in a normal sentence.
Credit       What you did, plus "unofficial concept" on brand work.
The ask      One. Usually "send this to someone who ___".
Hashtags     3 to 5, specific.
[keywords]   5 to 10 short phrases people actually search.
```

See [three worked examples](library/caption-examples.md).

**Voice:** lowercase, dry, short. Say it like a text to a friend.

**One ask only.** Pick by goal:

| Goal | Ask |
|---|---|
| Reach | send this to someone who ___ |
| Saves | save this for ___ |
| Comments | which one? / what should I do next? |

## 4. Hashtags

- **Five is the maximum.** Instagram cut the limit from 30 in December 2025.
- Mosseri says they help with search but don't necessarily increase reach. They are labels.
- Use specific ones from `library/search.json`. Never #viral, #fyp, #explore or #reels.

## 5. Search terms and the [keyword] block

- Instagram search reads captions, so words matter more than hashtags.
- **Put the main term in a normal sentence.** That is the part with the best support.
- **The [ ] block is an extra, not a magic trick.** I found no proof that it increases reach. It's cheap, so we keep it, but short and honest: only phrases that describe the post.
- **Use two- or three-word phrases.** When I searched Instagram, "spec ad", "blinkit ad" and "interactive website" gave full pages of results. Phrases of four or more words gave none.

## 6. When to post

Large studies agree on midweek (Tuesday to Thursday) and disagree on the hour. The account is too new for its own data. So we start with two slots and let results decide.

| Slot | India | London | New York |
|---|---|---|---|
| **A** | 6:30 pm | 1:00 pm | 8:00 am |
| **B** | 9:00 pm | 3:30 pm | 10:30 am |

(London and New York shift by an hour when their clocks change in March.)

**The week**

| Day | Post |
|---|---|
| Tuesday | Main reel |
| Thursday | Carousel or second reel |
| Sunday | Making-of, split screen or experiment |

**The test:** alternate A and B each week. After five posts in each slot, run `python tools/post.py report`. Keep the winner, then test a new hour against it.

**Timely posts beat slots.** If a trend or event is peaking, post that day. Seasonal work goes out *before* the day, not on it.

## 7. Posting day

**Before**

- [ ] `python tools/post.py check <id>` says READY
- [ ] Watched on a phone, sound off, then on
- [ ] Cover title readable at thumbnail size
- [ ] Sound picked inside the app (professional accounts can have a smaller music library)
- [ ] Alt text added
- [ ] Site link works on a phone, if there is one
- [ ] Brand tagged only if you'd be happy for them to see it

**The first hour**

- Reply to every comment with something worth replying to.
- Share it to stories with a question, not just the post.
- Send it to three to five people who would really like it. Not a mass message.
- Leave the caption alone unless there is a mistake.

**Later**

- **Next day:** a story showing one detail people missed.
- **Day 7:** log the numbers.

Never buy followers or likes, join engagement groups, or repost other people's work as content.

## 8. Reading the results

Use rates, not totals, and compare against your own median. A small account's totals mostly show luck.

| Number | Tells you | If it's low |
|---|---|---|
| Sends / reach | Is it worth sharing? | The idea isn't about anyone in particular |
| Watch time / length | Does it hold? | Slow opening, or too long |
| Saves / reach | Is it useful or beautiful? | Add thinking or detail |
| Follows / reach | Do they want more? | Series isn't clear, or the profile is weak |

- **Double your median:** make the next episode within two weeks.
- **Under half your median, three times in a row:** change the series, not the caption.
- **Decide monthly**, not after one post.

## Sources

- [Buffer: reach and engagement by format](https://buffer.com/resources/instagram-reach-engagement-analysis/)
- [Buffer: best time to post](https://buffer.com/resources/when-is-the-best-time-to-post-on-instagram/)
- [Digital Trends: five-hashtag limit](https://www.digitaltrends.com/social-media/instagram-now-limits-you-to-five-hashtags-per-post/)
- [Metricool: 2026 Instagram study](https://metricool.com/press-release-instagram-study-2026/)

The ranking signals come from Mosseri's statements as reported by several marketing blogs. I didn't find the original post.
