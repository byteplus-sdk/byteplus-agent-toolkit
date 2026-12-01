# BytePlus ModelArk MCP Tools

**English** | [简体中文](./README_zh.md)

The `byteplus-core` plugin bundles the remote MCP server `byteplus-ark`. See
[Remote MCP](../../README.md#remote-mcp) for the connection, the API key, and host support.

## Tool reference

Image generation returns results directly. Every video tool creates an asynchronous task and
returns a `task_id`; query it with `get_task`. The server keeps the request fields of the ModelArk
generation APIs, so `content`, `role`, `resolution`, `ratio`, and `duration` mean what they mean
in the ModelArk API. The tool descriptions the agent reads are written in Chinese.

| Tool | Purpose | Main inputs |
|---|---|---|
| `list_available_models` | Returns the image and video models of BytePlus Agent Plan with their features, resolutions, ratios, durations, reference limits, and quota coefficients. The table is a snapshot published with the server; whether your key can call a model is decided when you submit. | Optional `modality` (`image` or `video`). |
| `generate_image` | Text-to-image and image-to-image (style changes, multi-image fusion, marked local edits), plus layer decomposition, transparent backgrounds, image sets, and web search where the model supports them. Returns image URLs. | Required `model`. Usually `prompt`; optional `image` (URL or `data:image/<format>;base64,…`, one or several), `size`, `output_format`, `sequential_image_generation`, and the other fields of the ModelArk image API. |
| `generate_video` | Creates a video from a text prompt only. It accepts no image, video, or audio material. | Required `model`, `content` (one `text` item). Optional `resolution`, `ratio`, `duration`, `generate_audio`, `seed`, `return_last_frame`, `draft`, and other video fields. |
| `generate_video_from_frames` | Animates one image as the exact first frame, or moves from a first frame to a last frame. The images are strict frame constraints, not appearance references. | Required `model`, `content`: an optional `text` item and one `image_url` with `role=first_frame`, plus at most one with `role=last_frame`. Same optional video fields. |
| `generate_video_from_reference` | Creates a new video that takes appearance, motion, camera movement, style, or audio rhythm from reference images, videos, and audio in any combination. The prompt refers to them as "image 1", "video 1", "audio 1" in the order passed. | Required `model`, `content`: `text` plus items with `role=reference_image`, `reference_video`, or `reference_audio`. Same optional video fields. |
| `edit_video` | Edits an existing video: replace a subject, add or remove objects, change the style, or change or remove the sound. | Required `model`, `content`: a prompt that states the edit, and the source video first with `role=reference_video` (4–30 seconds). Optional reference images and audio. |
| `extend_video` | Creates a new segment after the end (or before the start) of a source video. The result usually contains only the new segment; `duration` is the length of that segment. | Required `model`, `content`: a prompt that states the direction and content, and the source video with `role=reference_video` (4–30 seconds). Optional `duration`. |
| `get_task` | Returns the status of a video task and, once it succeeds, the video URL, duration, resolution, and ratio. | Required `task_id`. Optional `wait_seconds` to wait for a state change before returning. |
| `list_tasks` | Lists the video tasks of the current API key, newest first. Use it to recover a lost `task_id`. | Optional `page_num`, `page_size`, `status`, `task_ids`, `model`. |
| `cancel_task` | Cancels a task that is still `queued`. Cancelled tasks are not billed. Running tasks cannot be cancelled. | Required `task_id`. |
| `delete_task` | Deletes the record of a finished task (`succeeded`, `failed`, `expired`, or `cancelled`). This cannot be undone, and the task and its links can no longer be queried. | Required `task_id`. |

### Materials

- Images: a public URL or `data:image/<format>;base64,…`.
- Videos: a public URL or an asset ID (`asset://…`). Base64 is not accepted.
- Audio: a public URL, `data:audio/<format>;base64,…`, or an asset ID.

ModelArk downloads every URL itself, so presigned object-storage links work while they are valid.
A local file path does not work.

### Typical workflow

1. Call `list_available_models` with `modality=image` or `video`, choose a model, and check its
   resolutions, ratios, durations, and reference limits.
2. For images, call `generate_image`. For videos, choose the tool by intent: text only, exact
   frames, references, editing, or extending.
3. Poll a video task with `get_task` and `wait_seconds` until it reaches `succeeded` or `failed`.
4. Download the results promptly. Image and video links expire after 24 hours.

ModelArk validates parameters when a request is submitted. A rejected request creates no task and
is not billed. Generation consumes the Agent Plan quota of the key, weighted by the coefficient
shown in `list_available_models`.

## Troubleshooting

The server accepts only a BytePlus ModelArk **Agent Plan** API key; a pay-as-you-go ModelArk key
does not work. The gateway in front of the server checks only that an `X-Api-Key` header is
present, so a wrong or missing key usually shows up on the first tool call, not at connection time.

| What you see | Cause | Fix |
|---|---|---|
| A tool call returns `AuthenticationError：The API key format is incorrect. Request id: …（API Key 无效或用错了地址。必须用 BytePlus Agent Plan 的专属 API Key …）` while the server shows as connected | The client sent something that is not a valid key. Claude Code, and `agy` through `mcp-remote`, send the literal text `${ARK_API_KEY}` when the variable is not set; `agy` always sends a `${…}` header literally. | Set `ARK_API_KEY` to an Agent Plan key in the environment that starts the host and open a new session. In `agy`, use one of the configurations in [Add the MCP server manually](../../README.md#add-the-mcp-server-manually). |
| Codex has no `byteplus-ark` tools and prints no error that names the server | `ARK_API_KEY` is not set, so Codex sends no header and the gateway rejects the connection with HTTP 401. | Set `ARK_API_KEY` and start a new Codex session. |
| `opencode mcp list` shows `SSE error: Non-200 status code (405)` | `ARK_API_KEY` is not set in the OpenCode environment. | Set it and restart OpenCode. |
| `pi mcp list` reports that the `X-Api-Key` header could not be resolved from `ARK_API_KEY` | The variable is not set. | Set it and restart Pi. |
| A request without the header gets HTTP 401 `{"error":"invalid_api_key","error_description":"请配置 X-Api-Key"}` | The client did not send `X-Api-Key`. | Configure the header as shown in the README. |
