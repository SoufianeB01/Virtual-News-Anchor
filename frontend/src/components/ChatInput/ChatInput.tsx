import { useState } from 'react';
import { IconButton } from '@mui/material';
import { SendOutlined, MicNone } from '@mui/icons-material';
import './ChatInput.css';
export default function ChatInput({ onSend, disabled }: {
    onSend: (s: string) => void;
    disabled: boolean;
}) {
    const [text, setText] = useState('');
    return <form className="chat-input" onSubmit={e => {
        e.preventDefault();
        if (text.trim() && !disabled) {
            onSend(text.trim());
            setText('');
        }
    }}>
        <input aria-label="Vraag aan Sam" placeholder="Stel een vraag aan Sam..." maxLength={500} value={text} onChange={e => setText(e.target.value)} disabled={disabled} />
        <IconButton disabled aria-label="Microfoon nog niet beschikbaar">
            <MicNone />
        </IconButton>
        <IconButton className="send-button" type="submit" disabled={disabled || !text.trim()} aria-label="Versturen">
            <SendOutlined />
        </IconButton>
    </form>;
}
