# snackinbugs - Shubh

Familiar things, remade so they move or you can play with them.

The showcase of one person working as a graphic, product, motion and creative designer.

## Projects

Every project we make goes in this repo.

| # | Project | What it is | Status |
|---|---|---|---|
| 001 | [A Few Extra](posts/001-12-grapes/) | New Year love story reel, an unofficial Blinkit concept | Reel finished ([preview](posts/001-12-grapes/film/preview.mp4)), posting 30 Dec |

## Where things are

| File | What it answers |
|---|---|
| [ACCOUNT.md](ACCOUNT.md) | What is this account, what do we post, how good does it have to be? |
| [RESEARCH.md](RESEARCH.md) | Where do we look before deciding on a concept? |
| [POSTING.md](POSTING.md) | How do we publish a post so it has the best chance? |
| [CALENDAR.md](CALENDAR.md) | What goes out when, and what is coming up? |
| [library/search.json](library/search.json) | Which search terms and hashtags fit each series? |
| [library/caption-examples.md](library/caption-examples.md) | What does a good caption look like? |
| [library/chatgpt-prompts.md](library/chatgpt-prompts.md) | What do we ask ChatGPT when brainstorming? |
| [posts/](posts/) | One folder per post: research, brief, caption, settings |
| [data/results.csv](data/results.csv) | How each post did |

## The life of a post

1. **Start it.** Makes the folder with a research page, a brief, a caption draft and settings.

   ```
   python tools/post.py new not-sponsored "Blinkit flipbook" --brand Blinkit --when "2027-01-12 18:30"
   ```

2. **Research it.** Always before the concept is final. Look through Instagram, Pinterest and other design sites, save the best references in `research.md`, then choose the direction and write the brief.

3. **Make it.** Follow the brief. One finished frame has to pass the quality bar in ACCOUNT.md before anything is animated.

4. **Check it.** Looks for missing research and the mistakes that cost reach or cause trouble.

   ```
   python tools/post.py check 003
   ```

5. **Post it.** Use the posting-day list in POSTING.md.

6. **Log it, 7 days later.** Numbers come from Insights on the post.

   ```
   python tools/post.py log 003 --reach 4200 --views 6100 --likes 310 --comments 22 --saves 95 --sends 60 --follows 18
   ```

7. **Learn from it.** Shows which series, formats and time slots are winning.

   ```
   python tools/post.py report
   ```

## Working on this together

You need Python 3 and nothing else. All commands run from the main folder.

1. Read ACCOUNT.md first, then the `brief.md` of the post you're helping with.
2. Make a branch, change one post at a time, and open a pull request. New projects also get a short `README.md` in their folder and a line in the Projects table above.
3. Run `python tools/post.py check <number>` before you call a post ready.
4. Keep big working files and full-size videos out of the repo. `export/` is ignored on purpose. A small preview in the project folder is fine.

This repo may be public. Don't add passwords, private messages or anything you wouldn't post.
