import { useEffect, useRef } from 'react';
import ChatMessage from '../ChatMessage/ChatMessage';
import type { Message } from '../../types/chat';
import './Chat.css';
export default function Chat({ messages, busy }: {
    messages: Message[];
    busy: boolean;
}) {
    const end = useRef<HTMLDivElement>(null);
    useEffect(() => {
        end.current?.scrollIntoView({ block: 'nearest' });
    }, [messages, busy]);
    return <div className="chat" role="log" aria-live="polite">
        {messages.map((m, i) => <ChatMessage key={`${m.spraak_id}-${i}`} message={m} />)}
        {busy && <p className="chat-status">Sam is bezig...</p>}
        <div ref={end} />
    </div>;
}
