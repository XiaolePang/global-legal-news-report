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
| [tools/firecrawl.py](tools/firecrawl.py) | Optional Firecrawl webpage retrieval fallback (Python standard library). |
| [.env.example](.env.example) | Local credential configuration template; contains no real key. |
| [.gitignore](.gitignore) | Prevents local credential and cache files from being committed. |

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

## Optional Firecrawl fallback

The Skill first uses the execution platform's available web tools. If a source is inaccessible or its usable content is missing, it can try Firecrawl once for that public URL.

### Local setup (Codex, Claude Code, or terminal)

1. Download or clone this repository; open its root directory.
2. Ensure Python 3 is installed (no additional packages are required).
3. Copy the example configuration:

   ```bash
   cp .env.example .env
   ```

4. Open the new local `.env` in a text editor and replace the placeholder with **your own** Firecrawl API Key. Alternatively, supply `FIRECRAWL_API_KEY` as a secure environment variable; the environment variable takes precedence.
5. Test the tool from the repository root (one live API request):

   ```bash
   python3 tools/firecrawl.py "https://iapp.org/news"
   ```

   On success it returns JSON with Markdown, discovered links and metadata. On failure it returns a JSON error and a nonzero exit code. The tool makes one scrape request per invocation and does not retry automatically.

6. Load `SKILL.md` and execute `USER_PROMPT.md`. The Skill will use the Firecrawl fallback only when necessary and available.

**Never commit the real `.env` file, paste the key into prompts, or expose it in logs.** Every user configures their own key. The repository contains a placeholder only; it does not provide access to the repository owner's Firecrawl account.

### ChatGPT

Connect the Firecrawl app/connector if available for your account, or configure an approved API/MCP integration. Upload the Skill and User Prompt to your project; the Skill can select the connected tool. Uploading the Python script alone does not give an ordinary ChatGPT project an external API execution capability.

### Other platforms and scheduled runs

A platform with HTTP request support can call Firecrawl directly, using its own secure credential store. For a local scheduled agent, make the environment variable available to the runner. For GitHub Actions, store the credential in repository or environment Secrets and explicitly supply it to the workflow. No GitHub Actions schedule is installed by this repository.

Official API documentation: [Firecrawl Scrape](https://docs.firecrawl.dev/features/scrape).

## Output

The workflow collects and assesses the same set of relevant items once, then renders English and Chinese versions with dates, priority, factual content, business relevance, original links, and source status.

It uses public information only and is intended as a monitoring aid, not a substitute for legal advice or professional review.
