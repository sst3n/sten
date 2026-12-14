// Entry point: reads .env, then long-polls Telegram and runs the weekly recap timer.
import { PicksBot } from './bot.ts';
import { Store } from './store.ts';
import { TelegramClient } from './telegram.ts';

function need(name: string): string {
  const v = process.env[name]?.trim();
  if (!v) {
    console.error(`Missing ${name}. Copy .env.example to .env and fill it in.`);
    process.exit(1);
  }
  return v;
}

const env = (name: string) => process.env[name]?.trim() || undefined;
const tg = new TelegramClient(need('BOT_TOKEN'));
const store = new Store(env('STATE_PATH') ?? 'pickroom-state.json');
const bot = new PicksBot(
  {
    ownerIds: need('OWNER_IDS').split(',').map((s) => Number(s.trim())).filter(Number.isFinite),
    vipChannelId: need('VIP_CHANNEL_ID'),
    freeChannelId: env('FREE_CHANNEL_ID'),
    whopUrl: need('WHOP_URL'),
    price: env('PRICE_TEXT') ?? '$10/week',
    brand: env('BRAND') ?? 'Pickroom',
    recapDay: env('RECAP_DAY') === undefined ? undefined : Number(env('RECAP_DAY')),
    recapHour: Number(env('RECAP_HOUR') ?? 14),
  },
  store,
  tg,
);

const stop = new AbortController();
for (const sig of ['SIGINT', 'SIGTERM'] as const) process.on(sig, () => stop.abort());

const timer = setInterval(() => bot.tick().catch((e) => console.error('recap:', e.message)), 60_000);

console.log('pickroom bot running');
while (!stop.signal.aborted) {
  try {
    const updates = await tg.getUpdates(store.state.updateOffset, stop.signal);
    for (const u of updates) {
      store.state.updateOffset = u.update_id + 1;
      store.save();
      const m = u.message;
      if (!m?.text) continue;
      await bot
        .handle({ chatId: m.chat.id, chatType: m.chat.type, fromId: m.from?.id, text: m.text })
        .catch((e) => console.error('command failed:', e.message));
    }
  } catch (e) {
    if (stop.signal.aborted) break;
    console.error('poll:', (e as Error).message);
    await new Promise((r) => setTimeout(r, 5000));
  }
}
clearInterval(timer);
