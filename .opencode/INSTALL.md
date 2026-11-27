# Install in OpenCode

Clone the BytePlus toolkit from GitHub and open the checkout in OpenCode. The included
`.opencode/opencode.json` points OpenCode at the four core skills.

```sh
git clone https://github.com/byteplus-sdk/byteplus-agent-toolkit.git
cd byteplus-agent-toolkit
opencode
```

To use them in other projects, add the absolute path to the generated skills directory to your
OpenCode configuration:

```json
{
  "skills": {
    "paths": ["/path/to/byteplus-agent-toolkit/plugins/byteplus-core/skills"]
  }
}
```

Start a new session and run `opencode debug skill`. Check that `byteplus-cli`,
`byteplus-knowledge-search`, `byteplus-find-skills`, and `byteplus-feedback` appear.
To update, update the checkout. To uninstall, remove the path from the configuration.
