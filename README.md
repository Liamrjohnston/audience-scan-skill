# Audience Scan

A Claude Code skill that tells you if your recent Instagram posts reach the buyer you want.

Views and likes tell you how many people saw a post, not who they are. Audience Scan reads the public bios of the people who commented on your last 5 to 10 posts, sorts each one against the buyer you describe, and scores every post. It's built for the moment you change something: a new offer, a new content series, a new niche. You find out if the new posts pull in the right people or just more of the old crowd.

## What you get back

- A buyer score for every post, from most buyers to fewest
- Who's showing up instead (creators, students, personal pages...)
- Your best post for buyers, and what your top posts have in common
- If you tell it what changed and when: buyer share before vs after
- Exactly what to post more of and less of, plus three next posts

## What you need

- **Claude Code**
- **A free Apify account.** Apify reads the public bios. The free plan includes $5 of usage every month with no card. Its Instagram Profile Scraper is about $2.30 per 1,000 profiles (check the live price on the scraper's page). The skill reads at most 1,000 profiles per scan by default, so a scan fits inside the free credit.
- **A way to pull your posts and comments**, any one of:
  - **Zernio** (free for your first 2 accounts; needs an Instagram Business or Creator account)
  - **Composio's Instagram tools** (free tier; Business or Creator account)
  - **Apify's Instagram Comments Scraper** (works on any public account; costs a little credit)

Connect Apify to Claude Code once, in your terminal:

```
claude mcp add apify "https://mcp.apify.com" -t http
```

## Install

```
git clone https://github.com/Liamrjohnston/audience-scan-skill audience-scan-skill && bash audience-scan-skill/install.sh
```

Or paste the repo link into Claude Code and say "install this skill". It copies the skill into `~/.claude/skills` and asks before replacing anything.

## Run it

Start a new Claude Code session and say "run the audience scan" (or type `/audience-scan`). It asks who your buyer is, your handle and how many posts to check, then works in four steps and shows you the cost before anything is spent.

## What it never does

- Never spends without showing the cost and getting your yes
- Never guesses anyone's income: it uses only what's on their profile
- Never puts usernames in the report, and never messages or follows anyone
- Keeps the raw data in a folder on your computer

A bio is a strong clue, not proof. Posts with fewer than 15 public commenters are marked as small samples.

## License

MIT
