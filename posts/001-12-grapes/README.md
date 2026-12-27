# A Few Extra

A 21.5-second painted reel for New Year's Eve. An unofficial concept ad for Blinkit, not made with or for the company.

**The idea:** at New Year, people eat 12 grapes under a table to find love. She forgot hers, so she orders them on Blinkit. They spill, everyone's shoes get in the way, and the stranger who saves the last one forgot his grapes too. Luckily, the pack comes with a few extra.

**End line:** "12 for luck. a few extra for love."

**Where it stands (27 Dec 2026):** the reel is finished, with animation, music and sound. [Watch the small preview](film/preview.mp4). The full-size video stays on our side, not in the repo.

![Ten moments from the reel: her empty bowl at the party, ordering grapes on Blinkit, the rider under the table, the Goodluck Grapes pack, the spill, the flat grape, the bowl saving the last one, and sharing the extras](art/storyboard.jpg)

| Scene | Painting |
|---|---|
| She forgot her grapes | [scene-01-party.jpg](art/scene-01-party.jpg) |
| Blinkit finds her under the table | [scene-02-order.jpg](art/scene-02-order.jpg) |
| The bowl saves the last grape | [frame-01-bowl.jpg](art/frame-01-bowl.jpg) |
| A few extra | [scene-03-ending.jpg](art/scene-03-ending.jpg) |

**The order screen**

<img src="art/order-screen.jpg" width="320" alt="Her phone showing the Blinkit app with a search for grapes, the Goodluck Grapes pack added, and a View cart button">

Laid out like the real app, with two jokes hidden in it: her address is "Under the table", and the socks on sale are his mismatched pair. We left out prices and delivery times because we would only be guessing.

**The bag, the rider and the pack**

<img src="art/rider.jpg" width="320" alt="Delivery rider in the yellow Blinkit top holding a brown paper bag with the Blinkit logo and a strip of grocery drawings"> <img src="art/pack-front.jpg" width="320" alt="Painted front of the Goodluck Grapes pack, with twelve party grapes in a gold frame">

The bag follows photos of the real one: tall brown paper, flat paper handles, the logo just above the fold and a strip of grocery drawings along the bottom. The logo comes from Blinkit's own files (https://blinkit.com/press), so it's never drawn by AI. The grocery drawings are ours. The pack is our repaint of the art Harsh Namdeo ([@harshnamdeo_](https://www.instagram.com/p/DS7OVKLEsli/)) made with Blinkit's team.

**Planned post date:** Wednesday 30 December 2026, 6:30 pm India time.

| File | What's in it |
|---|---|
| [brief.md](brief.md) | The story, shots, look, characters and order of work |
| [research.md](research.md) | References, what's been done before, and ideas we dropped |
| [caption.txt](caption.txt) | Draft caption, hashtags and search words |
| [film/](film/) | The preview, and the scripts that build the app screen, animate the reel and make the sound |
| [art/](art/) | Preview paintings, and the scripts that print the bag and pack onto them |
| [post.json](post.json) | Date, cover text and alt text |

**How the reel is made:** the paintings were made with AI image tools, then cut into pieces, printed with the real logo and pack, and animated with code. Characters move 12 times a second, like hand-made animation. The music and effects are built from scratch in [sound.py](film/sound.py), so there's nothing to license.

To rebuild it you need the full-size paintings (ask for them, they're too big for the repo), Python with numpy, scipy, Pillow and OpenCV, plus ffmpeg and Chrome. From this folder run the three `art/` scripts, then in `film/`: `make_app_screen.py`, `pieces.py`, `render.py`, `sound.py`, `export.py`.

**Useful feedback right now:** is the story clear with the sound off? Does the flat grape make you laugh? Does the music fit?
