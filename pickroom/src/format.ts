// Message text for the channels and DMs (Telegram HTML parse mode).
import { american, profit, type Pick, type Stats } from './picks.ts';

export const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const u = (n: number) => `${n >= 0 ? '+' : ''}${n.toFixed(2)}u`;
const pct = (n: number) => `${(n * 100).toFixed(1)}%`;

const ICON: Record<string, string> = { win: '✅', loss: '❌', push: '➖', void: '🚫' };

export function pickLine(p: Pick) {
  return `${esc(p.selection)} (${american(p.odds)})`;
}

export function pickMessage(p: Pick, label = '🔒 VIP PICK') {
  return [
    `<b>${label} #${p.id}</b> · ${esc(p.sport)}`,
    esc(p.event),
    `👉 <b>${pickLine(p)}</b>`,
    `💰 ${p.units}u`,
    ...(p.note ? ['', `<i>${esc(p.note)}</i>`] : []),
  ].join('\n');
}

export function recordLine(s: Stats) {
  return `${s.wins}-${s.losses}-${s.pushes} · ${u(s.units)} · ROI ${pct(s.roi)}`;
}

export function resultMessage(p: Pick, allTime: Stats) {
  const r = p.result!;
  return [
    `${ICON[r]} <b>${r.toUpperCase()}</b> · Pick #${p.id} ${pickLine(p)} · ${u(profit(p))}`,
    `Record: ${recordLine(allTime)}${allTime.streak ? ` · streak ${allTime.streak}` : ''}`,
  ].join('\n');
}

export function statsMessage(title: string, s: Stats) {
  return [
    `<b>${esc(title)}</b>`,
    `Record: ${s.wins}-${s.losses}-${s.pushes}`,
    `Units: ${u(s.units)} (risked ${s.risked.toFixed(2)}u)`,
    `ROI: ${pct(s.roi)} · Win rate: ${pct(s.winRate)}`,
    ...(s.streak ? [`Streak: ${s.streak}`] : []),
  ].join('\n');
}

export function pitch(whopUrl: string, price: string, brand: string) {
  return `🔒 Get every pick in <b>${esc(brand)} VIP</b> for <b>${esc(price)}</b>, cancel anytime:\n${esc(whopUrl)}`;
}

export const DISCLAIMER = '<i>18+/21+ where required. Picks are opinions, not guarantees. Bet responsibly.</i>';
