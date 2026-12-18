# REVIEW: Launch video (the circle map; 87.9 s)

Render: `renders/bitcoin-buddy-launch-video.mp4`, 1920x1080, 30 fps. 23.3 MB. Measured: -16.5 LUFS integrated, -2.4 dBTP true peak (-1.0 last cut, whose loudest sample was the old join's click), no clipping. The sound was measured, not heard.

## This round: the primer and the winter

- The primer. Before Mum's first buy, Alex's message unfolds at her station: "Before you buy:" / "Rule one: 50% drops happen.", grey like the desk's screens, so the crash message "Remember rule one: 50% drops happen." pays it off word for word. It sits inside the ring between Joe and Lucy's diagonal trunk and the ring, the only open ground beside Mum wide enough at this framing, with a 45-degree leader to her station. It keeps 15.9 units from the ring, 16.7 from the nearest spoke, 22.3 from Alex's station and 58.5 from Mum's line; the generator refuses a primer closer than 12 units to any of them.
- Its timing: 8 words need 2.5 s and it must be gone before the "buy" sign (29.02 s), so it unfolds at 26.07 s, not about 26.4 s. It is fully in at 26.32 s, folds at 28.83 s and is gone at 28.99 s. "Mum buys from Alex, in their Signal chat." moved from 27.0 to 29.0 s so the primer reads alone. One pop on its picture.
- The winter. The story scene grows by two bars (60.4 to 75.863 s): the bright track goes back to its bar 3 twice (`SPLICE` carries the count), and the finale, its names, the end card and the end move with it (the mark lands on bar 7 at 82.546 s; the film is 87.9 s). At 70.6 s, once Alex's 21 words have been up 5.77 s (5.75 s needed), they clear with the replies and the box shrinks to month ten's message: "Month ten." / "Still down. Same rules." / "I'm here.", all in by 72.23 s. At 73.816 s, just before the last repeat's bar 3 downbeat, the same send runs down all 12 spokes and the replies pop back; the box clears at 75.363 s. Sound: a softer whoosh-air (0.5) peaking on that send, and pops on its first, a middle and the last reply.
- The music joins, moved in review. Bars 3 and 4 stay the repeat, as asked, so one `SPLICE` serves both jumps: on the file, bar 3 resembles bar 5, the bar it replaces (mean band-envelope correlation 0.76), and bar 4 resembles bar 2, bar 3's usual predecessor (0.75). The detected bar lines (8.745 and 4.375 s) fall 15 and 9 ms inside those downbeats' drum hits, which start at 8.730 and 4.366 s, so the old join there stepped 12,740 of 32,768 in one sample (5,658 in an ffmpeg mix of `index.html`, more than any other step within 10 ms) and ran 6 ms longer than two bars. Each join now sits in the gap just before the hit, two bars apart: out at 8.723 s, in at 4.36 s, the 1 ms candidate that steps least and departs least from the audio it replaces, even with either point a sample off. It steps 520 in the file and about 300 in the mix. The cuts fall at 69.473 and 73.836 s; the music stops at 86.926 s.

How it was checked:

- `hyperframes check --no-cache`: 0 errors. Warnings: `composition_file_too_large` (6) and `dead_stretch` (8, the world wrapper's false positives; the old 27.63 to 36.57 s stretch now reads as 25.24 to 28.91 and 29.64 to 36.54 s, because the title moved and the primer, stops and car are in the world). Contrast 20 of 20; layout clean with extra samples on the new beats (26.4, 27.5, 28.9, 64.9, 70.9, 71.3, 72.5, 73.9, 74.5, 75.5 and 83.2 s). "Month ten." in `#5D6D7E` on the grey is 4.4:1, which passes as large bold text.
- Snapshots read at the primer (25.95 to 29.4 s), the winter (64.9 to 75.9 s, with the box shrink from 70.9 to 71.17 s), around both music cuts and the second send (69.42, 69.52, 73.79, 73.85 and 73.88 s) and the finale (76.2 to 87.85 s). Seams 0.05 s either side at 16.0, 26.0, 48.0, 60.4 and 75.863 s, and the two frames that straddle 75.863 s: they match apart from motion already under way (the flow beads, the camera's last settle at 26.0 and 48.0 s, Alex's station popping on the 16.0 s drop).
- An ffmpeg approximation of the `index.html` mix: -16.4 LUFS before this round, -16.3 after; the new cues peak 1.3 dB under the film's loudest moment (the first send).
- A GSAP clip-path tween that ended on "170.0px" stepped instead of easing; it ends on "170px".
- Frames of the final MP4 at 26.5, 28.4, 29.6, 64.9, 71.0, 72.4, 74.0, 74.7, 77.3, 79.0, 83.8 and 87.5 s: the primer, "Mum buys from Alex" after it, the first message, the box emptying and refilling with month ten, the second send and its replies, the finale's names and the end card, all in place.

Weakest spots of this round:

- The primer's type is 35 px, a little under the stop signs' 36 to 39 px, to fit between the lines with air.
- No title sign is up from 70.15 to 76.86 s; Alex's box tells the winter alone.
- The joins were measured, not heard.

## Then: the crash line

- The user's call: the story scene's sign "One story for your whole circle." / "In your words, sent to every normie." becomes "You answer everyone at once." / "Calm words, plain facts.". It answers the sign before it ("Everyone turns to you at once.") and labels the two halves of Alex's message: the calm ("Remember rule one: 50% drops happen.") and the facts ("An exchange got hacked, not bitcoin.").
- Only the sign's words changed: its timing, the first send and the winter are as before. The winter has no "calm" line, so nothing else moves.
- Checked: `hyperframes check --no-cache` 0 errors, the same warnings as before. Snapshots from 62.3 to 69.9 s, and frames of the final MP4 at 63.0 and 68.5 s. Length, size and loudness are unchanged.

## Then: names and cities

- The user's call: the eight named small circles now carry their bitcoiner's name over a city, in place of the community names (Family, Mountain town, Women's circle, Surf town, Football club, Market stalls, Office, Township). A circle is one bitcoiner and their friends, so a person's name keeps it small, and the city says "everywhere". Countries stay off: a country label would read as the desk being available or legal there, and it turns a circle of 20 into a nation.
- The eight, in a loose world order: Lena / Berlin, Lucas / São Paulo and Mateo / Buenos Aires down the west edge; Tunde / Lagos, Amina / Nairobi and Priya / Mumbai along the south; Minji / Seoul and Paolo / Manila on the east edge. Names that belong in their city; not Alex, who is the hero; no city in a country where buying or selling bitcoin is banned. Minji, not the first draft's Hana: "Hana" next to "Seoul" reads as Hana Bank, which agreed in 2026 to buy a stake in the company that runs Korea's biggest crypto exchange, a company in the middle under a title that says there is none.
- Each label is two short lines, the name in Lato 800 ink over the city in Lato 700 grey (`#5d6d7e`), so it stays narrow. The generator places the taller boxes with the same rules (84 px from the side edges, off the title sign, the end card, the lines and the river; no other circle within 33 px past a label's end), and the 150 small circles now take up to 200,000 draws to fit around them (149 fit in the old 80,000).
- Only the finale changed: the small circles and their branches are laid out again around the new labels, and each label pops in once wholly in frame (77.461 to 80.345 s). Lena / Berlin also waits until it is 10 px clear of the title sign (78.0 s); in the first draft it popped in touching the sign's bottom edge for a frame.
- Checked: `hyperframes check --no-cache` 0 errors, the same warnings as before. Three independent reviewers (the MP4's frames, the names and cities checked on the web, the docs against the build), each with a skeptic re-checking every finding. Confirmed and fixed: Lena / Berlin popping in against the title sign, Hana / Seoul reading as Hana Bank, and four doc slips. Not changed, after the skeptics' re-checks: unnamed circles near Tunde, Mateo and Minji (each label still reads as naming its own circle), "São Paulo" 30 px from Sophie's name, and Lucas sharing a first name with a São Paulo bitcoiner.
- Against the previous render the sound is bit-identical, and every frame before 75.2 s matches except the headline slam (50.3 to 53.4 s), which differs only at its edges, a sub-pixel shift; the last 0.6 s before the finale differ by at most 32/255. Frames of the final MP4 show all eight labels in place at 87.5 s, Lena / Berlin clear of the sign from 78.0 s, and the tilde in "São".

## Last round (the user's eleven notes, meant for this film)

1. "The tools that resist aren't built for normies." replaces "The tools that resist don't reach normies."
2. "Alex · Bitcoiner" on the hub; "Bitcoiner: the bitcoin friend." / "Normies: the friends and family they add."; "sent to every normie."
3. Common English names: Alex is the bitcoiner; Mum, Jack, Emma, Dad, Olivia, Harry, Sam, Sophie, Tom, Grace, Joe and Lucy are the normies.
4. "Bitcoin Buddy" in orange in the reveal sign; BB on the tab and the end mark; the end card names "Bitcoin Buddy" in full under the mark.
5. and 6. The line naming where the figures came from is gone, and the figures are illustrative USD: "$100 · premium 5% / price $105,000 / per bitcoin / 95,238 sats", "Pay Alex $100", "95,238 sats" held for Mum.
7. "Custody is a bridge." / "Alex holds Mum's exact sats until" / "she's stacked enough for self-custody."
8. "Now bitcoin crashes." on the "-50%", and the mainstream headlines pile up over the capture side of the map: "Bitcoin is dead." / "BREAKING: BITCOIN IS DEAD" / "Is this the end of bitcoin?"
9. The messages riding in to Alex now carry words: four land one at a time (Mum "What's happening to bitcoin?", Sam "Should we get out now?", Sophie "Is this the dip you told us about?", Harry "Damn, I lost 50% overnight."), then the rest at once ("Going to zero?", "Are you up?", "Are you seeing this?", "Sell?", "Is my money gone?"), with Dad, Joe and Grace left at "?".
10. Alex's message: "Remember rule one: 50% drops happen. An exchange got hacked, not bitcoin. Our sats were never paper. Good time to stack." It names no exchange (no real company shown as hacked), it calls back to "paper bitcoin" from the opening, and it does not say everyone holds their own keys, because Mum's sats are held by Alex.
11. Eight of the small circles are named for communities, never countries: a country label would read as a claim that the desk is available or legal there. After a look at real bitcoin communities, six of the eight echo real kinds without naming any of them: Surf town, Township, Mountain town, Market stalls, Football club and Women's circle, beside Family and Office. A real name would read as that community using Bitcoin Buddy, and none has been asked.

## Then: the community names

- The user picked names that echo real bitcoin communities without naming any (note 11). The four long ones fit only on the west edge and in the south-east, so the eight stand three down the west edge, three in the south (Surf town by the river) and two on the east edge.
- A name now waits until it is wholly in frame before it pops in. Surf town pops in at 74.2 s, not at 73.6 s while still below the frame, so it no longer slides in cut by the bottom edge, as Book club did.
- Every name keeps 84 px from the side edges (the east edge's lines leave no more room), and no other circle sits within 33 px past a name's end, so each name reads as naming only its own circle.
- Only the finale changed. Outside its 150 circles, 24 branches and 8 names, every scene file is byte-identical to the previous cut, the sound is bit-identical, and frames 0 to 71.4 s match the previous render (four frames of the 50.5 s banner slam differ only at its edges, by under a pixel).

## Then: timing and sound (the eleven notes)

- The crash runs 12.4 s (was 10) and the story 11.1 s (was 10), so the headlines, the worries and Alex's six lines can be read; the finale runs 12.1 s.
- The bright track is 17.45 s of music, so it repeats its bars 3 and 4 (a two-bar splice at a bar line) to reach the end; the BB mark lands on its bar 7.
- The first notification now peaks on Mum's question reaching Alex: its peak is at 0.229 s, and the earlier cut placed it as if 0.08 s, 0.15 s early.
- `build/map.py` now writes `index.html` too, with every effect on a free lane.

## Then: what was checked (the community names)

- `hyperframes check`: 0 errors. Warnings kept: `composition_file_too_large` (each scene holds the whole world) and `dead_stretch` false positives (the world wrapper is excluded from the motion audit, so the map's own motion is not seen).
- Snapshots at every changed beat and at each seam 0.05 s either side (48, 60.4, 71.5 s): the seams match.
- Frames of the real MP4 at 22, 51.6, 57.9, 66, 76.5 and 83 s: every font embedded (Oswald, Lato, Playfair Display, Archivo Black), with the orange name, the headlines, the worries, Alex's message, the community names and the end card all in place.
- The community names: three independent reviewers (the MP4's frames, the names' wording and facts checked on the web, the docs against the build), with a skeptic re-checking each finding. Confirmed and fixed: Surf town cut by the bottom edge, the render path still naming the old file, and three stale names in generator comments. Also fixed: the west names' margin, and an unnamed circle 7 px past the end of "Mountain town". The wording review found no name that is a real community's exact name, no source calling "Township" or "Women's circle" offensive in this use.
- Frames of the final MP4 from 73.3 to 83 s: each name pops in whole, clear of the title sign (66 px below it at 73.9 s), the lines, the river and the end card.

## Weakest spots

- The two-bar repeat in the bright track was measured, not heard.
- The name labels are two lines tall, so two pairs stand close: Amina / Nairobi just above Priya / Mumbai (about 43 px between their boxes) and Lena / Berlin above Lucas / São Paulo (about 56 px). Every label sits 10 px from its own circle; the nearest unnamed circle past a far end is 33.5 px away at the closest (Priya / Mumbai), just over the 33 px rule. The four labels on the side edges sit 84 px from them, 12 px inside the 96 px action-safe inset.
