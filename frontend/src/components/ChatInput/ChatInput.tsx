import { useState, useRef, useEffect } from 'react';
import { IconButton } from '@mui/material';
import { SendOutlined, MicNone, Mic } from '@mui/icons-material';
import './ChatInput.css';

interface RecognitionEvent {
    results: ArrayLike<ArrayLike<{ transcript: string }>>;
}

interface Recognition {
    lang: string;
    continuous: boolean;
    interimResults: boolean;
    onresult: ((event: RecognitionEvent) => void) | null;
    onend: (() => void) | null;
    onerror: ((event: { error: string }) => void) | null;
    start: () => void;
    stop: () => void;
    abort: () => void;
}

const browser = window as Window & {
    SpeechRecognition?: new () => Recognition;
    webkitSpeechRecognition?: new () => Recognition;
};

const SpeechRecognition =
    browser.SpeechRecognition || browser.webkitSpeechRecognition;

export default function ChatInput({ onSend, disabled }: {
    onSend: (s: string) => void;
    disabled: boolean;
}) {
    const [text, setText] = useState('');
    const [listening, setListening] = useState(false);
    const [micError, setMicError] = useState('');
    const recognitionRef = useRef<Recognition | null>(null);

    useEffect(() => {
        return () => recognitionRef.current?.abort();
    }, []);

    useEffect(() => {
        if (disabled)
            recognitionRef.current?.abort();
    }, [disabled]);

    function toggleMicrophone() {
        setMicError('');

        if (listening) {
            recognitionRef.current?.stop();
            return;
        }

        if (!SpeechRecognition) {
            setMicError('Deze browser ondersteunt geen spraakherkenning.');
            return;
        }

        const recognition = new SpeechRecognition();

        recognition.lang = 'nl-NL';
        recognition.continuous = false;
        recognition.interimResults = false;

        recognition.onresult = event => {
            const transcript = Array.from(event.results)
                .map(result => result[0].transcript)
                .join(' ');

            setText(previous =>
                (previous.trim() + ' ' + transcript).trim().slice(0, 500)
            );
        };

        recognition.onend = () => {
            setListening(false);
            recognitionRef.current = null;
        };

        recognition.onerror = event => {
            setListening(false);

            if (event.error === 'not-allowed') {
                setMicError('Geef toestemming om de microfoon te gebruiken.');
            } else if (event.error === 'no-speech') {
                setMicError('Geen spraak gehoord. Probeer het opnieuw.');
            } else if (event.error !== 'aborted') {
                setMicError('Spraakherkenning is niet gelukt.');
            }
        };

        recognitionRef.current = recognition;

        try {
            recognition.start();
            setListening(true);
        } catch {
            recognitionRef.current = null;
            setListening(false);
            setMicError('De microfoon kon niet worden gestart.');
        }
    }

    return <>
        <form className="chat-input" onSubmit={e => {
            e.preventDefault();

            if (text.trim() && !disabled && !listening) {
                onSend(text.trim());
                setText('');
                setMicError('');
            }
        }}>
            <input
                aria-label="Vraag aan Sam"
                placeholder={listening ? 'Ik luister...' : 'Stel een vraag aan Sam...'}
                maxLength={500}
                value={text}
                onChange={e => setText(e.target.value)}
                disabled={disabled}
            />

            <IconButton
                type="button"
                disabled={disabled}
                color={listening ? 'error' : 'default'}
                aria-label={listening ? 'Stop met luisteren' : 'Microfoon inschakelen'}
                aria-pressed={listening}
                onClick={toggleMicrophone}
            >
                {listening ? <Mic /> : <MicNone />}
            </IconButton>

            <IconButton
                className="send-button"
                type="submit"
                disabled={disabled || listening || !text.trim()}
                aria-label="Versturen"
            >
                <SendOutlined />
            </IconButton>
        </form>

        {micError && <p className="mic-error" role="alert">
            {micError}
        </p>}
    </>;
}
