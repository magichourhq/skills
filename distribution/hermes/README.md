# Magic Hour for Hermes Agent

Create and edit images, videos, speech and music from a Hermes chat. The plugin connects Hermes to the hosted [Magic Hour MCP server](https://magichour.ai/mcp) and adds one skill, `magic-hour:create-media`, that takes a request from brief to finished file.

## Install

You need Hermes 1.0.6 or later and a [Magic Hour account](https://magichour.ai).

```sh
hermes plugins install magichourhq/skills/distribution/hermes --enable
hermes mcp login magic-hour
```

The second command opens your browser. Sign in to Magic Hour and select **Allow**. You don't need to create or paste an API key. Start a new Hermes session after you sign in.

## Try it

> Check my Magic Hour balance, then estimate a five-second 720p video of a paper boat crossing a rainy street. Wait for my approval before you generate it.

> Animate this product photo with a slow camera push. Keep the label readable. Show me the credit estimate first.

> Match this voice recording to my talking-head clip, then add subtitles. Tell me the total credits before you start.

## Before you install

- Your prompts and settings, and any media you choose to upload, go to Magic Hour. Its [privacy policy](https://magichour.ai/privacy-policy) and [terms](https://magichour.ai/terms-of-service) apply.
- Generation spends credits from the Magic Hour account you connect. The plugin asks Hermes to treat the server as untrusted, so Hermes asks you to approve its tool calls. If you choose Session or Always, Hermes stops asking for that tool.
- Hermes stores your sign-in. This package contains no credentials.
- The package contains only configuration and Markdown. It adds no local program, background process or telemetry. To upload a local file, the skill has Hermes send it to a temporary Magic Hour upload link.
- Magic Hour serves the tools at runtime, so the tool list can change without a new version of this package. Magic Hour records tool calls on its server. That includes a short task summary when Hermes sends one.

For focused workflows such as product ads, music videos and Remotion, browse the [full skill collection](https://github.com/magichourhq/skills#choose-your-workflow).

## License

[MIT](LICENSE)
