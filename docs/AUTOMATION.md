# Daily autonomous development

## Current owner decision

Paid coding automation is disabled. The repository contains a schedule and a real agent execution step, but it is **not an active autonomous coding service** until configuration and a first end-to-end test succeed. A successful disabled preflight only proves that the gate works.

The cron expression `0 15 * * *` means 20:00 Asia/Karachi, which stays UTC+5 year-round. GitHub schedules can be delayed and must exist on the default branch. Public repository schedules may be disabled after inactivity; monitor actual run history.

## Execution and trust boundaries

1. Preflight checks explicit enablement, a model, a protected API secret and the absence of an existing open daily PR.
2. A read-only job checks out the exact main commit and runs the official Codex action with `workspace-write` and `drop-sudo`.
3. Only allowlisted engineering/docs paths are staged into a patch artifact. Empty and docs-only patches fail.
4. A separate credential-free job validates paths, applies the patch and runs lint, tests, security auditing and configuration checks.
5. A fresh publisher validates paths again, commits as `github-actions[bot]`, pushes a unique `dev/daily-agent-RUN_ID` branch, opens a draft PR and dispatches CI. It never runs the modified application code while holding a write token.
6. The owner reviews and merges after required checks. Each run uses a unique branch; no force push is needed. Unmerged daily PRs pause further coding to avoid conflicting backlog claims.

The automation cannot edit workflows, dependencies, scripts or its own policy. Such backlog tasks require separately reviewed work. No automatic merge or cloud apply exists. All progress must report actual evidence. Agent-authored data and docs cannot be treated as trusted shell input.

## Activation checklist — only after owner authorizes paid use

- Configure provider-side billing limits/alerts. A workflow timeout is not a dollar cap.
- Add `OPENAI_API_KEY` using the GitHub secret UI or `gh secret set`; never put it in chat or the repository.
- Set `CODEX_MODEL` to a currently supported coding model available to the API project.
- Allow GitHub Actions to create pull requests in repository settings.
- Verify branch protection requires PR review and passing `test`, `postgres` and `container` checks.
- Set `DAILY_AGENT_ENABLED=true` only after spending is authorized.
- Dispatch `daily-development.yml`. Inspect agent logs, test outcomes, a meaningful bot commit and the resulting draft PR. Validate exact changed paths, report content, attribution and CI checks.
- Record the successful run and PR URLs in STATUS. Until then, label it configured/unverified, not active.
- To stop paid work, set `DAILY_AGENT_ENABLED=false`; the next scheduled preflight exits without an agent call.

Native desktop scheduled tasks can work on a local project while the computer and app remain running. This tool session does not expose a supported native coding-schedule creation tool. No undocumented scheduler files or account authentication tokens are repurposed.

Official references: [Codex GitHub Action](https://learn.chatgpt.com/docs/github-action), [scheduled tasks](https://learn.chatgpt.com/docs/automations), [GitHub schedule events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
