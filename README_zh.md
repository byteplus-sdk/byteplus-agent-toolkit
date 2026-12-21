# BytePlus Agent Toolkit

[English](./README.md) | **简体中文**

BytePlus 核心插件提供四个 skill，用于调用 BytePlus API、检索官方文档、查找和安装 skill，以及起草使用反馈；还内置一个用于 BytePlus ModelArk 图片和视频生成的[远程 MCP 服务](#远程-mcp)。

**[安装](#安装)** · [GitHub Releases](https://github.com/byteplus-sdk/byteplus-agent-toolkit/releases) · [0.2.0 版本说明](./docs/porting-status.md)

## Plugins

<!-- BEGIN GENERATED: plugin-catalog -->
| Plugin | 产品分类 | Skills | 默认安装 |
| --- | --- | --- | --- |
| `byteplus-core` | 核心 | `byteplus-cli`、`byteplus-knowledge-search`、`byteplus-find-skills`、`byteplus-feedback` | 是 |
| `byteplus-messaging` | 通信服务 | `byteplus-messaging` | 否 |
<!-- END GENERATED: plugin-catalog -->

核心插件的 marketplace 策略为 `INSTALLED_BY_DEFAULT`。需要国际短信和 WhatsApp 模板时，可让
`byteplus-find-skills` 按需安装 `byteplus-messaging`。准备草稿无需登录，查询账号或提交操作前请参考[认证与依赖](./plugins/byteplus-messaging/skills/byteplus-messaging/references/auth.md)。

## Skills

<!-- BEGIN GENERATED: skill-catalog -->
| Skill | Plugin | 场景 |
| --- | --- | --- |
| [`byteplus-cli`](./skills/core/byteplus-cli/SKILL.md) | `byteplus-core` | 使用 bp CLI 管理 BytePlus 云资源：安装、登录、定位 API 并安全地执行 OpenAPI 调用。 |
| [`byteplus-knowledge-search`](./skills/core/byteplus-knowledge-search/SKILL.md) | `byteplus-core` | 在 docs.byteplus.com 查找并阅读 BytePlus 官方文档，回答时注明出处。 |
| [`byteplus-find-skills`](./skills/core/byteplus-find-skills/SKILL.md) | `byteplus-core` | 列出本工具包中的 BytePlus 技能，安装任务所需的技能，并检查安装状态。 |
| [`byteplus-feedback`](./skills/core/byteplus-feedback/SKILL.md) | `byteplus-core` | 整理脱敏的使用反馈（问题、能力需求、场景和成功实践），经用户确认后提交，始终不阻塞主任务。 |
| [`byteplus-messaging`](./skills/specialized/messaging/byteplus-messaging/SKILL.md) | `byteplus-messaging` | 准备国际短信和 WhatsApp 模板，申请模板，确认后发送单条或定时群发短信，查询送达结果。暂不发送 WhatsApp 消息。 |
<!-- END GENERATED: skill-catalog -->

## 安装

使用下方对应宿主的命令，从 BytePlus GitHub 仓库安装核心插件。如需固定版本，见[正式版安装手册](https://github.com/byteplus-sdk/byteplus-agent-toolkit/releases/latest/download/install.md)。

### Codex

```bash
codex plugin marketplace add byteplus-sdk/byteplus-agent-toolkit
codex plugin add byteplus-core@byteplus-skills
codex plugin list
```

### Claude Code

```text
/plugin marketplace add byteplus-sdk/byteplus-agent-toolkit
/plugin install byteplus-core@byteplus-skills
/reload-plugins
/byteplus-core:byteplus-find-skills
```

### 通用 skills CLI

```bash
npx skills add byteplus-sdk/byteplus-agent-toolkit \
  --global --yes --copy --full-depth \
  --skill byteplus-cli byteplus-knowledge-search byteplus-find-skills byteplus-feedback
```

### Antigravity CLI

Antigravity CLI（`agy`）直接从 GitHub 仓库中的插件目录安装：

```bash
agy plugin install https://github.com/byteplus-sdk/byteplus-agent-toolkit/tree/main/plugins/byteplus-core
agy plugin list
```

`agy` 会把四个 skill 复制到 `~/.gemini/config/plugins/byteplus-core`。插件在 `agy` 中不会注册
`byteplus-ark` MCP 服务，请用 [`agy mcp add` 命令](#手动添加-mcp-服务)手动添加。

如果只想安装 skill，也可以用通用 skills CLI 并指定 `antigravity-cli`。需要使用认识该 agent 的
skills CLI 版本（1.9.1 可以，1.4.4 不行），skill 会被复制到 `~/.gemini/config/skills`：

```bash
npx --yes skills@latest add byteplus-sdk/byteplus-agent-toolkit --global --yes --copy --full-depth --skill byteplus-cli byteplus-knowledge-search byteplus-find-skills byteplus-feedback --agent antigravity-cli
```

### Gemini CLI

```bash
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-cli
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-knowledge-search
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-find-skills
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-feedback
gemini skills list
```

### OpenCode

按 [OpenCode 安装说明](./.opencode/INSTALL.md) 挂载核心插件的 `skills/` 目录。

### Cursor

```text
/add-plugin byteplus-core@https://github.com/byteplus-sdk/byteplus-agent-toolkit
/byteplus-find-skills
```

## 远程 MCP

`byteplus-core` 插件内置一个名为 `byteplus-ark` 的远程 Streamable HTTP MCP 服务，地址为
`https://ark.mcp.byteplusbiz.com/mcp`。它提供 BytePlus ModelArk 的图片和视频生成能力：查看
Agent Plan 模型，生成图片，用文字、首尾帧或参考图片/视频/音频生成视频，编辑和延长视频，以及
查询、取消、删除视频任务。

- 每个请求都在 `X-Api-Key` 请求头中携带 BytePlus ModelArk **Agent Plan** 的 API Key。普通的
  按量付费 ModelArk API Key 不能用：服务把所有请求发往 Agent Plan 专属地址，该地址只接受 Agent Plan
  Key。Key 在 ModelArk 控制台的 Agent Plan 页面创建。生成会消耗该 Key 的 Agent Plan 额度。服务从每个
  请求读取 Key，不做保存。
- 在 Claude Code 和 Codex 中，插件从环境变量 `ARK_API_KEY` 读取 Key，请在启动宿主的环境中设置后
  新开会话：

  ```bash
  export ARK_API_KEY=<your-agent-plan-api-key>
  ```

- 在 Claude Code、Codex 或 Cursor 中安装插件会自动注册该服务。Claude Code 读取插件的
  [`.mcp.json`](./plugins/byteplus-core/.mcp.json)；Codex 读取由同步脚本从它生成的
  [`.codex-plugin/mcp.json`](./plugins/byteplus-core/.codex-plugin/mcp.json)。Cursor 同样读取
  `.mcp.json`，并把 `ARK_API_KEY` 作为插件变量向用户索取：在 Cursor 中配置插件时填入 Key。Cursor
  的配置按 Cursor 插件文档编写，尚未在 Cursor 中实测。
- 会话启动时不会提示缺少 Key。未设置 `ARK_API_KEY` 时：
  - Claude Code 显示服务 `✔ Connected`，每次调用工具都返回
    `AuthenticationError：The API key format is incorrect.`，后附需要 Agent Plan Key 的提示。Claude
    Code 会把字面量 `${ARK_API_KEY}` 当作 Key 发出。
  - Codex 启动后没有该服务的工具，也没有指明该服务的报错。

  完整报错见[排查](./docs/mcp/README_zh.md#排查)。
- 其他宿主（如 OpenCode、Pi 和 Antigravity CLI `agy`）从本工具包只能获得 skill，不包含该 MCP 服务，需要按下一节手动添加。其他支持
  Streamable HTTP 和自定义请求头的客户端，也可以使用同一地址并带上 `X-Api-Key` 请求头。

### 各宿主如何提供 Key

| 宿主 | 安装插件是否自动注册 | Key 的提供方式 |
|---|---|---|
| Claude Code | 是 | 环境变量 `ARK_API_KEY` |
| Codex | 是 | 环境变量 `ARK_API_KEY` |
| Cursor | 是 | 插件变量 `ARK_API_KEY`，配置插件时填写 |
| OpenCode | 否，需手动添加 | 环境变量 `ARK_API_KEY`（`{env:ARK_API_KEY}`） |
| Pi | 否，需手动添加 | 环境变量 `ARK_API_KEY`（`${ARK_API_KEY}`） |
| Antigravity CLI（`agy`） | 否，需手动添加 | 把真实 Key 以明文写入 `~/.gemini/config/mcp_config.json`。`agy` 不读取请求头中的环境变量。 |

### 手动添加 MCP 服务

以下每种配置都用 Agent Plan Key 调用 `list_tasks` 实测过。OpenCode、Pi 和 Codex 从 `ARK_API_KEY` 读取 Key；
Antigravity CLI 需要把真实 Key 写进它的配置。

OpenCode（项目中的 `opencode.json`，或 `~/.config/opencode/opencode.json`）：

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "byteplus-ark": {
      "type": "remote",
      "url": "https://ark.mcp.byteplusbiz.com/mcp",
      "headers": { "X-Api-Key": "{env:ARK_API_KEY}" },
      "oauth": false
    }
  }
}
```

未设置 `ARK_API_KEY` 时，`opencode mcp list` 显示 `SSE error: Non-200 status code (405)`。

Pi（写入 `~/.pi/agent/mcp.json`；保留单引号，避免 shell 提前展开 Key）：

```bash
pi mcp add byteplus-ark --url https://ark.mcp.byteplusbiz.com/mcp --header 'X-Api-Key=${ARK_API_KEY}'
pi mcp list
```

未设置 `ARK_API_KEY` 时，`pi mcp list` 报告无法从该环境变量解析请求头。

Antigravity CLI（`agy`）。`agy` 会按原样发送请求头的值：`${ARK_API_KEY}`、`$ARK_API_KEY` 和
`{env:ARK_API_KEY}` 都会以字面量到达服务端，ModelArk 返回 `AuthenticationError` "The API key format is
incorrect."。请把下面的占位符换成真实的 Agent Plan Key，不要写 `${ARK_API_KEY}`；参数要写在服务名之前：

```bash
agy mcp add --header "X-Api-Key: <your-agent-plan-api-key>" byteplus-ark https://ark.mcp.byteplusbiz.com/mcp
```

该命令把 Key 以明文写入 `~/.gemini/config/mcp_config.json`，条目为
`{"disabled": false, "headers": {"X-Api-Key": "…"}, "serverUrl": "https://ark.mcp.byteplusbiz.com/mcp"}`。
不要把 Key 放进会提交的项目文件。

如果不想保存 Key，也可以通过第三方 [`mcp-remote`](https://www.npmjs.com/package/mcp-remote) 桥接启动
（需要 Node.js）。由桥接程序（而非 `agy`）在 `agy` 启动服务时从 `ARK_API_KEY` 填入请求头：

```bash
agy mcp add byteplus-ark -- npx -y mcp-remote https://ark.mcp.byteplusbiz.com/mcp --header 'X-Api-Key:${ARK_API_KEY}'
```

使用桥接且未设置 `ARK_API_KEY` 时，工具调用返回与 Claude Code 相同的 `AuthenticationError`。用
`agy plugin install` 安装本插件只会安装 skill：插件的 Antigravity 清单不包含该服务，因为 `agy` 会按
字面量发送 `${ARK_API_KEY}` 请求头。请用上面的命令添加服务。

不安装插件时的 Codex（`~/.codex/config.toml`）：

```toml
[mcp_servers.byteplus-ark]
url = "https://ark.mcp.byteplusbiz.com/mcp"
env_http_headers = { "X-Api-Key" = "ARK_API_KEY" }
```

11 个工具的入参、素材格式和典型流程见 [MCP 工具说明](./docs/mcp/README_zh.md#工具说明)。

## 目录结构

```text
byteplus-agent-toolkit/
├── skills/core/                      # 核心 skill 源码
├── skills/specialized/               # 可选 skill 的生成副本
├── plugins/byteplus-messaging/       # 可选消息插件的 skill 源码
├── plugins/byteplus-core/            # 核心 plugin，skills/ 为生成副本
├── scripts/                          # 同步、校验与打包脚本
├── docs/                             # 安装手册、版本说明与 MCP 工具说明
├── rules/                            # 可选的项目规则
└── tests/
```

核心 skill 只修改 `skills/core/`。`plugins/byteplus-core/skills/`、各 plugin manifest、
marketplace 条目，以及 `BEGIN GENERATED` / `END GENERATED` 标记间的清单由
`python3 scripts/sync_plugins.py` 根据
`skills/core/byteplus-find-skills/references/catalog.json` 生成。

```bash
python3 scripts/sync_plugins.py
python3 scripts/validate_codex_plugin_layout.py
python3 -m unittest discover -s tests -v
```

## 项目 Rules

推荐在项目中加入 [`rules/byteplus-agent-rules.md`](rules/byteplus-agent-rules.md)，让 Agent
优先使用 skill、按证据确定目标、核实 API 细节。详见 [rules/README.md](rules/README.md)。

## License

[MIT](./LICENSE)
