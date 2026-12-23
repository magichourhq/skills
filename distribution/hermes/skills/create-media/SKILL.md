---
name: create-media
description: Create, edit or retrieve images, videos, speech and music with Magic Hour. Use for text-to-video, animating a photo, face swap, lip sync, talking photos, video translation, subtitles, image editing, voiceover or songs when the user asks for Magic Hour or has it connected.
license: MIT
metadata:
  author: magichourhq
---

# Create media with Magic Hour

Deliver the finished file. A project ID alone is not a result unless the user only asked to submit the job.

## Check the connection

Use the `magic-hour` MCP tools. Hermes adds a server prefix to each tool name. Read the live schema before each call, because models, durations and required fields change.

If the tools are missing or a call says authentication is required, ask the user to run `hermes mcp login magic-hour` in a terminal and start a new session. Never ask for a key or password in chat.

## Agree on the spend

1. Call `get_account_info` for the balance and plan.
2. Call `estimate_image`, `estimate_video` or `estimate_audio` with the settings you plan to use. An estimate creates nothing and spends no credits. It also doesn't check whether the plan allows those settings.
3. Tell the user the total for every paid step. Wait for approval unless they already gave a budget that covers it.

Approval covers that job only. Don't buy credits, change plans or run extra variations.

## Pick the tool

| The user wants | Create with | Wait with |
| --- | --- | --- |
| A new image | `generate_image` | `wait_for_image_project` |
| Changes to an image | `edit_image` | `wait_for_image_project` |
| A video from a description | `create_video_from_text` | `wait_for_video_project` |
| A photo to move | `create_video_from_image` | `wait_for_video_project` |
| A portrait to speak from a recording | `create_talking_photo` | `wait_for_video_project` |
| New audio matched to a video | `create_lip_sync_video` | `wait_for_video_project` |
| A face replaced in a video | `swap_face_in_video` | `wait_for_video_project` |
| A character replaced in a video | `replace_character_in_video` | `wait_for_video_project` |
| Speech in another language | `translate_video` | `wait_for_video_project` |
| Subtitles | `add_subtitles_to_video` | `wait_for_video_project` |
| A voiceover from text | `ai_voice_generator_create_audio` | `wait_for_audio_project` |
| A song or instrumental | `generate_music` | `wait_for_audio_project` |

For anything else, such as upscaling, trimming, joining clips or removing a background, search the connected tools. If no tool fits, say so.

Use faces and voices only when the user has the right to use them.

## Upload local files

The server can't read files on the user's machine.

1. Call `get_upload_urls` with each file's type and extension.
2. Send the raw bytes to the matching `upload_url` with an HTTPS `PUT`. Don't add account credentials to that request.
3. Confirm the upload succeeded. Pass the returned `file_path` to the creation tool.

Upload only the files the user chose for this job.

## Generate once

Submit one job and keep the returned `id`. If the request fails before you get an ID, check `list_video_projects` for a new video or ask the user to check their Magic Hour library before trying again. The first request may have started a paid job.

Call the matching wait tool with that `id`. A wait timeout doesn't stop the job. Wait again with the same `id` instead of creating another project.

## Check and deliver

Download the file from the exact URL returned. Signed links expire. If one has, retrieve the same project for a new link.

Open the result when you can and compare it with the request: subject, text, crop, motion, sound and length. Say what you couldn't check. If something is wrong, name it and ask before spending more credits.

Give the user the file or link, the credits charged and the project ID.
