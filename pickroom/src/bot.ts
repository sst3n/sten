// Command handling: owners post and grade picks, everyone can see the record and the join link.
import { DISCLAIMER, esc, pickLine, pickMessage, pitch, recordLine, resultMessage, statsMessage } from './format.ts';
import { american, parsePick, RESULTS, stats, type Result } from './picks.ts';
import type { Store } from './store.ts';
import type { Chat } from './telegram.ts';

export interface BotConfig {
  ownerIds: number[];
  vipChannelId: string;
  freeChannelId?: string;
  joinUrl: string;
  price: string;
  brand: string;
  /** 0=Sunday..6=Saturday, UTC; undefined turns the weekly recap off. */
  recapDay?: number;
  recapHour: number;
}

export interface Incoming {
  chatId: number;
  chatType: string;
  fromId?: number;
  text: string;
}

const DAY = 86_400_000;

const OWNER_HELP = `<b>Owner commands</b>
/pick SPORT | EVENT | SELECTION | ODDS | UNITS | note
  e.g. <code>/pick NBA | Lakers @ Celtics | Lakers +4.5 | -110 | 2 | Celtics on a b2b</code>
/win 12 · /loss 12 · /push 12 · /void 12 – grade a pick
/open – ungraded picks
/delete 12 – remove an ungraded pick (does not unsend it)
/freepick 12 – repost a pick to the free channel as a teaser
/recap – post the last 7 days to the channels now
/record [7|30] – your record (all time or last N days)`;

export class PicksBot {
  private cfg: BotConfig;
  private store: Store;
  private chat: Chat;
  private now: () => Date;
  constructor(cfg: BotConfig, store: Store, chat: Chat, now: () => Date = () => new Date()) {
    this.cfg = cfg;
    this.store = store;
    this.chat = chat;
    this.now = now;
  }

  private isOwner(id?: number) {
    return id !== undefined && this.cfg.ownerIds.includes(id);
  }

  async handle(m: Incoming): Promise<void> {
    // Commands only in private chats with the bot, so nothing leaks into groups.
    if (m.chatType !== 'private') return;
    const match = /^\/(\w+)(?:@\w+)?\s*([\s\S]*)$/.exec(m.text.trim());
    if (!match) return;
    const [, cmd, arg] = match;
    const reply = (html: string) => this.chat.send(m.chatId, html);
    const owner = this.isOwner(m.fromId);

    if (cmd === 'start' || cmd === 'join' || cmd === 'help') {
      const all = stats(this.store.state.picks);
      await reply(
        [`<b>${esc(this.cfg.brand)}</b>`, `Verified record: ${recordLine(all)}`, '', pitch(this.cfg.joinUrl, this.cfg.price, this.cfg.brand), '', DISCLAIMER].join('\n'),
      );
      if (owner) await reply(OWNER_HELP);
      return;
    }
    if (cmd === 'record') {
      const days = Number(arg);
      const since = days > 0 ? new Date(this.now().getTime() - days * DAY) : undefined;
      await reply(statsMessage(days > 0 ? `Last ${days} days` : 'All-time record', stats(this.store.state.picks, since)));
      return;
    }
    if (!owner) {
      await reply(`Send /join to get ${esc(this.cfg.brand)} VIP picks.`);
      return;
    }

    if (cmd === 'pick') {
      const parsed = parsePick(arg);
      if (typeof parsed === 'string') return void (await reply(esc(parsed)));
      const pick = this.store.add(parsed, this.now());
      pick.vipMessageId = await this.chat.send(this.cfg.vipChannelId, pickMessage(pick));
      this.store.save();
      await reply(`Posted pick #${pick.id}: ${pickLine(pick)}, ${pick.units}u.`);
      return;
    }
    if ((RESULTS as string[]).includes(cmd)) {
      const pick = this.store.get(Number(arg));
      if (!pick) return void (await reply('No pick with that number. /open lists ungraded picks.'));
      if (pick.result) return void (await reply(`Pick #${pick.id} is already graded ${pick.result}.`));
      pick.result = cmd as Result;
      pick.gradedAt = this.now().toISOString();
      this.store.save();
      const msg = resultMessage(pick, stats(this.store.state.picks));
      await this.chat.send(this.cfg.vipChannelId, msg, pick.vipMessageId);
      await reply(msg);
      return;
    }
    if (cmd === 'open') {
      const open = this.store.state.picks.filter((p) => !p.result);
      await reply(open.length ? open.map((p) => `#${p.id} ${esc(p.sport)} · ${pickLine(p)} · ${p.units}u`).join('\n') : 'No ungraded picks.');
      return;
    }
    if (cmd === 'delete') {
      const pick = this.store.get(Number(arg));
      if (!pick) return void (await reply('No pick with that number.'));
      if (pick.result) return void (await reply('Graded picks stay on the record.'));
      this.store.remove(pick.id);
      await reply(`Deleted pick #${pick.id}. Delete the channel post by hand if needed.`);
      return;
    }
    if (cmd === 'freepick') {
      if (!this.cfg.freeChannelId) return void (await reply('Set FREE_CHANNEL_ID first.'));
      const pick = this.store.get(Number(arg));
      if (!pick) return void (await reply('No pick with that number.'));
      await this.chat.send(this.cfg.freeChannelId, `${pickMessage(pick, '🎁 FREE PLAY')}\n\n${pitch(this.cfg.joinUrl, this.cfg.price, this.cfg.brand)}`);
      await reply(`Pick #${pick.id} (${american(pick.odds)}) posted to the free channel.`);
      return;
    }
    if (cmd === 'recap') {
      await this.postRecap();
      await reply('Recap posted.');
      return;
    }
    await reply(OWNER_HELP);
  }

  async postRecap() {
    const now = this.now();
    const week = stats(this.store.state.picks, new Date(now.getTime() - 7 * DAY));
    const all = stats(this.store.state.picks);
    const body = [statsMessage('📊 Last 7 days', week), '', `All-time: ${recordLine(all)}`].join('\n');
    await this.chat.send(this.cfg.vipChannelId, body);
    if (this.cfg.freeChannelId) {
      await this.chat.send(this.cfg.freeChannelId, `${body}\n\n${pitch(this.cfg.joinUrl, this.cfg.price, this.cfg.brand)}\n\n${DISCLAIMER}`);
    }
  }

  /** Call regularly; posts the weekly recap once when the configured day and hour arrive. */
  async tick() {
    if (this.cfg.recapDay === undefined) return;
    const now = this.now();
    if (now.getUTCDay() !== this.cfg.recapDay || now.getUTCHours() < this.cfg.recapHour) return;
    const key = now.toISOString().slice(0, 10);
    if (this.store.state.lastRecap === key) return;
    this.store.state.lastRecap = key;
    this.store.save();
    await this.postRecap();
  }
}
