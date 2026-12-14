import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { PicksBot } from '../src/bot.ts';
import { Store } from '../src/store.ts';

const OWNER = 1, FAN = 2;

function setup(now = new Date('2026-12-14T15:00:00Z')) {
  const sent: { chat: string | number; html: string; replyTo?: number }[] = [];
  let id = 100;
  const chat = { send: async (c: string | number, html: string, replyTo?: number) => (sent.push({ chat: c, html, replyTo }), ++id) };
  const path = join(mkdtempSync(join(tmpdir(), 'pickroom-')), 'state.json');
  const store = new Store(path);
  const bot = new PicksBot(
    { ownerIds: [OWNER], vipChannelId: 'vip', freeChannelId: 'free', joinUrl: 'https://example.com/join', price: '$10/week', brand: 'Test', recapDay: 1, recapHour: 14 },
    store, chat, () => now,
  );
  const dm = (fromId: number, text: string) => bot.handle({ chatId: fromId, chatType: 'private', fromId, text });
  return { sent, store, bot, dm, path };
}

test('owner posts a pick to VIP and grades it as a reply', async () => {
  const { sent, dm, path } = setup();
  await dm(OWNER, '/pick NBA | Lakers @ Celtics | Lakers +4.5 | -110 | 2 | <b>value</b>');
  const post = sent.find((s) => s.chat === 'vip')!;
  assert.match(post.html, /VIP PICK #1/);
  assert.match(post.html, /&lt;b&gt;value/); // user text is escaped
  await dm(OWNER, '/win 1');
  const result = sent.filter((s) => s.chat === 'vip')[1];
  assert.equal(result.replyTo, 101);
  assert.match(result.html, /WIN.*\+1\.82u/);
  await dm(OWNER, '/loss 1');
  assert.match(sent.at(-1)!.html, /already graded/);
  assert.equal(new Store(path).get(1)!.result, 'win'); // persisted
});

test('fans see the record and the join link but cannot post', async () => {
  const { sent, dm, store } = setup();
  await dm(FAN, '/pick NBA | a | b | -110 | 1');
  assert.equal(store.state.picks.length, 0);
  assert.match(sent.at(-1)!.html, /\/join/);
  await dm(FAN, '/start');
  assert.match(sent.at(-1)!.html, /\$10\/week[\s\S]*example\.com\/join/);
});

test('ignores commands outside private chats', async () => {
  const { sent, bot } = setup();
  await bot.handle({ chatId: -5, chatType: 'supergroup', fromId: OWNER, text: '/pick NBA | a | b | -110 | 1' });
  assert.equal(sent.length, 0);
});

test('weekly recap posts once to both channels', async () => {
  const { sent, bot } = setup();
  await bot.tick();
  await bot.tick();
  assert.deepEqual(sent.map((s) => s.chat), ['vip', 'free']);
  assert.match(sent[1].html, /example\.com/);
});
