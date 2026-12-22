# Magic Hour Remotion plugin for GitHub Copilot

Build a [Remotion](https://www.remotion.dev) video in your repository, with generated voiceovers, images and clips from [Magic Hour](https://magichour.ai/mcp). A second skill checks finished media on your machine and works without an account.

Magic Hour maintains this plugin.

## What it adds

| Skill | What Copilot does with it |
| --- | --- |
| [`magic-hour-remotion`](skills/magic-hour-remotion/SKILL.md) | Keeps titles, captions, charts and logos in React. Generates only the voiceover, stills and footage that code can't draw. Sets scene lengths from the measured audio. |
| [`ai-media-quality-review`](skills/ai-media-quality-review/SKILL.md) | Runs a local Python script that saves a contact sheet, the first and last frames, and a report of black frames and silent sections. |

The Remotion skill stores each generated file with a hash of its inputs. When you change a layout, font or caption, Copilot reuses the files you already paid for. If a job is interrupted, it looks up the saved project before it starts another one. Job records stay in an untracked `.magic-hour/` folder, outside the bundle Remotion publishes.

## Try it

Check a file. This needs no account:

> Check `out/intro.mp4` for black frames, silent gaps and a clipped ending. Show me the contact sheet.

Plan a video before you spend anything:

> Plan a 30-second release video for this repository in Remotion. Read the changelog, keep all text in React, and list the voiceover and footage you'd generate with a credit estimate. Don't generate anything yet.

Change a finished video:

> Shorten the headline in scene 2 and render again. Reuse the existing voiceover and clips.

## Requirements

- **Media check:** Python 3.9 or later, FFmpeg and FFprobe.
- **Remotion:** Node.js and a Remotion project. Check whether your company needs a [Remotion license](https://www.remotion.dev/license).
- **Generated media:** a Magic Hour account with credits. Copilot opens a browser sign-in when it connects to the `magic-hour` MCP server.

## What leaves your machine

The media check runs locally and sends nothing. When you generate media, your prompts, settings and the files you choose to upload go to Magic Hour. Its server also records tool calls. Paid jobs use credits from your account, so set a limit in your request.

## Example report

This is the review of the [Nori explainer](https://github.com/magichourhq/skills/tree/main/examples/nori-explainer), a 19-second video in this repository. The report found the short pause that was left at the end on purpose.

```json
{
  "media_type": "video",
  "duration_seconds": 19.31,
  "black_segments": [],
  "silence_segments": [
    { "start": 18.6536, "end": 19.328, "duration": 0.674417 }
  ],
  "visual": { "width": 1280, "height": 720 },
  "video": { "frame_rate": "24/1", "frames": "463" }
}
```

A clean report doesn't prove that a video looks or sounds right. The skill still has Copilot inspect the frames and tell you what it couldn't check.

## License

[MIT](LICENSE)
