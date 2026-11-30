# chromedp logo

<img src="chromedp.svg" alt="chromedp logo" width="200">

Logo for [chromedp](https://github.com/chromedp/chromedp), a Go package for
driving Chrome and other Chromium-based browsers through the
[Chrome DevTools Protocol](https://chromedevtools.github.io/devtools-protocol/).

The mark is the Chrome logo set inside a gear, to show that the browser is
being mechanized.

## Files

| File           | Description                                         |
|----------------|-----------------------------------------------------|
| `chromedp.svg` | The logo, as a 200×200 SVG with a transparent background. |
| `chromedp.png` | A 512px PNG render of the SVG.                      |
| `gen.py`       | Python script that generates `chromedp.svg`.        |
| `chromedp.json` | The logo as a Lottie animation. See [Animation](#animation). |
| `gen_lottie.py` | Python script that generates `chromedp.json` from `chromedp.svg`. |

## Animation

`chromedp.json` is the logo as a [Lottie](https://airbnb.io/lottie/)
animation. The Chrome mark turns counterclockwise, once every 12 seconds, and
the blue gear around it turns clockwise and slower, once every 18 seconds. The
motion is slow, so that it stays subtle. The animation loops every 36 seconds,
which is 3 turns of the mark and 2 turns of the gear, so it repeats with no
jump. It is 200×200, at 30 frames per second.

The shapes are vectors, made from the shapes of `chromedp.svg`, and the file
holds no image. The home page of [chromedp.dev](https://chromedp.dev) plays
it, and a click there stops it. GitHub does not play a Lottie file in a
README, so see it there.

To play it on a page with [lottie-web](https://github.com/airbnb/lottie-web):

```js
import lottie from "lottie-web/build/player/lottie_light";

lottie.loadAnimation({
  container: document.getElementById("logo"),
  renderer: "svg",
  loop: true,
  autoplay: true,
  path: "chromedp.json",
});
```

## Regenerating

```sh
python3 gen.py
rsvg-convert -w 512 chromedp.svg -o chromedp.png
python3 gen_lottie.py
```

`gen_lottie.py` reads `chromedp.svg`, so run it after `gen.py`.

The gear size, tooth count, and colors are variables at the top of `gen.py`.
