import type { ReactNode } from 'react';
import { useEffect, useRef } from 'react';
import ChatMessage from '../ChatMessage/ChatMessage';
import type { Message } from '../../types/chat';
import './Chat.css';

export default function Chat({ messages, busy, options }: {
    messages: Message[];
    busy: boolean;
    options?: ReactNode;
}) {
    const end = useRef<HTMLDivElement>(null);

    useEffect(() => {
        end.current?.scrollIntoView({ block: 'nearest' });
    }, [messages, busy, options]);

    return <div className="chat" role="log" aria-live="polite">
        {messages.map((m, i) => (
            <ChatMessage key={`${m.spraak_id}-${i}`} message={m}>
                {i === messages.length - 1 && m.rol === 'assistant'
                    ? options
                    : undefined}
            </ChatMessage>
        ))}

        {busy && <p className="chat-status">Sam is bezig...</p>}

        <div ref={end} />
    </div>;
}