# Morning Timekeeper

[![License: PolyForm Noncommercial 1.0.0](https://img.shields.io/badge/license-PolyForm%20Noncommercial%201.0.0-blue)](LICENSE.md)

A visual morning timer that helps kids understand time. It runs on a Synology NAS and is shown full screen on an iPad in the kitchen.

A big coloured ring shows how much time is left for the current task (stand up, brush teeth and dress, eat, shoes and jacket). A small ring in the corner shows how long until we leave for school. Each task has its own colour and picture. The ring turns orange near the end, a chime plays when a new task starts, and a "Time for school!" screen celebrates at the end.

![Timer running](docs/screenshots/run.png)

| Last 2 minutes | Time for school | Portrait |
|---|---|---|
| ![Warning](docs/screenshots/warn.png) | ![Celebration](docs/screenshots/party.png) | ![Portrait](docs/screenshots/portrait.png) |

| Edit screen | In Greek |
|---|---|
| ![Settings](docs/screenshots/settings.png) | ![Greek](docs/screenshots/greek.png) |

| Stars at the end of the morning | Star stats |
|---|---|
| ![Stars](docs/screenshots/stars-party.png) | ![Star stats](docs/screenshots/stars-stats.png) |

| Time to school in the middle | Clock settings |
|---|---|
| ![School clock in the middle](docs/screenshots/school-center.png) | ![Clock settings](docs/screenshots/settings-clocks.png) |

---

## Features

- **Ring timer like a kitchen timer.** The colour fills clockwise from 0 and shrinks back as time runs out, with the remaining time (`12:58`) in the middle and minute numbers around the outside.
- **Same scale for every task.** By default one full circle is 20 minutes, so a 10-minute task starts as half a circle. You can choose 15, 20, 30 or 60 minutes.
- **"School in" ring** in the top-right corner, on a 60-minute scale.
- **Choose the big clock.** The middle can show the current task (with "School in" top-right) or the time left until school, on a 60-minute dial; the current task then moves to the top-right.
- **Clock colours.** Pick colours for the task clock, the school clock and the warning. "Each task its own colour" turns the school clock into coloured slices, one per remaining task.
- **Task strip** across the top, with ticks for finished tasks.
- **Orange warning** in the last 1, 2, 3 or 5 minutes, with "Almost done — hurry up!".
- **Chime** when each task starts, and a short tune at departure time.
- **"Time for school!" screen** for 30 minutes after the last task ends.
- **School days only.** On other days it shows "No school today!".
- **7 languages:** English, Français, Deutsch, Italiano, Polski, Ελληνικά, Español.
- **Editable on the screen:** task names, pictures, start and end times, add or remove tasks, warning length, clock size, chime, school days and language.
- **Stars for each child.** On the "Time for school!" screen, hold a child's name for 1 second to give (or take back) today's star.
- **Star stats.** A month calendar for each child shows every day's star, plus this week, this month, days in a row and all stars. You can give or fix stars for past days.
- **Kid-proof settings.** You have to press and hold the settings button for 1 second to open them.
- **Settings are saved on the NAS**, so they survive restarts and can be changed from any device on the home network.
- **Works landscape and portrait**, and can be added to the iPad home screen as a full-screen app.
- **No dependencies.** The server uses only the Python standard library, and the app is a single HTML file with no framework.

## Default schedule

| # | Task | Starts | Ends |
|---|---|---|---|
| 1 | Stand up | 06:50 | 07:10 |
| 2 | Brush teeth + Dress | 07:10 | 07:25 |
| 3 | Eat | 07:25 | 07:35 |
| 4 | Shoes + Jacket → go to school | 07:35 | 07:45 |

## How it works

```
iPad (Safari, home-screen app)  ──http──▶  NAS :8700  (container "timekeeper")
        │                                        │
        │  timer runs on the iPad's own clock    ├─ serves app/static/index.html
        │                                        └─ GET/PUT /api/settings  ──▶  /data/settings.json
```

- The page does all the timing in the browser, using the iPad's clock.
- `server.py` serves the page and stores the settings in `/data/settings.json`. That file is mapped to `/volume1/docker/timekeeper/data` on the NAS.
- The iPad also keeps a local copy of the settings, so the timer still works if the NAS is briefly unreachable.
- The iPad reloads the settings every 5 minutes, so a change made from a phone shows up by itself.

## Project structure

```
morning-timekeeper/
├── app/
│   ├── server.py                 # tiny web server (Python standard library only)
│   └── static/
│       ├── index.html            # the whole app: timer, settings, translations
│       ├── manifest.json         # home-screen app info
│       ├── apple-touch-icon.png  # iPad home-screen icon
│       └── icon-512.png
├── data/                         # settings.json is written here at runtime (not in Git)
├── docs/screenshots/
├── Dockerfile
├── docker-compose.yml            # Option A: Portainer builds from this Git repo
├── docker-compose.filestation.yml# Option B: files copied to the NAS by hand
└── README.md
```

---

## Install on the Synology NAS

Requirements: Synology DSM 7 with Container Manager and Portainer. The app uses port **8700**.

> **Already deployed the File Station version?** In Portainer, open **Stacks → timekeeper → Delete this stack** before you use Option A. Both use the container name `timekeeper`. Your settings stay safe in `/volume1/docker/timekeeper/data`.

### Option A — Portainer straight from GitHub (recommended)

**1. Create the data folder.** In **File Station**, open the shared folder **docker**. Create a folder `timekeeper`, and inside it a folder `data`.

**2. Create the stack in Portainer.**
1. Open `https://<NAS-IP>:9443` and choose the **local** environment.
2. Go to **Stacks → + Add stack**.
3. **Name:** `timekeeper`
4. **Build method:** **Repository**
5. **Repository URL:** `https://github.com/OrestisEv/morning-timekeeper`
6. **Repository reference:** `refs/heads/main`
7. **Compose path:** `docker-compose.yml`
8. Leave **Authentication** off, because the repo is public.
9. Optional, for automatic updates: turn on **GitOps updates**, choose **Mechanism: Polling** and set **Fetch interval** to `5m`.
10. Click **Deploy the stack**. The first build takes about a minute, because it downloads the small Python image.

**Updating later:** with GitOps updates on, Portainer checks GitHub every 5 minutes and rebuilds by itself when something changed. Without it, go to **Stacks → timekeeper → Pull and redeploy**. Either way, your settings are kept.

### Option B — Copy the files by hand (File Station)

1. In **File Station**, create this layout under the shared folder **docker** and upload the files from this repo:
   ```
   docker/timekeeper/
   ├── data/                       (empty)
   └── app/
       ├── server.py
       └── static/  index.html, manifest.json, apple-touch-icon.png, icon-512.png
   ```
2. In Portainer, go to **Stacks → + Add stack**. Name it `timekeeper`, choose **Web editor**, paste the contents of `docker-compose.filestation.yml`, and click **Deploy the stack**.

**Updating later:** replace `index.html` in File Station and reload the page; no restart is needed. If `server.py` changes, restart the container in Portainer.

### Check that it runs

1. In Portainer, go to **Containers**. `timekeeper` should say **running**.
2. Its **Logs** should show `Morning Timekeeper running on port 8700`.
3. In a browser, open `http://<NAS-IP>:8700`. You should see **Tap to start**.
4. Optional: `http://<NAS-IP>:8700/health` should answer `{"ok": true}`.

---

## Set up the iPad (once)

1. In **Safari**, open `http://<NAS-IP>:8700`.
2. Tap **Share → Add to Home Screen**, name it `Timekeeper`, and tap **Add**. Open it from that icon to get full screen with no Safari bars.
3. **Keep the screen on:** go to **Settings → Display & Brightness → Auto-Lock → Never**.
   (The browser's "keep awake" feature only works on `https://` pages, so on a home network this setting is the reliable way.)
4. **Optional, keeps the kids in the app:** go to **Settings → Accessibility → Guided Access**, turn it on, and set **Display Auto-Lock → Never**. Then triple-click the top button while the app is open.
5. Keep the iPad plugged in and the volume up.

## Every morning

Open **Timekeeper** and tap **Tap to start**. iPads only allow sound after a tap, so this is needed each time the app is opened. If the app stays open overnight, it keeps running.

| When | What the screen shows |
|---|---|
| Before the first task | "Good morning! We start at 6:50" |
| During the tasks | Ring timer, task card, task strip, "School in" mini ring |
| Last *n* minutes of a task | Ring and text turn orange: "Almost done — hurry up!" |
| End of the last task (+30 min) | "Time for school!" with confetti and all tasks ticked |
| Later | "See you tomorrow!" |
| Not a school day | "No school today!" |

## Stars

1. **Add your children once:** open settings (hold the top-left button), go to **Children → + Add child**, type each name and tap **Save**. A ⭐ button then appears next to the settings button.
2. **Give stars at the end of the morning:** the "Time for school!" screen shows a card for each child. **Hold a card for 1 second** to give that child today's star, and hold again to take it back. A quick tap only shows a reminder, so the kids can't give themselves stars. Stars can still be given from the "See you tomorrow!" screen later that day.
3. **See the stats:** tap the ⭐ button, top-left. Each child gets:
   - a month calendar: ⭐ = got the star, a small dash = school day without a star, grey = not a school day. Use ‹ › to change month.
   - **This week** (stars out of school days), **This month**, **In a row** (school days in a row with a star) and **All stars**.
4. **Fix or give stars for past days:** in the stats, **hold "Edit stars" for 1 second**, tap any day to give or remove a star, then tap **Done**.

The children's names and their stars are saved only on your NAS (`settings.json` and `stars.json` in the data folder), not in this repo.

## Changing the settings

**Press and hold** the settings button (top-left) for **1 second**. A quick tap just shows a reminder to hold it.

| Setting | What it does |
|---|---|
| Language | English, Français, Deutsch, Italiano, Polski, Ελληνικά, Español. Default task names follow the language, and names you typed yourself stay as written. |
| Tasks | Name, picture (Sunrise, Tooth + T-shirt, Breakfast bowl, Shoe + Jacket, Backpack, Star), start and end time. You can add and remove tasks. |
| Leave for school | Shown automatically: the end of the last task. |
| Turn orange before the end | 1, 2, 3 or 5 minutes. |
| Clock size | Minutes in one full circle: 15, 20, 30 or 60. |
| Chime | Sound when a new task starts. |
| Children | Names of the children who get stars. Removing a child hides them but keeps their old stars. |
| Big clock in the middle | **Current task** (default; "School in" sits top-right), or **Time to school** (60-minute dial in the middle; the current task's clock sits top-right). |
| Task clock colour | **Each task its own colour** (default), one of 9 colours, or any colour from the picker. |
| School clock colour | One colour (default dark blue), or **Each task its own colour**, which shows the rest of the morning as coloured slices. |
| Warning colour | Colour used for the last minutes of a task (default orange). |
| School days | The days the timer runs. Default is Monday to Friday. |

**Save** writes everything to the NAS. You can also open `http://<NAS-IP>:8700` on a phone and change the settings there; the iPad picks the changes up within 5 minutes.

---

## Settings file and API

Two files live in `/volume1/docker/timekeeper/data`: `settings.json` and `stars.json`.

`settings.json`:

```json
{
  "lang": "en",
  "warnMinutes": 2,
  "chime": true,
  "dialMinutes": 20,
  "days": [1, 2, 3, 4, 5],
  "layout": "task",
  "taskColor": "auto",
  "schoolColor": "#1F2544",
  "warnColor": "#E8590C",
  "kids": [ { "id": "k1a2b3c4", "name": "Lily" } ],
  "tasks": [
    { "key": 0, "name": null, "icon": "sun",   "start": "06:50", "end": "07:10" },
    { "key": 1, "name": null, "icon": "teeth", "start": "07:10", "end": "07:25" },
    { "key": 2, "name": null, "icon": "eat",   "start": "07:25", "end": "07:35" },
    { "key": 3, "name": null, "icon": "shoe",  "start": "07:35", "end": "07:45" }
  ]
}
```

- `days` uses 0 = Sunday … 6 = Saturday.
- `key` points to a built-in task name, which is translated into the chosen language. A `name` set to text replaces it.
- `icon` is one of `sun`, `teeth`, `eat`, `shoe`, `bag`, `star`.
- `layout` is `task` or `school` (which clock is big in the middle).
- `taskColor` and `schoolColor` are `auto` or a colour like `#2F6FE0`. `warnColor` is a colour.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/` | The app |
| `GET` | `/api/settings` | Current settings (`{}` if none saved yet) |
| `PUT` | `/api/settings` | Save settings (JSON, max 64 KB) |
| `GET` | `/api/stars` | All stars: `{"2026-12-08": {"k1a2b3c4": true}}` |
| `POST` | `/api/stars` | Give or remove one star: `{"date": "2026-12-08", "kid": "k1a2b3c4", "star": true}` |
| `GET` | `/health` | `{"ok": true}` |

## Troubleshooting

| Problem | Fix |
|---|---|
| Page doesn't load | Check that the container is running in Portainer, and that you used `http://` (not `https://`) and port `8700`. |
| "Could not save. Is the NAS on?" | Make sure `/volume1/docker/timekeeper/data` exists, then restart the container. |
| No sound | Tap **Tap to start**, turn the volume up, and check that **Chime** is on in settings. |
| Screen goes dark | Set **Auto-Lock → Never**, or use Guided Access with **Display Auto-Lock → Never**. |
| Wrong times | The app uses the iPad's clock. Check **Settings → General → Date & Time**. |

## Notes and limits

- **Home network only.** The NAS isn't exposed to the internet. It also works over Tailscale if the iPad is on your tailnet.
- **The rounded font (Fredoka) loads from Google Fonts.** Without internet, the iPad uses its normal font. Greek uses *M PLUS Rounded 1c*, because Fredoka has no Greek letters.
- **The translations haven't been checked by native speakers yet.** Corrections are welcome.

## Ideas for later

- Show the next task during a gap between tasks.
- Separate schedules for different days, such as a shorter Wednesday.
- Optional spoken announcements ("Time to eat!").
- HTTPS through the NAS reverse proxy, so the screen can stay awake without changing Auto-Lock.

## Licence

Copyright © 2026 Orestis Evangelatos.

This project is released under the **[PolyForm Noncommercial License 1.0.0](LICENSE.md)**.

- ✅ **You can** use it at home, at school, or in a charity or other non-profit. You can also fork it, change it and share your version.
- ✅ **When you share it,** include the licence and the `Required Notice:` line from [LICENSE.md](LICENSE.md).
- ❌ **You can't** use it for anything commercial. That includes selling it, building a paid product or service on it, or using it in a business.

If you'd like to use it commercially, open an issue to ask.

> Note: because it forbids commercial use, this is a *source-available* licence, not an OSI-approved "open source" licence.
