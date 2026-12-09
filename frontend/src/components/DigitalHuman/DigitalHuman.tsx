import { useEffect, useState, useRef } from 'react';
import { Button, IconButton, Popover } from '@mui/material';
import { PlayArrow, InfoOutlined } from '@mui/icons-material';
import { useTalkingHead } from '../../hooks/useTalkingHead';
import type { Message } from '../../types/chat';
import './DigitalHuman.css';

export default function DigitalHuman({ message }: {
    message?: Message;
}) {
    const [anchor, setAnchor] = useState<HTMLElement | null>(null);
    const { frame, ready, setReady, speak } = useTalkingHead();

    const lastSpokenId = useRef<number | null>(null);

    useEffect(() => {
        function receive(e: MessageEvent) {
            if (e.origin === location.origin && e.source === frame.current?.contentWindow && e.data?.type === 'sam-ready')
                setReady(true);
        }

        window.addEventListener('message', receive);

        return () => window.removeEventListener('message', receive);
    }, [frame, setReady]);

    // Spreek een nieuw antwoord automatisch uit zodra de audio beschikbaar is.
    useEffect(() => {
        if (!message) {
            lastSpokenId.current = null;
            return;
        }

        if (!ready || !message.audio)
            return;

        if (lastSpokenId.current === message.spraak_id)
            return;

        lastSpokenId.current = message.spraak_id;

        speak(message);
    }, [ready, message, speak]);

    return <section className="digital-human">
        <div className="avatar-panel">
            <iframe ref={frame} title="Sam digitale nieuwslezer" src="/talkinghead/avatar.html" allow="autoplay" />

            <Button className="replay" startIcon={<PlayArrow />} disabled={!ready || !message?.audio} onClick={() => message && speak(message)}>
                Luister opnieuw
            </Button>
        </div>

        <div className="ai-label">
            <b>AI</b> Digitale nieuwslezer

            <IconButton size="small" aria-label="Over AI" onClick={e => setAnchor(e.currentTarget)}>
                <InfoOutlined fontSize="small" />
            </IconButton>

            <Popover open={Boolean(anchor)} anchorEl={anchor} onClose={() => setAnchor(null)} anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}>
                <p style={{ padding: 16, maxWidth: 300 }}>Sam gebruikt AI en kan fouten maken. Bekijk ook de originele nieuwsbron.</p>
            </Popover>
        </div>
    </section>;
}
