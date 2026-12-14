import assert from 'node:assert/strict';
import { test } from 'node:test';
import { american, parseOdds, parsePick, profit, stats, type Pick } from '../src/picks.ts';

test('parses American and decimal odds', () => {
  assert.equal(american(parseOdds('-110')!), '-110');
  assert.equal(american(parseOdds('+150')!), '+150');
  assert.equal(parseOdds('150'), 2.5);
  assert.equal(parseOdds('1.91'), 1.91);
  assert.equal(parseOdds('-50'), null);
  assert.equal(parseOdds('abc'), null);
});

test('parses a pick and rejects bad input', () => {
  const p = parsePick('nba | Lakers @ Celtics | Lakers +4.5 | -110 | 2u | b2b | tired legs');
  assert.ok(typeof p !== 'string');
  assert.equal(p.sport, 'NBA');
  assert.equal(p.units, 2);
  assert.equal(p.note, 'b2b | tired legs');
  assert.match(parsePick('nba | x') as string, /Format/);
  assert.match(parsePick('nba | a | b | evens | 1') as string, /Odds/);
  assert.match(parsePick('nba | a | b | -110 | 50') as string, /Units/);
});

const mk = (id: number, odds: number, units: number, result: Pick['result'], day: number): Pick => ({
  id, sport: 'NBA', event: 'e', selection: 's', odds, units, result,
  createdAt: `2026-12-${String(day).padStart(2, '0')}T00:00:00Z`,
  gradedAt: result ? `2026-12-${String(day).padStart(2, '0')}T12:00:00Z` : undefined,
});

test('profit and record', () => {
  const picks = [
    mk(1, 2.5, 1, 'win', 1),   // +1.5
    mk(2, 1.909, 2, 'loss', 2), // -2
    mk(3, 2, 1, 'push', 3),     // 0
    mk(4, 2, 1, 'void', 4),     // ignored
    mk(5, 2, 1, 'win', 5),      // +1
    mk(6, 2, 1, 'win', 6),      // +1
    mk(7, 2, 1, undefined, 7),  // open
  ];
  assert.equal(profit(picks[0]), 1.5);
  const s = stats(picks);
  assert.deepEqual([s.wins, s.losses, s.pushes], [3, 1, 1]);
  assert.equal(s.units, 1.5);
  assert.equal(s.risked, 6);
  assert.equal(s.roi, 0.25);
  assert.equal(s.winRate, 0.75);
  assert.equal(s.streak, 'W2');
  assert.equal(stats(picks, new Date('2026-12-05T00:00:00Z')).wins, 2);
});
