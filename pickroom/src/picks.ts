// Pure pick logic: parsing, odds, profit and record stats. No I/O.

export type Result = 'win' | 'loss' | 'push' | 'void';
export const RESULTS: Result[] = ['win', 'loss', 'push', 'void'];

export interface Pick {
  id: number;
  sport: string;
  event: string;
  selection: string;
  /** Decimal odds, e.g. 1.909 for -110. */
  odds: number;
  units: number;
  note?: string;
  createdAt: string;
  result?: Result;
  gradedAt?: string;
  /** Message id of the pick in the VIP channel, so results can reply to it. */
  vipMessageId?: number;
}

/** Accepts American (-110, +150) or decimal (1.91) odds; returns decimal odds or null. */
export function parseOdds(input: string): number | null {
  const t = input.trim();
  if (/^[+-]\d+$/.test(t)) {
    const n = Number(t);
    if (Math.abs(n) < 100) return null;
    return n > 0 ? 1 + n / 100 : 1 + 100 / -n;
  }
  if (/^\d+(\.\d+)?$/.test(t)) {
    const n = Number(t);
    if (n >= 100) return 1 + n / 100; // "150" read as +150
    if (n > 1) return n;
  }
  return null;
}

export function american(decimal: number): string {
  return decimal >= 2 ? `+${Math.round((decimal - 1) * 100)}` : `${Math.round(-100 / (decimal - 1))}`;
}

/** Units won or lost by a graded pick; 0 while ungraded. */
export function profit(p: Pick): number {
  if (p.result === 'win') return p.units * (p.odds - 1);
  if (p.result === 'loss') return -p.units;
  return 0;
}

export type NewPick = Omit<Pick, 'id' | 'createdAt'>;

/** Parses "NBA | Lakers vs Celtics | Lakers -3.5 | -110 | 2 | optional write-up". */
export function parsePick(text: string): NewPick | string {
  const parts = text.split('|').map((s) => s.trim());
  if (parts.length < 5) return 'Format: /pick SPORT | EVENT | SELECTION | ODDS | UNITS | optional note';
  const [sport, event, selection, oddsText, unitsText, ...rest] = parts;
  if (!sport || !event || !selection) return 'Sport, event and selection cannot be empty.';
  const odds = parseOdds(oddsText);
  if (odds === null) return `Odds "${oddsText}" not understood. Use -110, +150 or 1.91.`;
  const units = Number(unitsText.replace(/u$/i, ''));
  if (!Number.isFinite(units) || units <= 0 || units > 10) return 'Units must be a number between 0 and 10.';
  const note = rest.join(' | ').trim();
  return { sport: sport.toUpperCase(), event, selection, odds, units, ...(note ? { note } : {}) };
}

export interface Stats {
  wins: number;
  losses: number;
  pushes: number;
  units: number;
  /** Units risked on win/loss/push picks. */
  risked: number;
  roi: number;
  winRate: number;
  /** e.g. "W3" or "L1"; empty when nothing is graded. */
  streak: string;
}

/** Record over graded picks; `since` keeps only picks graded at or after that time. */
export function stats(picks: Pick[], since?: Date): Stats {
  const graded = picks
    .filter((p) => p.result && p.result !== 'void' && (!since || new Date(p.gradedAt!) >= since))
    .sort((a, b) => a.gradedAt!.localeCompare(b.gradedAt!));
  let wins = 0, losses = 0, pushes = 0, units = 0, risked = 0;
  for (const p of graded) {
    if (p.result === 'win') wins++;
    else if (p.result === 'loss') losses++;
    else pushes++;
    units += profit(p);
    risked += p.units;
  }
  let streak = '';
  const decided = graded.filter((p) => p.result !== 'push');
  if (decided.length) {
    const last = decided[decided.length - 1].result;
    let n = 0;
    for (let i = decided.length - 1; i >= 0 && decided[i].result === last; i--) n++;
    streak = `${last === 'win' ? 'W' : 'L'}${n}`;
  }
  return {
    wins, losses, pushes, units, risked,
    roi: risked ? units / risked : 0,
    winRate: wins + losses ? wins / (wins + losses) : 0,
    streak,
  };
}
