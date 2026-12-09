import { useEffect, useState, useRef, useCallback } from 'react';
import { Button, IconButton, Popover, Tooltip } from '@mui/material';
import {
    PlayArrow,
    InfoOutlined,
    GraphicEq,
    CheckCircleOutlined,
    CancelOutlined
} from '@mui/icons-material';
import { useTalkingHead } from '../../hooks/useTalkingHead';
import NewsVisual from '../NewsVisual/NewsVisual';
import type { Message, QuizFeedback } from '../../types/chat';
import type { Visual } from '../../types/visual';
import './DigitalHuman.css';


type DigitalHumanProps = {
    message?: Message;
    voiceEnabled?: boolean;
    greeting?: boolean;
    feedback?: QuizFeedback | null;
    choices?: string[];
    statement?: boolean;
    visual?: Visual | null;
    onChoice?: (choice: string) => void;
    onSpeechStart?: (id: number) => void;
    onSpeechEnd?: (id: number) => void;
    onSpeechError?: (id: number) => void;
};


export default function DigitalHuman({
    message,
    voiceEnabled = true,
    greeting = false,
    feedback,
    choices,
    statement = false,
    visual,
    onChoice,
    onSpeechStart,
    onSpeechEnd,
    onSpeechError
}: DigitalHumanProps) {
    const [anchor, setAnchor] = useState<HTMLElement | null>(null);
    const [speaking, setSpeaking] = useState(false);
    const [visibleFeedback, setVisibleFeedback] =
        useState<QuizFeedback | null>(null);

    const { frame, ready, setReady, speak, stop } = useTalkingHead();

    const lastSpokenId = useRef<number | null>(null);
    const activeSpeechId = useRef<number | null>(null);
    const greeted = useRef(false);

    const lastFeedbackId = useRef<number | null>(null);
    const feedbackTimer = useRef<number | undefined>(undefined);

    const playGesture = useCallback((gesture: string, duration: number) => {
        frame.current?.contentWindow?.postMessage({
            type: 'sam-gesture',
            gebaar: gesture,
            duur: duration,
            spiegel: false
        }, location.origin);
    }, [frame]);

    const stopGesture = useCallback(() => {
        frame.current?.contentWindow?.postMessage({
            type: 'sam-stop-gesture'
        }, location.origin);
    }, [frame]);

    // Begroet de gebruiker eenmalig.
    const playGreeting = useCallback(() => {
        if (!greeting || greeted.current)
            return;

        if (!frame.current?.contentWindow)
            return;

        greeted.current = true;
        playGesture('handup', 2);
    }, [greeting, frame, playGesture]);

    // Toon feedback slechts eenmaal per antwoord.
    const playFeedback = useCallback(() => {
        if (!feedback || !message)
            return;

        if (lastFeedbackId.current === message.spraak_id)
            return;

        lastFeedbackId.current = message.spraak_id;

        window.clearTimeout(feedbackTimer.current);

        stopGesture();
        setVisibleFeedback(feedback);

        playGesture(
            feedback === 'goed' ? 'thumbup' : 'thumbdown',
            3
        );

        feedbackTimer.current = window.setTimeout(() => {
            setVisibleFeedback(null);
        }, 3500);

    }, [feedback, message, playGesture, stopGesture]);

    // Verwijder oude feedback bij een nieuw bericht.
    useEffect(() => {
        window.clearTimeout(feedbackTimer.current);
        setVisibleFeedback(null);

        return () => {
            window.clearTimeout(feedbackTimer.current);
        };
    }, [message?.spraak_id]);

    // Begroeting en feedback werken ook zonder geluid.
    useEffect(() => {
        if (ready && !voiceEnabled) {
            playGreeting();
            playFeedback();
        }
    }, [ready, voiceEnabled, playGreeting, playFeedback]);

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

            if (
                activeSpeechId.current === null ||
                data?.spraak_id !== activeSpeechId.current
            ) return;

            if (data.type === 'sam-speaking') {
                setSpeaking(true);

                playGreeting();
                playFeedback();

                onSpeechStart?.(data.spraak_id);
            }

            if (data.type === 'sam-speech-ended') {
                setSpeaking(false);
                onSpeechEnd?.(data.spraak_id);
            }

            if (data.type === 'sam-speech-error') {
                setSpeaking(false);

                playGreeting();
                playFeedback();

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
        playGreeting,
        playFeedback,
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

    const hasChoices = Boolean(choices?.length);

    // Houd de schouderophaalhouding aan zolang
    // de stelling zichtbaar is.
    // Quizfeedback heeft voorrang.
    useEffect(() => {
        if (!ready || !statement || !hasChoices || visibleFeedback)
            return;

        playGesture('shrug', 3600);

        return () => {
            stopGesture();
        };
    }, [
        ready,
        statement,
        hasChoices,
        visibleFeedback,
        playGesture,
        stopGesture
    ]);

    function replay() {
        if (!message || !ready || !voiceEnabled || speaking)
            return;

        activeSpeechId.current = message.spraak_id;
        setSpeaking(false);

        speak(message);
    }

    function choose(choice: string) {
        window.clearTimeout(feedbackTimer.current);
        setVisibleFeedback(null);
        stopGesture();

        onChoice?.(choice);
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

                {/* Ondersteunend beeldmateriaal bij het antwoord. */}
                {visual &&
                    !greeting &&
                    !hasChoices &&
                    !statement &&
                    !feedback &&
                    !visibleFeedback && (
                        <NewsVisual
                            key={`${message?.spraak_id}-${visual.url}`}
                            visual={visual}
                        />
                    )}

                {visibleFeedback && (
                    <div
                        className={`avatar-feedback ${visibleFeedback}`}
                        role="status"
                        aria-label={
                            visibleFeedback === 'goed'
                                ? 'Goed antwoord'
                                : 'Fout antwoord'
                        }
                    >
                        {visibleFeedback === 'goed'
                            ? <CheckCircleOutlined />
                            : <CancelOutlined />
                        }
                    </div>
                )}

                {hasChoices && !visibleFeedback && (
                    <div
                        className={
                            `avatar-choices ${
                                choices?.length === 2
                                    ? 'two-choices'
                                    : choices?.length === 4
                                        ? 'four-choices'
                                        : 'other-choices'
                            }`
                        }
                        role="group"
                        aria-label="Kies je antwoord"
                    >
                        {choices?.map((choice, index) => (
                            <Button
                                key={`${index}-${choice}`}
                                className={`avatar-choice choice-${index}`}
                                onClick={() => choose(choice)}
                            >
                                {choices.length > 2 && (
                                    <span className="choice-letter">
                                        {String.fromCharCode(65 + index)}
                                    </span>
                                )}

                                <span>{choice}</span>
                            </Button>
                        ))}
                    </div>
                )}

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
