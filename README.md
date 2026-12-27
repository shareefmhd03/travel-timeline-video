# travel-timeline-video

A [Claude Code](https://claude.com/claude-code) skill that turns your Google Maps Timeline into a vertical travel recap video: a satellite map, coloured routes drawing between cities, a running km counter and a trip count.

## You need

- your **Timeline JSON** export from Google Maps
- the **year** you want the video to cover
- Python 3.9+, Node 18+, and Chrome or Brave

## Install

```
git clone https://github.com/shareefmhd03/travel-timeline-video ~/.claude/skills/travel-timeline-video
```

## Use

Attach the file and name the year:

> Make a travel timeline video for 2026 from @Timeline.json

You get `video.mp4` (1080x1920, no sound) and `preview.jpg`.

## Privacy

The export is processed on your computer by these scripts. The town names, stays and routes the scripts print are read by Claude so it can name the places. Map images are downloaded from NASA, which can see which map areas are requested. Routes start and end at town centres, so your home is not shown, but town names and dates are.

Never commit your Timeline file. `.gitignore` blocks JSON and video files.

## Credits

Imagery: NASA Blue Marble, served by NASA's Global Imagery Browse Services (GIBS), part of NASA's Earth Observing System Data and Information System (EOSDIS).

## Licence

[MIT](LICENSE)
