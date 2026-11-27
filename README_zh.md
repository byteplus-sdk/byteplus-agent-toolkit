# BytePlus Agent Toolkit

[English](./README.md) | **简体中文**

BytePlus 核心插件提供四个 skill，用于调用 BytePlus API、检索官方文档、查找和安装 skill，以及起草使用反馈。

**[安装](#安装)** · [GitHub Releases](https://github.com/byteplus-sdk/byteplus-agent-toolkit/releases) · [0.1.0 版本说明](./docs/porting-status.md)

## Plugins

<!-- BEGIN GENERATED: plugin-catalog -->
| Plugin | 产品分类 | Skills | 默认安装 |
| --- | --- | --- | --- |
| `byteplus-core` | 核心 | `byteplus-cli`、`byteplus-knowledge-search`、`byteplus-find-skills`、`byteplus-feedback` | 是 |
<!-- END GENERATED: plugin-catalog -->

核心插件的 marketplace 策略为 `INSTALLED_BY_DEFAULT`。

## Skills

<!-- BEGIN GENERATED: skill-catalog -->
| Skill | Plugin | 场景 |
| --- | --- | --- |
| [`byteplus-cli`](./skills/core/byteplus-cli/SKILL.md) | `byteplus-core` | 使用 bp CLI 管理 BytePlus 云资源：安装、登录、定位 API 并安全地执行 OpenAPI 调用。 |
| [`byteplus-knowledge-search`](./skills/core/byteplus-knowledge-search/SKILL.md) | `byteplus-core` | 在 docs.byteplus.com 查找并阅读 BytePlus 官方文档，回答时注明出处。 |
| [`byteplus-find-skills`](./skills/core/byteplus-find-skills/SKILL.md) | `byteplus-core` | 列出本工具包中的 BytePlus 技能，安装任务所需的技能，并检查安装状态。 |
| [`byteplus-feedback`](./skills/core/byteplus-feedback/SKILL.md) | `byteplus-core` | 整理脱敏的使用反馈（问题、能力需求、场景和成功实践），经用户确认后提交，始终不阻塞主任务。 |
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

## 目录结构

```text
byteplus-agent-toolkit/
├── skills/core/                      # 核心 skill 源码
├── plugins/byteplus-core/            # 核心 plugin，skills/ 为生成副本
├── scripts/                          # 同步、校验与打包脚本
├── docs/                             # 安装手册与版本说明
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
