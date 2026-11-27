---
name: byteplus-feedback
description: >-
  Help users draft and, when authorized, submit feedback to byteplus-sdk/byteplus-agent-toolkit:
  skill problems, missing capabilities, cloud scenarios, and successful Agent workflows.
  Use for explicit feedback or sharing requests, or an optional invitation at a natural summary
  after BytePlus CLI errors or an incompletely solved task. Feedback never blocks the main task.
license: MIT
---

# BytePlus Feedback

Help users share practical experience of managing cloud services with an Agent: benefits,
difficulties encountered, and capabilities they would like to use. A short description of the
scenario is sufficient; a diagnosis or proposed implementation is optional.

Draft feedback in the conversation. With the user’s approval, submit the reviewed text to the **`byteplus-sdk/byteplus-agent-toolkit`** issue tracker on GitHub.
[Feedback form](https://github.com/byteplus-sdk/byteplus-agent-toolkit/issues/new?template=feedback.yml)
· [Community and privacy guidance](https://github.com/byteplus-sdk/byteplus-agent-toolkit/blob/main/.github/FEEDBACK_GUIDELINES.md).

## Keep the main task moving

- An error or incomplete result is permission for an optional invitation, never permission to
  publish. Continue authorized diagnosis, recovery, and remaining work first. Mention feedback
  at a natural summary, at most once per conversation across all skills. If declined, ignored, or already
  offered, continue without another reminder. Routine success needs no solicitation; help share
  a successful scenario when the user expresses interest.
- Keep an unsolicited invitation to one short sentence with the form link. Do not wait for an
  answer or start drafting, searching issues, collecting logs, installing tools/skills, logging
  in, or opening a browser just to invite feedback. Write it in the user's language. Example:
  "If you would like to report what was left unsolved here, describe the scenario in the
  [feedback form](https://github.com/byteplus-sdk/byteplus-agent-toolkit/issues/new?template=feedback.yml);
  it does not hold up the current task."
- Once the user asks for feedback, handle it as an optional side task. Missing details, unavailable
  GitHub access, declined publication, or submission failure never become prerequisites for cloud
  work. Preserve the draft in the conversation and return to remaining work. Never repeat cloud
  mutations or reproduce an incident just to obtain feedback evidence.

## One sentence → one preview → a result

The user can say "I'd like to report a problem I ran into: ..." or "share how this deployment
went", in any language, or invoke `byteplus-feedback` in their host. This skill does not add a
`/feedback` command, and `bp` has no feedback command; use the host's own skill invocation. Keep
the interaction conversational:

1. **Draft from context.** Reuse the user's sentence and the relevant conversation. Infer the
   optional category (skill problem, capability request, scenario need, or success story), title,
   and known product/skill details. Ask at most one short question only when there is no usable
   experience to describe. Otherwise leave missing details out; never turn this into a questionnaire.
2. **Show one compact preview.** Present `[Feedback] <short title>` and a short paragraph explaining
   the goal, experience, and desired change or value, as far as they are known. Add an optional
   "Details" paragraph only when existing sanitized evidence helps. Versions, reproduction steps,
   logs, and a separate emotion rating are not required. Use clear, professional wording in the
   user's language and accurately retain their reported experience and concerns. Do not invent
   root causes, results, time savings, or maintainer commitments.
3. **Offer one publication decision.** Identify the public repository next to the exact preview
   and link the community/privacy guidance as a reminder for public sharing.
   The user can send it, edit it, or leave it as a draft. A drafting request does not authorize
   publication; use existing explicit authorization if it already covers this exact content and
   destination. Otherwise ask once whether to publish, without pausing unrelated main work.

Example draft for review:

> **[Feedback] Verify that the service is reachable after a deployment**
>
> The agent deployed a test application and created the resources, but did not check that the
> service was reachable. It would help if the deployment ended with an availability check and
> reported the result.
>
> This will be published to `byteplus-sdk/byteplus-agent-toolkit`, which is public, with only
> the sanitized text above. Check it for sensitive information and see the
> [feedback guidelines](https://github.com/byteplus-sdk/byteplus-agent-toolkit/blob/main/.github/FEEDBACK_GUIDELINES.md).
> You can send it, edit it, or keep it as a draft.

For an active incident, continue troubleshooting or official support; a public issue carries no
response-time or resolution guarantee.

## Review for public sharing

Before any issue search, URL prefill, attachment, or submission, minimize and redact the data.
The issue will be **public**. Include only information necessary to understand the scenario:

- Remove AK/SK, tokens, cookies, authorization headers, signed URLs, passwords, personal/customer
  data, private endpoints, local absolute paths, and confidential business content. Replace account
  IDs with `<account-id>`, resource IDs with prefix-preserving forms such as `vpc-<id>` and
  `clb-<id>`, and real TRNs with `<resource-trn>`. Check titles, screenshots and attachments too.
- Prefer a short sanitized excerpt to entire transcripts, configuration files, or logs. Do not
  inspect credential stores or collect more cloud data for feedback. If safe redaction is uncertain,
  omit the detail. Security vulnerabilities or suspected credential exposure belong in the project's
  available private security reporting channel or official BytePlus support, not a public issue;
  do not invent a private contact or upload exploit details.
- Follow the [GitHub Community Guidelines](https://docs.github.com/en/site-policy/github-terms/github-community-guidelines).
  Welcome reports of problems encountered during use and suggestions for improvement. Focus on
  facts, evidence, and impact. Personal attacks, harassment, discrimination, hate speech, threats,
  and disclosure of others' private information are unacceptable; maintainers will directly close
  issues containing such violations. If a draft contains an attack, offer a factual rewrite that
  preserves the underlying concern; do not publish the attacking text.

## Deliver or submit

Use an available authorized GitHub integration or browser after the publication decision above.
There is no mandatory executable or environment-variable dependency. The form's public-sharing
guidance is informational, with no checkbox or separate agreement step. Authorization for the exact
content and public submission remains required. Do not require an issue search. If a matching issue
is already known or the user asks to find one, search only sanitized keywords; commenting on an
existing thread requires authorization for that destination too.

| Outcome | Finish the feedback side task |
| --- | --- |
| Submission verified by returned URL or read-back | Briefly acknowledge the contribution and return the issue link. |
| Draft only, no GitHub access, or definite submission failure | Mark "not submitted"; return the copyable draft and form link without requiring login, installation, or a new conversation. Help set up access only if requested. |
| Creation timed out and may have succeeded | Check for a matching issue before any retry. If unverifiable, mark "submission unconfirmed", preserve the draft, and stop this attempt to avoid duplicates. |

Continue remaining authorized main work immediately. No outcome requires waiting for a maintainer.
