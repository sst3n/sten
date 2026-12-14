// JSON file persistence, written atomically (tmp file + rename).
import { existsSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import type { NewPick, Pick } from './picks.ts';

export interface State {
  nextId: number;
  picks: Pick[];
  /** Telegram getUpdates offset, so a restart does not replay commands. */
  updateOffset?: number;
  /** Week key of the last automatic recap, so each week is posted once. */
  lastRecap?: string;
}

export class Store {
  state: State;
  private path: string;
  constructor(path: string) {
    this.path = path;
    this.state = existsSync(path) ? JSON.parse(readFileSync(path, 'utf8')) : { nextId: 1, picks: [] };
  }
  save() {
    writeFileSync(`${this.path}.tmp`, JSON.stringify(this.state, null, 2));
    renameSync(`${this.path}.tmp`, this.path);
  }
  add(p: NewPick, now: Date): Pick {
    const pick: Pick = { id: this.state.nextId++, createdAt: now.toISOString(), ...p };
    this.state.picks.push(pick);
    this.save();
    return pick;
  }
  get(id: number): Pick | undefined {
    return this.state.picks.find((p) => p.id === id);
  }
  remove(id: number) {
    this.state.picks = this.state.picks.filter((p) => p.id !== id);
    this.save();
  }
}
