# travel-timeline-video

Turn your Google Maps Timeline into a vertical travel recap video: a satellite map, coloured routes drawing between cities, a running km counter and a trip count. It is a skill for [Claude Code](https://claude.com/claude-code).

## How to use it

**1. Check you have these**

- Claude Code (desktop app or terminal)
- Git, Python 3.9+ and Node.js 18+
- Chrome or Brave

**2. Install the skill (once)**

Windows (PowerShell):

```powershell
git clone https://github.com/shareefmhd03/travel-timeline-video "$HOME/.claude/skills/travel-timeline-video"
```

Mac or Linux:

```bash
git clone https://github.com/shareefmhd03/travel-timeline-video ~/.claude/skills/travel-timeline-video
```

Then start a new Claude Code session.

**3. Export your Timeline from your phone**

- **Android:** Settings > Location > Location services > Timeline > Export Timeline data
- **iPhone:** Google Maps > profile picture > Your Timeline > settings > Export Timeline data

Copy the JSON file to your computer. Menu names vary a little, and there is only data if Timeline was turned on.

**4. Ask for the video**

Attach the file and name the year. Both are required.

```text
Make a travel timeline video for 2026 from @Timeline.json
```

**5. Check it and post**

You get `video.mp4` (1080x1920) and `preview.jpg`. Check the town names, because Claude works them out from coordinates. The video has no sound, so add a song in Instagram.

## Update

```
git -C "$HOME/.claude/skills/travel-timeline-video" pull
```

## Good to know

- A trip is a one-way journey between two towns, so there and back counts as two.
- Distances follow your recorded GPS route, so they are approximate.
- Routes that cross the 180° meridian (for example Japan to the USA over the Pacific) are not supported.
- Tested on Windows with an Android export. Mac, Linux and real iPhone exports should work but are untested; please open an issue if something breaks.

## Privacy

- Your Timeline file is processed on your computer. Claude reads the stays and routes the scripts print, so it can name the towns.
- Map images are downloaded from NASA, which can see which map areas are requested.
- Routes start and end at town centres, so your exact home is not shown. Town names and dates are.
- Do not share or commit your Timeline JSON. It is a detailed record of where you have been.

## Credits

Imagery: NASA Blue Marble, served by NASA's Global Imagery Browse Services (GIBS), part of NASA's Earth Observing System Data and Information System (EOSDIS).

## Licence

[MIT](LICENSE)
