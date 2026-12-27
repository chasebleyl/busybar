# BUSY Bar emulator

Shows a BUSY Bar's front display in a web browser, so you can work on an app without a bar or while yours is busy with something else.

## Use it

You need Python 3.9 or later. From this folder, run:

```sh
python3 -m busy_emulator
```

Open http://127.0.0.1:8072, then point an app at `http://127.0.0.1:8072/api` instead of `http://10.0.4.20/api`. Only programs on this computer can reach it.

## What it copies from the bar

- `POST /api/display/draw`, `DELETE /api/display/draw` and `GET /api/screen?display=0`
- The 72x16 size and 32-color limit
- Timeouts, and the rule that another app needs a higher priority to take over the display

It draws `xpmbitmap` elements only. Text, images, animations and anything else it can't draw faithfully get an error instead of a wrong picture. It has no sound, status light, buttons or BUSY sessions, and colors on a real bar will look different from your monitor.

Run the tests with `python3 -m unittest discover`.
