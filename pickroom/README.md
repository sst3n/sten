# pickroom

A paid sports-picks Telegram channel: members pay **$10/week through [PretoPay](https://www.pretopay.com)**
and get into a private VIP channel. This bot posts your picks there, grades
them, keeps a public record (W-L-P, units, ROI, streak) and sends the weekly
recap. It also posts free plays and the join link to an optional free channel
to bring in new members.

## How the pieces fit

| Part | Who does it |
| --- | --- |
| Taking the $10/week payment, weekly renewals, cancellations | **PretoPay** |
| Adding paying members to the VIP channel, removing them when they stop paying | **PretoPay's bot** (no code) |
| Posting picks, grading, record, recaps, free plays, the pitch | **this bot** |

## Setup (about 20 minutes)

1. **Telegram**
   - Create a private channel (`VIP`) and, optionally, a public one (`Free`).
   - Make a bot with [@BotFather](https://t.me/BotFather) and copy its token.
   - Add the bot to both channels as an admin that can post messages.
   - Get your own user id from [@userinfobot](https://t.me/userinfobot). To get a
     channel id, forward one of its posts to @userinfobot. It looks like `-100…`.
2. **PretoPay**
   - Sign up at [pretopay.com](https://www.pretopay.com) and add the PretoPay
     bot to the VIP channel as an admin. It needs this to let paying members
     in and remove the ones who stop paying.
   - Create a subscription plan: **$10, renews every week**. To change the
     price or period later, also update `PRICE_TEXT` (for example `$35/month`).
   - Copy the plan's payment link. This is `JOIN_URL`.
   - The bot needs two admins in the VIP channel: PretoPay's bot and this one.
3. **Run the bot** (Node 22.18 or newer):
   ```bash
   cp .env.example .env
   ```
   Fill in `.env`, then start the bot:
   ```bash
   npm start
   ```
   Keep it running on any always-on machine or a small VPS. It long-polls
   Telegram, so it needs no public URL. State is kept in `pickroom-state.json`;
   back that file up.

## Using it

DM the bot. Only the ids in `OWNER_IDS` can use these commands:

```
/pick NBA | Lakers @ Celtics | Lakers +4.5 | -110 | 2 | Celtics on a back-to-back
/win 1     /loss 1     /push 1     /void 1
/open                 ungraded picks
/delete 1             remove an ungraded pick
/freepick 1           repost a pick to the free channel with the join link
/recap                post the last 7 days now
/record 30            your record over the last 30 days (no number = all time)
```

- Odds can be American (`-110`, `+150`) or decimal (`1.91`). Units go from 0 to 10.
- Results are posted in the VIP channel as a reply to the original pick, with
  the updated record.
- Graded picks cannot be regraded or deleted, so the record stays honest.
- Each week (`RECAP_DAY`/`RECAP_HOUR`, UTC) the bot posts a recap to VIP. It
  also posts it to the free channel with the $10/week link.

Anyone else who DMs the bot gets your verified record and the PretoPay link
(`/start`, `/join`), and can check `/record`.

## Development

```bash
npm install
```
```bash
npm test
```
```bash
npm run typecheck
```

## Before you sell

Selling betting picks is regulated in some places, and PretoPay and your
card processor may have their own rules for gambling-related products. Check both for where you and your members are.
Every recap and pitch carries an 18+/21+ "bet responsibly" line. Keep it.
