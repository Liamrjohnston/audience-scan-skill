---
name: audience-scan
description: Check whether your recent Instagram posts reach the buyer you want. Pulls the people who commented on your last 5 to 10 posts, reads their public bios with Apify, sorts each person against the buyer you describe, and scores every post. Shows the cost and waits for a yes before it spends anything. Use when the user says audience scan, run the audience scan, who is commenting, are my posts reaching my buyers, or has changed their offer, started a series or moved niche and wants to know if the right people are showing up.
version: 1.0.0
---

# Audience Scan

Views and likes tell you how many people saw a post, not who they are. This skill reads the public bios of the people who commented on your recent posts and tells you, post by post, how many of them look like the buyer you want.

It's most useful right after you change something: a new offer, a new content series, a new niche. You find out if the new posts pull in the right people, or just more of the old crowd.

## Rules that never bend

1. **Nothing is spent without a yes.** Before any paid scraper runs, show how many people it will read, the live price from the scraper's page, and the total. Then stop and wait.
2. **Stay under the free credit by default.** Read at most 1,000 profiles in one scan (about $2.30 on Apify's Instagram Profile Scraper, inside the $5 of free monthly credit). The user can raise the cap.
3. **Use only what's on the profile.** Sort people from their bio, link in bio and account category. Never guess anyone's income. If you're not sure, the answer is "Can't tell".
4. **Keep people private.** Raw data stays in the scan folder on this computer. Reports show totals, never usernames, names or bios. Never message, follow or contact anyone.
5. **Small numbers are flagged.** A post with fewer than 15 public commenters gets a "small sample" mark and is never called the best or worst post on its own.

## Before you start

Ask for anything the user hasn't given, one short message, then wait:

1. **Your buyer.** Who they are, what they do, and what you'd expect to see in their bio or link. Example: "Owners of service businesses doing real revenue: agencies, coaches, consultants, clinics. Bio mentions their business, a booking link or a website." If the user is vague, write a one-line buyer description back to them and ask if it's right.
2. **Your Instagram handle**, and how many recent posts to check: 5 to 10 (default 10, pinned posts skipped).
3. **Optional: what changed.** A new offer, series or niche, and roughly when. If given, the report compares the posts before and after the change.

Make a folder `audience-scan/<YYYY-MM-DD>/` in the current directory. Everything saves there.

## Step 1: the posts and who commented

Use whichever of these the user already has connected. Ask if none is.

- **Zernio** (free for your first 2 accounts; needs an Instagram Business or Creator account): list the account's recent posts, then the comments on each.
- **Composio Instagram tools** (free tier; Business or Creator account): list recent media, then get the comments on each post.
- **Apify Instagram Comments Scraper** (`apify/instagram-comment-scraper`, works on any public account): pass the post links. Show its cost first and wait for a yes.

Save `posts.csv` (post id, link, date, caption first line) and `comments.csv` (post id, commenter username). Then:

- Remove the account owner and duplicates per post. Keep which post or posts each person commented on.
- Tell the user: posts checked, total comments, unique commenters. If unique commenters are over the cap, take an even share from each post so every post is still scored.

## Step 2: their bios (the paid step)

Show: "Reading N profiles with Apify's Instagram Profile Scraper. Live price: $X per 1,000 (from the scraper's page). Total about $Y. Your free plan includes $5 a month. OK to run?" Then wait.

On a yes, run `apify/instagram-profile-scraper` on the usernames. For each person keep: private or public, bio, link in bio, account category, business account yes or no. Save as `profiles.csv`. Count private profiles and skip them from here on.

## Step 3: the sort

For each public profile, put the person in exactly one group, using the buyer description:

- **Match**: clearly the buyer described.
- **Close**: a business owner or professional, but not quite the buyer (wrong niche, wrong size, wrong stage).
- **Not your buyer**: add a short label for what they are instead, like "content creator", "student", "personal page", "job seeker", "other brand".
- **Can't tell**: not enough on the profile.

Write one short reason per person. Save `sorted.csv` with the columns `person,post_id,group,label,reason`, one row per person per post they commented on. `person` is a plain number (1, 2, 3...), never the username; keep the number-to-username key only in `profiles.csv`.

Then show the user 20 random sorted people, without names or handles: the bio summary, the group and the reason. Ask: "Does this sorting look right?" Fix the buyer description and re-sort if they say no. Re-sorting costs nothing.

## Step 4: the report

Run the tally on the sorted file so the numbers are exact, never estimated:

```
python3 ~/.claude/skills/audience-scan/scripts/tally.py audience-scan/<date>/sorted.csv --posts audience-scan/<date>/posts.csv
```

Turn its output into `report.md`, in plain words, in this order:

1. **The headline.** "Of the N public people who commented on your last X posts, Y% look like your buyer."
2. **Every post, scored.** A table from most buyers to fewest: post (date and first words of the caption), public commenters, % Match, % Match + Close, and a "small sample" mark where it applies.
3. **Who's showing up instead.** The top 3 "Not your buyer" labels with their share.
4. **Your best post for buyers**, and what the top posts have in common compared with the bottom posts (topic, format, hook, call to action). Name only things you can see in the posts.
5. **What changed** (only if the user named a change): buyer share in the posts before it vs after it.
6. **What to do next, in plain words.** Never stop at the percentages. Say exactly what kind of post to make more of and what to make less of, named by topic and format, with the numbers behind it. Example: "Post more about tools that make content better (your AI video and hooks posts: 41% buyers). Post fewer developer-tool posts (27%)." Then give three specific next posts, each tied to a post that scored well.
7. **How sure this is.** Private profiles skipped, "Can't tell" share, and small samples. A bio is a strong clue, not proof.

Keep the report free of usernames. End by telling the user where the raw files are and that they can delete the folder when done.
