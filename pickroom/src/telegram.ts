// Minimal Telegram Bot API client (fetch + long polling), no dependencies.

export interface Chat {
  /** Sends HTML text; returns the new message id. */
  send(chatId: string | number, html: string, replyTo?: number): Promise<number | undefined>;
}

export interface Update {
  update_id: number;
  message?: { message_id: number; chat: { id: number; type: string }; from?: { id: number }; text?: string };
}

export class TelegramClient implements Chat {
  private token: string;
  private base: string;
  constructor(token: string, base = 'https://api.telegram.org') {
    this.token = token;
    this.base = base;
  }

  async call<T>(method: string, params: Record<string, unknown>, signal?: AbortSignal): Promise<T> {
    const res = await fetch(`${this.base}/bot${this.token}/${method}`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(params),
      signal,
    });
    const body = (await res.json()) as { ok: boolean; result: T; description?: string };
    if (!body.ok) throw new Error(`telegram ${method}: ${body.description ?? res.status}`);
    return body.result;
  }

  async send(chatId: string | number, html: string, replyTo?: number) {
    const msg = await this.call<{ message_id: number }>('sendMessage', {
      chat_id: chatId,
      text: html,
      parse_mode: 'HTML',
      link_preview_options: { is_disabled: true },
      ...(replyTo ? { reply_parameters: { message_id: replyTo, allow_sending_without_reply: true } } : {}),
    });
    return msg.message_id;
  }

  getUpdates(offset: number | undefined, signal?: AbortSignal) {
    return this.call<Update[]>('getUpdates', { offset, timeout: 50, allowed_updates: ['message'] }, signal);
  }
}
