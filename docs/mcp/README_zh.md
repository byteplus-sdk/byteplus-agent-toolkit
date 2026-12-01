# BytePlus ModelArk MCP 工具

[English](./README.md) | **简体中文**

`byteplus-core` 插件内置远程 MCP 服务 `byteplus-ark`。连接方式、API Key 和各宿主的支持情况见[远程 MCP](../../README_zh.md#远程-mcp)。

## 工具说明

图片生成直接返回结果。视频类工具都会创建异步任务并返回 `task_id`，用 `get_task` 查询。服务沿用 ModelArk 生成接口的请求字段，`content`、`role`、`resolution`、`ratio`、`duration` 的含义与 ModelArk API 一致。Agent 读到的工具说明是中文。

| 工具 | 用途 | 主要入参 |
|---|---|---|
| `list_available_models` | 返回 BytePlus Agent Plan 的图片和视频模型，包括功能、分辨率、比例、时长、参考素材上限和抵扣系数。能力表是随服务发布的快照；当前 Key 能否调用某个模型，以提交时的结果为准。 | 可选 `modality`（`image` 或 `video`）。 |
| `generate_image` | 文生图、图生图（改风格、多图融合、在图上标记后局部编辑），模型支持时还可以做图层拆分、透明背景、组图和联网搜索。返回图片链接。 | 必填 `model`。通常要传 `prompt`；可选 `image`（URL 或 `data:image/<格式>;base64,…`，一张或多张）、`size`、`output_format`、`sequential_image_generation` 以及 ModelArk 图片接口的其他字段。 |
| `generate_video` | 只凭文字提示词生成视频，不接受图片、视频或音频素材。 | 必填 `model`、`content`（1 个 `text`）。可选 `resolution`、`ratio`、`duration`、`generate_audio`、`seed`、`return_last_frame`、`draft` 等视频字段。 |
| `generate_video_from_frames` | 让 1 张图作为确切首帧动起来，或从首帧过渡到尾帧。首尾图是严格的画面约束，不是外观参考。 | 必填 `model`、`content`：可选 1 个 `text`，1 张 `role=first_frame` 的 `image_url`，最多再加 1 张 `role=last_frame`。可选视频字段同上。 |
| `generate_video_from_reference` | 参考图片、视频、音频的外观、动作、运镜、风格或节奏，另创一条新视频，素材可任意组合。提示词按传入顺序用“图片1”“视频1”“音频1”指代。 | 必填 `model`、`content`：`text` 加若干 `role=reference_image`、`reference_video` 或 `reference_audio` 的素材。可选视频字段同上。 |
| `edit_video` | 修改已有视频：替换主体、增删物体、改风格、改或删声音。 | 必填 `model`、`content`：写明修改内容的提示词，原片放第一个且 `role=reference_video`（4–30 秒）。可再加参考图片和音频。 |
| `extend_video` | 在原片结尾之后（或开头之前）创作新片段。结果通常只包含新增片段，`duration` 是新增片段的秒数。 | 必填 `model`、`content`：写明方向和内容的提示词，原片 `role=reference_video`（4–30 秒）。可选 `duration`。 |
| `get_task` | 查询视频任务状态；成功后返回视频链接、时长、分辨率和比例。 | 必填 `task_id`。可选 `wait_seconds`，等状态变化后再返回。 |
| `list_tasks` | 按创建时间从新到旧列出当前 API Key 下的视频任务，可用来找回 `task_id`。 | 可选 `page_num`、`page_size`、`status`、`task_ids`、`model`。 |
| `cancel_task` | 取消仍在排队（`queued`）的任务，取消后不计费。运行中的任务不能取消。 | 必填 `task_id`。 |
| `delete_task` | 删除已结束（`succeeded`、`failed`、`expired`、`cancelled`）任务的记录。删除不可恢复，之后无法再查询该任务和链接。 | 必填 `task_id`。 |

### 素材

- 图片：公网 URL 或 `data:image/<格式>;base64,…`。
- 视频：公网 URL 或素材 ID（`asset://…`），不支持 base64。
- 音频：公网 URL、`data:audio/<格式>;base64,…` 或素材 ID。

所有 URL 都由 ModelArk 自己下载，所以对象存储的预签名链接在有效期内可以使用。本地文件路径不可用。

### 典型流程

1. 用 `modality=image` 或 `video` 调用 `list_available_models`，选定模型，并核对它支持的分辨率、比例、时长和参考素材上限。
2. 图片调用 `generate_image`。视频按意图选工具：纯文字、确切首尾帧、参考素材、编辑或延长。
3. 用 `get_task` 加 `wait_seconds` 轮询视频任务，直到 `succeeded` 或 `failed`。
4. 及时下载结果，图片和视频链接 24 小时后失效。

ModelArk 在提交时校验参数，被拒绝的请求不会创建任务，也不计费。生成会消耗该 Key 的 Agent Plan 额度，按 `list_available_models` 中的抵扣系数折算。

## 排查

服务只接受 BytePlus ModelArk **Agent Plan** 的 API Key，普通按量付费的 ModelArk Key 不能用。服务前面的网关
只检查是否带了 `X-Api-Key` 请求头，所以 Key 缺失或错误通常要到第一次调用工具时才会暴露，连接阶段不会报错。

| 现象 | 原因 | 处理 |
|---|---|---|
| 服务显示已连接，但工具调用返回 `AuthenticationError：The API key format is incorrect. Request id: …（API Key 无效或用错了地址。必须用 BytePlus Agent Plan 的专属 API Key …）` | 客户端发出的不是有效 Key。未设置变量时，Claude Code 以及通过 `mcp-remote` 桥接的 `agy` 会发送字面量 `${ARK_API_KEY}`；`agy` 对请求头里的 `${…}` 一律按字面量发送。 | 在启动宿主的环境中把 `ARK_API_KEY` 设为 Agent Plan Key，然后新开会话。`agy` 请改用 [手动添加 MCP 服务](../../README_zh.md#手动添加-mcp-服务) 中的配置。 |
| Codex 中没有 `byteplus-ark` 的工具，也没有指明该服务的报错 | 未设置 `ARK_API_KEY`，Codex 不发送该请求头，网关以 HTTP 401 拒绝连接。 | 设置 `ARK_API_KEY` 后新开 Codex 会话。 |
| `opencode mcp list` 显示 `SSE error: Non-200 status code (405)` | OpenCode 的环境中没有 `ARK_API_KEY`。 | 设置后重启 OpenCode。 |
| `pi mcp list` 报告无法从 `ARK_API_KEY` 解析 `X-Api-Key` 请求头 | 未设置该变量。 | 设置后重启 Pi。 |
| 不带请求头的请求收到 HTTP 401 `{"error":"invalid_api_key","error_description":"请配置 X-Api-Key"}` | 客户端没有发送 `X-Api-Key`。 | 按 README 配置请求头。 |
