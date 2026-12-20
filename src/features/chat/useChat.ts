import { useEffect, useState } from 'react';
import { subscribeChat, type ChatData } from '../../services/chat';
import type { ProfileId } from '../../types';

export function useChat(me: ProfileId, enabled = true): ChatData | null {
  const [d, setD] = useState<ChatData | null>(null);
  useEffect(() => (enabled ? subscribeChat(me, setD) : undefined), [me, enabled]);
  return d;
}
