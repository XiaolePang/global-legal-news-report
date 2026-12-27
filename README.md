# Global Legal News Daily Report

An AI-assisted workflow for monitoring public legal news, regulatory developments and litigation relevant to games and AI products.

## Workflow

```
User request / scheduled trigger
              |
              v
USER_PROMPT.md (source URLs and runtime parameters)
              |
              v
SKILL.md (collection, relevance extraction, deduplication, prioritization)
              |
              v
Bilingual legal news report with original source links
```

## Files

| File | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Reusable workflow instructions, legal taxonomy, evidence rules and report format. |
| [USER_PROMPT.md](USER_PROMPT.md) | The five public news sources, lookback window, requested languages and output length. |
| [README.md](README.md) | Invocation and deployment instructions. |

Keep the Skill and User Prompt separate so the same workflow can accept different runtime parameters without changing the legal judgment rules.

## Use in ChatGPT

1. Create a dedicated ChatGPT Project.
2. Add `SKILL.md` and `USER_PROMPT.md` as project files.
3. Add the following project instructions:

```text
When I say "Show me the daily news", "定时播报", or "生成日报":
1. Read and follow SKILL.md.
2. Execute the complete request defined in USER_PROMPT.md.
3. If my current message specifies different runtime parameters, use those parameters instead where the Skill permits.
4. Directly generate the final report.
```

4. In the project chat, send `定时播报` or `Show me the daily news`.

To run a different lookback window, send a request such as:

```text
生成日报，监控过去24小时的新闻。
```

The Skill defines 24 hours as its default; the saved User Prompt requests 72 hours, and an explicit permitted runtime override can change that.

## Use in other AI environments

- **Skill-aware agents:** install or load the Skill using the target platform's skill mechanism, then supply the User Prompt.
- **Generic agents:** use the contents of the Skill as persistent instructions and supply the User Prompt as input.
- **Scheduled automation:** configure a scheduler in the target platform and provide the Skill and User Prompt (or load them from an authorized repository). Set the desired run time and timezone separately.

Repository storage alone does not run or schedule the workflow. A compatible model, web access, and an execution environment are required. Source access may be restricted by paywalls or anti-bot measures; unavailable sources must be reported, not fabricated.

## Output

The workflow collects and assesses the same set of relevant items once, then renders English and Chinese versions with dates, priority, factual content, business relevance, original links, and source status.

It uses public information only and is intended as a monitoring aid, not a substitute for legal advice or professional review.
