# Install the Magic Hour media plugin

Choose one way to install the [Magic Hour skills](quickstart.md) in each project. Antigravity uses your existing Magic Hour connection. The Claude Code and Codex plugins and the Gemini CLI extension include both skills and a connection. In Cursor, you can install the creation tools and skills separately. The Hermes Agent plugin includes one general skill and a connection.

## Antigravity

Review the [plugin manifest](../.antigravity-plugin/plugin.json), then run these commands in your terminal.

```sh
agy plugin install https://github.com/magichourhq/skills
agy plugin list --json
```

Look for `magic-hour` and its skills. Try `/ai-media-quality-review` on an existing clip to check for black frames and silent sections. The [local inspection script](../skills/ai-media-quality-review/scripts/inspect_media.py) uses Python 3.9 or later, FFmpeg and FFprobe. It spends no generation credits.

The plugin installs skills only. For generation, reuse your [Magic Hour MCP](https://magichour.ai/mcp) connection or the [Magic Hour CLI](https://github.com/magichourhq/magic-hour-cli). Ask for a cost estimate before creating media. See [Antigravity's plugin guide](https://antigravity.google/docs/marketplace/) for installation options.

## Claude Code

Run these commands in your terminal:

```sh
claude plugin marketplace add magichourhq/skills --sparse .claude-plugin assets skills
claude plugin install magic-hour@magic-hour
```

`--sparse` leaves out the 76 MB of example media. Without it, the install can time out on a slow connection. If your version doesn't recognize `--sparse`, update Claude Code.

Restart or reload plugins as your client requests. The plugin also adds the Magic Hour connection. Sign in once from your terminal. Your browser opens, and you don't need an API key:

```sh
claude mcp login plugin:magic-hour:magic-hour
```

Then ask:

> Use Magic Hour to turn this portrait into an impossible scene and animate it. Help me connect if needed, verify my account, and use my existing budget. Choose the creative details, keep me recognizable and deliver the actual video.

Plugin skills are namespaced. For an explicit invocation, use `/magic-hour:magic-hour-image-to-video`. Other skills follow the same `magic-hour:<skill-name>` format. [Claude Code's plugin reference](https://code.claude.com/docs/en/plugins-reference) describes discovery and invocation.

## Codex

Run these commands in your terminal:

```sh
codex plugin marketplace add magichourhq/skills --sparse .agents --sparse .codex-plugin --sparse assets --sparse skills
codex plugin add magic-hour@magic-hour
```

`--sparse` leaves out the 76 MB of example media. If your version doesn't recognize it, update Codex.

The plugin also adds the Magic Hour connection. Sign in once. Your browser opens, and you don't need an API key:

```sh
codex mcp login magic-hour
```

Already have a connection named `magic-hour`? Skip the sign-in. Codex keeps using yours.

Start a new session if the current session has not picked up the skills. Ask for a Magic Hour workflow in plain language. If your Codex version does not expose these plugin commands, use the supported skill installation path:

```sh
npx skills add magichourhq/skills --agent codex
```

## Copilot CLI

The [Copilot package](../distribution/copilot) includes the Remotion workflow and the local media check. In a Copilot CLI session, run:

```text
/plugin install magichourhq/skills:distribution/copilot
```

Copilot opens a browser sign-in when it connects to Magic Hour. The media check works without an account.

## Cursor

For image, video and audio tools, open **Cursor Settings → Plugins** and install [Magic Hour by Cursor](https://cursor.com/marketplace/cursor/magic-hour), or run `/add-plugin magic-hour` in chat. Sign in to Magic Hour and review the access request. The [published plugin](https://github.com/cursor/plugins/tree/main/third_party/magic-hour) uses OAuth. You don't need to enter an API key.

To add this repository's workflows alongside those tools, install the skills:

```sh
npx skills add magichourhq/skills --agent cursor
```

For local development, this repository has a separate [Cursor package](../.cursor-plugin/plugin.json). It bundles the skills and uses the [Magic Hour API key](https://magichour.ai/developer?tab=api-keys) setting for its [MCP connection](../mcp.json). Skip the local package if you've already connected through the marketplace.

## Gemini CLI

Find **Magic Hour** in the [Gemini CLI extension gallery](https://geminicli.com/extensions/). [Version 1.9.0](https://github.com/magichourhq/skills/releases/tag/v1.9.0) bundles 23 skills, including Remotion, and connects to `https://mcp.magichour.ai/`.

Review the release, then install that version from your terminal:

```sh
gemini extensions install https://github.com/magichourhq/skills --ref v1.9.0
```

You can replace `v1.9.0` with a reviewed commit. Follow Gemini CLI's extension and MCP consent prompts. Enter your [Magic Hour API key](https://magichour.ai/developer?tab=api-keys) only in the **Magic Hour API key** sensitive-setting prompt. Keep it out of chat and command arguments. Gemini CLI sign-in is separate.

Start a new session, inspect `/extensions list` and `/mcp`, then ask for `get_account_info` to verify API access without generating media. Next, retrieve a saved project by its existing ID before trying a paid workflow. Keep normal tool confirmations enabled. If a connection named `magic-hour` already exists in your Gemini settings, that configuration takes precedence; reuse the working connection rather than registering a duplicate.

To replace the stored setting, use `gemini extensions config magic-hour`. See the [extension reference](https://geminicli.com/docs/extensions/reference/) for installation and update options.

The earlier native check covered 20 skills, credential reload, account access and saved-image recovery on [revision `51ffdb3`](https://github.com/magichourhq/skills/tree/51ffdb322f5cd8f159506573427edef1e8892887) with Gemini CLI 0.66.0 on Linux ARM64.

## Hermes Agent

Hermes 1.0.6 or later can install the [Magic Hour package](../distribution/hermes) and sign you in through your browser:

```sh
hermes plugins install magichourhq/skills/distribution/hermes --enable
hermes mcp login magic-hour
```

Start a new session, then ask Hermes to check your Magic Hour balance. Hermes asks for your approval before it uses Magic Hour tools. The [package README](../distribution/hermes/README.md) lists what the plugin sends to Magic Hour and when it spends credits.

## Connect once, then create

If your client needs a connection, follow [connect once](quickstart.md#connect-once). Reuse an existing connection to `https://mcp.magichour.ai/` when available. Verify `get_account_info` before spending credits. Do not paste an API key into a public issue or commit it to a project.

To update, use your client's plugin update/marketplace upgrade controls. If you installed individual skills, use the skills installer's update command instead. Keep the same installation method and retain your project's accepted references and editable source files.
