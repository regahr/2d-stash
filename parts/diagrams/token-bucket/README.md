# Token bucket diagram

A rate limiter you can watch: tokens drop into a bucket, each request takes one, the rest wait in an amber queue, and
when the queue is full the next one turns grey and is turned away.

![token bucket](preview.png)

## Use

Load `token-bucket.js`, then:

```js
const b = tokenBucket(hostElement, { arrivals: [1, 2, 3.6, 3.75, 3.9] });
b.draw(4.2);   // seconds; any order
```

`demo.html` plays one run.

## Knobs

| Knob | Default | Meaning |
|---|---|---|
| `capacity` | 5 | most tokens held (keep it at 8 or less) |
| `rate` | 1.25 | tokens added per second |
| `start` | 3 | tokens at time 0 |
| `queueMax` | 4 | how many may wait |
| `arrivals` | `[]` | times a request arrives |
| `duration` | 10 | how far the run is worked out, in seconds |

Colours come from the CSS variables `--paper`, `--surface`, `--ink`, `--muted` and `--warn`. The labels name the Geist
Mono font and fall back to the system monospace.
