# Chat UI parts

Five pieces for a film that shows a chat app: a composer with a typing caret, a sent message bubble, an answer that
streams in word by word, a saved-chats rail with New chat, and an arrow pointer that clicks. No brand in them.

| Composer | Bubble |
|---|---|
| ![composer](preview-composer.png) | ![bubble](preview-bubble.png) |
| Streamed answer | Saved chats |
| ![stream](preview-stream.png) | ![rail](preview-rail.png) |
| Pointer | |
| ![pointer](preview-pointer.png) | |

## Use

Load `chat-ui.css` and `chat-ui.js`. Each call adds one part to a host element and returns `{ el, draw(t) }`.
Call `draw(t)` with the film time in seconds. Open `demo.html?part=rail` to see one alone.

```js
const box = ChatUI.composer(stage, { text: "How do rainbows form?", start: 0.3, end: 2.3, sendAt: 3 });
box.draw(1.5);
```

## Knobs

| Part | Knobs |
|---|---|
| `composer` | `text`, `start`, `end`, `sendAt`, `placeholder` |
| `bubble` | `text` (use `\n` to break lines), `at`, `dur`, `from` (rise in px) |
| `stream` | `lines`, `t0`, `t1`, `fade` (seconds per word) |
| `rail` | `title`, `chats`, `active`, `at`, `pressAt` |
| `pointer` | `from`, `to`, `exit`, `at`, `clickAt`, `leaveAt`, `fill`, `stroke` |

Colours and the font are CSS variables at the top of `chat-ui.css`. The font is only named (Geist, falling back to the
system font); add your own `@font-face` or a CDN link if you need it on every machine. The sizes suit a 1080 px wide
frame.
