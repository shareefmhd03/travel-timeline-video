---
name: travel-timeline-video
description: Turns a Google Maps Timeline export (Timeline.json) and a year into a vertical Instagram-style travel recap video - satellite map, coloured routes drawing between cities, running km counter, trip count and title - rendered to MP4 locally. Requires two inputs, the attached Timeline JSON file and the year. Use whenever the user wants a travel timeline, travel recap, year-in-travel, trip map animation, "my map had other plans" style reel, or shares a Timeline.json / location history and wants something visual from it, even if they do not say "video". Not for career timelines or for editing existing footage.
---

# Travel timeline video

Output: `video.mp4` (1080x1920, 30 fps, H.264, no sound) plus `preview.jpg`, a contact sheet of frames decoded from that MP4.

Needs Python 3.9+, Node 18+ and Chrome or Brave. Nothing to install: the browser encodes the video and map tiles come from NASA's public Blue Marble service.

## Inputs (both required)

1. **Timeline JSON**: the Google Maps Timeline export, attached or given as a path.
2. **Year**: the calendar year the video covers, for example 2026.

If either is missing, ask for it before doing anything else, and do not guess the year. The year sets the date range, the title ("My Travel Timeline 2026") and the line under the km counter. If the export has no data for that year, the scripts list the years it does cover; pass that on and ask.

## Privacy

A Timeline export is a minute-by-minute record of someone's life.

- Keep the export, `config.json`, `trips.json` and the videos in the user's project folder. Never put them in this skill's folder, a repository or an online service.
- Do not send coordinates to a geocoding service without asking. Name towns from your own knowledge and say which names you are unsure of.
- Give each place its public town-centre coordinates. Routes are cut near both ends and snapped to that centre, which keeps the user's home out of the video.
- Tell the user that town names and dates are visible, so a viewer can tell when they were away.

## 1. Get the export

If the user does not have the file yet: on Android it is in the phone's Settings app: Location > Location services > Timeline > Export Timeline data. On iPhone it is in Google Maps: profile > Your Timeline > settings > Export Timeline data. Menus vary by version, and there is only data if Timeline was on.

If the user gives a reference reel, look at it before building. Instagram's `/embed/captioned/` page often works without a login. If the link does not show a travel map, say so instead of guessing.

## 2. Survey the export

```
python scripts/survey.py Timeline.json 2026
```

It prints the dates covered (mention it if the year is only partly there), then clusters of stays (location, total hours, visits), then every stay in order, then every hop over 40 km. The file can be tens of MB, so do not read it directly.

## 3. Write config.json

```json
{
  "year": 2026,
  "places": [
    { "name": "London", "lat": 51.507, "lon": -0.128, "radius": 30, "label": "right" },
    { "name": "Manchester", "lat": 53.481, "lon": -2.242, "radius": 20, "label": "left" },
    { "name": "Oxford", "lat": 51.752, "lon": -1.258, "radius": 12, "label": "left", "minor": true, "min_hours": 2 },
    { "name": "Birmingham", "lat": 52.486, "lon": -1.890, "label": "left", "minor": true, "via": true }
  ],
  "skip": [{ "place": "Oxford", "date": "2026-03-15" }]
}
```

- `title` (optional) replaces the default title.
- `radius` (km): stays this close count as being there. Make it wide enough for the whole home area, or errands become trips.
- `min_hours` (default 4): shorter stays are ignored, which filters out stations and airports. Lower it for a real short visit.
- `skip`: ignores a stay that is not a visit, such as a train halted at night.
- `via`: a town only passed through. It gets a label when a route passes near it, but never counts as a stop.
- `label`: `top`, `bottom`, `left` or `right` of the dot. `wide_label` overrides it in the zoomed-out view.
- `minor`: hides the label in the zoomed-out view.

Leave out places under about 40 km from home unless the user wants them.

## 4. Build the trips

```
python scripts/build_trips.py Timeline.json config.json trips.json
```

One trip is a one-way journey between two places. Compare each trip's km with the Google figure and the direct distance printed beside it. A route far longer than both usually means GPS noise. Check any "unplaced stay" lines: each is either a missing place or an airport wait.

## 5. Render

```
node scripts/render.js <folder containing trips.json>
```

This starts a local server, renders in headless Chrome or Brave, writes `video.mp4` and `preview.jpg` to that folder and exits. Use `--browser <path>` if neither is found. If headless encoding fails, run `node scripts/render.js <folder> --serve` and open the printed address in a normal browser window, then press Make MP4.

The camera is automatic: places within 500 km of each other share a view, and journeys between groups use a wide view. Routes that cross the 180° meridian are not supported.

## 6. Check, then deliver

Look at `preview.jpg` every time. Labels that overlap or run off the edge are the usual problem; change `label` or `wide_label` (or `minor`), rebuild and render again. Check that the last frame's km and trip count match the build output.

When delivering, tell the user:
- the trip count and total km, and how a trip is counted
- which place names you inferred
- that distance follows the recorded GPS route, so it is approximate
- what the video reveals (see Privacy)
- that there is no sound, so they can add a song in Instagram, where music is licensed
