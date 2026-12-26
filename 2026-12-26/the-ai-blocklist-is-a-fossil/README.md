# Build #108: The AI Blocklist Is a Fossil

**Topic:** tech-industry · **Date:** 2026-12-26 · Musing with Mike

The standard story says publishers are closing the web to AI. A smarter
version of the story says they are unbundling it: block the training
crawler, welcome the search crawler that sends traffic back. I wanted to
know which one the actual files support, so I read the robots.txt of the
Majestic Million's top 1,000 domains plus a stratified sample of 1,000
more from ranks 1,001 to 11,000, and parsed every rule for 23 AI crawler
tokens. 758 of the top 1,000 and 683 of the sample returned a readable
file. I also checked the top 1,000 for llms.txt.

Neither story survives. What the files show is a fossil record. Block
rates track how long a bot's name has been circulating in copy-pasted
blocklists, not what the bot does. The web did not make a decision about
AI search crawlers. It mostly never got around to naming them.

## Findings

**1. Two thirds of the elite web never mentions AI at all.** 65% of
readable top-1,000 robots.txt files name none of the 23 AI bots. Only
27% fully block at least one. The "closing web" is real but it is a
minority position, concentrated in a template: sites that block tend to
block 13 or more bots at once, while almost nobody blocks just one to
three. Blocking is all-or-nothing because it is copied, not chosen.

![Block rate by bot](charts/block_rate_by_bot.png)

**2. Training bots get blocked about twice as often as their search and
user-fetch successors, but by omission, not by welcome.** GPTBot is fully
blocked by 18.5% of the top 1,000; OAI-SearchBot by 7.5%. ClaudeBot
18.1%; Claude-SearchBot 7.9%. That looks like deliberate unbundling until
you look inside the training blockers. Of 140 sites that fully block
GPTBot, 64 never name OAI-SearchBot at all and only 4 explicitly allow
it. Anthropic is the same shape: 62 of 137 ClaudeBot blockers never name
Claude-SearchBot, 4 explicitly allow it. If publishers were pricing
training separately from traffic, the explicit allow would be the common
case. It is 3%.

![Unbundling by omission](charts/unbundling_by_omission.png)

**3. Dead bots outrank live ones.** Anthropic retired the `anthropic-ai`
and `Claude-Web` user agents in July 2024. Today 14.0% of the top 1,000
still fully block `anthropic-ai` by name. That is nearly double the
7.9% that block the live Claude-SearchBot and close to the 18.1% that
block ClaudeBot itself. 115 top sites block a retired Anthropic name;
9 of them, including espn.com, science.org and abcnews.com, do not fully
block ClaudeBot, the bot that actually exists. A rule against a ghost is
not a policy. It is a timestamp: it dates the last time someone pasted a
blocklist into the file.

**4. Purpose does not explain the ranking. Notoriety and age do.**
PerplexityBot is a search crawler, the kind that sends citations back,
yet it is blocked by 13.6%, near training-bot levels, because it earned
its reputation early. ChatGPT-User only fetches pages a person asked
for, yet it is blocked more (9.8%) than OAI-SearchBot (7.5%), because
its name has been in the templates longer. Meta-ExternalAgent, a
training crawler, is blocked by 15.3% with zero explicit allows in the
top 1,000; its user-fetch sibling Meta-ExternalFetcher sits at 7.9%,
unnamed by 91% of sites. Same companies, same purposes, different
vintages, different outcomes.

**5. The fossil effect gets stronger down-rank.** In the 1k to 11k
sample, GPTBot blocking barely drops (18.5% to 16.5%) but OAI-SearchBot
blocking collapses (7.5% to 3.1%) and Claude-SearchBot falls to 3.4%.
Smaller sites copied the 2023 list once and never updated it. Elite
sites at least refresh the template. Anyone launching a new crawler
today inherits this: a fresh user-agent name starts life effectively
unblocked everywhere, not because the web consented, but because the
web's consent machinery updates on a multi-year lag. Renaming a crawler
is, functionally, a reset button.

**6. The invitation layer is quietly winning.** 96 of the top 1,000
(13% of readable files) serve a real llms.txt, a markdown map meant to
help AI systems read the site. Those sites block GPTBot at 7% versus
20% for everyone else. And 32 top sites already carry the new
`__usage_ai-training` robots token that Anthropic began recognizing in
October 2026, a purpose-based signal that does not depend on bot names.
The name-based blocklist is the fossil. The purpose-based signals are
where the actual negotiation is moving.

![Block set size](charts/block_set_size.png)

## Why this matters if you operate a platform

Robots.txt is usually read as revealed preference: what the web wants.
This census says it is mostly revealed inertia. Three consequences.
First, do not price training-data access off block rates; the binding
constraint is template refresh cycles at Cloudflare, WordPress plugins
and SEO blogs, not publisher intent. Second, a new crawler name is a
distribution advantage that decays as templates absorb it, which is an
incentive to keep renaming, and everyone in this market can see that
incentive. Third, the durable fix is purpose tokens like
`__usage_ai-training` and invitation files like llms.txt, because they
survive renames. Whoever sets that standard sets the terms of trade
between content and models.

## Method and limits

Sample and collection are in `src/collect.py`; parsing and charts in
`src/analyze.py`. Status per bot: full-block (`Disallow: /`), partial
(some paths disallowed), explicit-allow (named with no Disallow), absent
(never named). Absent does not mean welcomed; it means the wildcard
group applies, and 7.9% of top sites fully block the wildcard, which
effectively blocks unnamed bots too. Counting that, GPTBot's effective
full-block rate is 23.2% and OAI-SearchBot's is 12.7%. The gap, and the
argument, survive either accounting.

Limits worth naming: Majestic ranks by referring subnets, so the top
1,000 includes infrastructure domains, not just publishers. robots.txt
is only one layer; Cloudflare and firewall rules block plenty of AI
traffic that never appears here. This measures what files ask for on
2026-12-26, not what crawlers do. Bot "since" years in the code are
approximate circulation dates, used for ordering, not precise launches.

## Sources

- Majestic Million domain list, fetched 2026-12-26:
  https://downloads.majestic.com/majestic_million.csv
- OpenAI crawler documentation (GPTBot training, OAI-SearchBot search,
  ChatGPT-User user-initiated): https://platform.openai.com/docs/bots
- Anthropic crawler documentation (ClaudeBot, Claude-SearchBot,
  Claude-User): https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler
- Search Engine Journal on Anthropic's three-bot split, 2026-02-25:
  https://www.searchenginejournal.com/anthropics-claude-bots-make-robots-txt-decisions-more-granular/568253/
- Prior scans that found retired Anthropic tokens still blocked
  (invisit.dev, Nov 2026; GWContent via PPC Land, Dec 2026):
  https://invisit.dev/blog/claudebot-vs-claude-searchbot

## Reproduce

```
pip install -r requirements.txt
python3 src/collect.py    # re-census (about 8 minutes)
python3 src/analyze.py    # summary.json, per_domain.csv, charts
```

Raw census: `data/census_raw.jsonl.gz`. Derived: `data/per_domain.csv`,
`data/summary.json`.
