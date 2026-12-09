import { useEffect, useState, useRef } from 'react';
import { IconButton, Popover, Tooltip } from '@mui/material';
import { PlayArrow, InfoOutlined, GraphicEq } from '@mui/icons-material';
import { useTalkingHead } from '../../hooks/useTalkingHead';
import type { Message } from '../../types/chat';
import './DigitalHuman.css';

type DigitalHumanProps = {
    message?: Message;
    voiceEnabled?: boolean;
    onSpeechStart?: (id: number) => void;
    onSpeechEnd?: (id: number) => void;
    onSpeechError?: (id: number) => void;
};

export default function DigitalHuman({
    message,
    voiceEnabled = true,
    onSpeechStart,
    onSpeechEnd,
    onSpeechError
}: DigitalHumanProps) {
    const [anchor, setAnchor] = useState<HTMLElement | null>(null);
    const [speaking, setSpeaking] = useState(false);

    const { frame, ready, setReady, speak, stop } = useTalkingHead();

    const lastSpokenId = useRef<number | null>(null);
    const activeSpeechId = useRef<number | null>(null);

    // Ontvang de afspeelstatus vanuit TalkingHead.
    useEffect(() => {
        function receive(e: MessageEvent) {
            if (
                e.origin !== location.origin ||
                e.source !== frame.current?.contentWindow
            ) return;

            const data = e.data;

            if (data?.type === 'sam-ready') {
                setReady(true);
                return;
            }

            if (data?.spraak_id !== activeSpeechId.current)
                return;

            if (data.type === 'sam-speaking') {
                setSpeaking(true);
                onSpeechStart?.(data.spraak_id);
            }

            if (data.type === 'sam-speech-ended') {
                setSpeaking(false);
                onSpeechEnd?.(data.spraak_id);
            }

            if (data.type === 'sam-speech-error') {
                setSpeaking(false);
                onSpeechError?.(data.spraak_id);
            }
        }

        window.addEventListener('message', receive);

        return () => {
            window.removeEventListener('message', receive);
        };
    }, [
        frame,
        setReady,
        onSpeechStart,
        onSpeechEnd,
        onSpeechError
    ]);

    // Spreek een nieuw antwoord automatisch uit.
    useEffect(() => {
        if (!message) {
            lastSpokenId.current = null;
            activeSpeechId.current = null;
            stop();
            setSpeaking(false);
            return;
        }

        if (!voiceEnabled) {
            activeSpeechId.current = null;
            stop();
            setSpeaking(false);
            onSpeechStart?.(message.spraak_id);
            return;
        }

        if (!ready || !message.tekst.trim())
            return;

        if (lastSpokenId.current === message.spraak_id)
            return;

        lastSpokenId.current = message.spraak_id;
        activeSpeechId.current = message.spraak_id;

        setSpeaking(false);
        speak(message);

    }, [
        ready,
        message,
        voiceEnabled,
        speak,
        stop,
        onSpeechStart
    ]);

    function replay() {
        if (!message || !ready || !voiceEnabled || speaking)
            return;

        activeSpeechId.current = message.spraak_id;
        setSpeaking(false);

        speak(message);
    }

    return (
        <section className="digital-human">
            <div className="avatar-panel">
                <iframe
                    ref={frame}
                    title="Sam digitale nieuwslezer"
                    src="/talkinghead/avatar.html"
                    allow="autoplay"
                />

                <div className="play-control">
                    <Tooltip
                        title={
                            speaking
                                ? 'Sam is aan het praten'
                                : 'Luister opnieuw'
                        }
                        placement="top"
                        arrow
                    >
                        <span>
                            <IconButton
                                className={`replay ${speaking ? 'playing' : ''}`}
                                aria-label={
                                    speaking
                                        ? 'Sam is aan het praten'
                                        : 'Luister opnieuw'
                                }
                                disabled={
                                    !ready ||
                                    !message?.tekst ||
                                    !voiceEnabled ||
                                    speaking
                                }
                                onClick={replay}
                            >
                                {speaking
                                    ? <GraphicEq />
                                    : <PlayArrow />
                                }
                            </IconButton>
                        </span>
                    </Tooltip>
                </div>
            </div>

            <div className="ai-label">
                <b>AI</b> Digitale nieuwslezer

                <IconButton
                    size="small"
                    aria-label="Over AI"
                    onClick={e => setAnchor(e.currentTarget)}
                >
                    <InfoOutlined fontSize="small" />
                </IconButton>

                <Popover
                    open={Boolean(anchor)}
                    anchorEl={anchor}
                    onClose={() => setAnchor(null)}
                    anchorOrigin={{
                        vertical: 'bottom',
                        horizontal: 'center'
                    }}
                >
                    <p style={{ padding: 16, maxWidth: 300 }}>
                        Sam gebruikt AI en kan fouten maken.
                        Bekijk ook de originele nieuwsbron.
                    </p>
                </Popover>
            </div>
        </section>
    );
}