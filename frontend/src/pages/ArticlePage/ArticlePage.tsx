import { useEffect, useState, useRef, useCallback } from 'react';
import { Link, useLocation, useOutletContext, useSearchParams } from 'react-router-dom';
import { Button } from '@mui/material';
import Header from '../../components/Header/Header';
import DigitalHuman from '../../components/DigitalHuman/DigitalHuman';
import Chat from '../../components/Chat/Chat';
import ChatInput from '../../components/ChatInput/ChatInput';
import QuickActions from '../../components/QuickActions/QuickActions';
import {
    startChat,
    sendMessage,
    startInteraction,
    answerInteraction,
    getSuggestion
} from '../../services/api';
import type { Message, Session } from '../../types/chat';
import type { NewsArticle } from '../../types/news';
import type { LayoutContext } from '../../layouts/MainLayout/MainLayout';
import './ArticlePage.css';

export default function ArticlePage() {
    const [params] = useSearchParams();
    const link = params.get('link') || '';

    return <ArticleConversation key={link} link={link} />;
}

function ArticleConversation({ link }: { link: string }) {
    const { settings, openMenu } = useOutletContext<LayoutContext>();
    const settingsRef = useRef(settings);

    useEffect(() => {
        settingsRef.current = settings;
    }, [settings]);

    const [question, setQuestion] = useState<string | null>(null);
    const article = useLocation().state as NewsArticle | null;

    const [session, setSession] = useState<Session>();
    const [busy, setBusy] = useState(true);
    const [pending, setPending] = useState<Message>();
    const [error, setError] = useState('');

    const requestVersion = useRef(0);

    // Antwoorden worden zichtbaar zodra de spraak begint.
    const [visibleSpeechIds, setVisibleSpeechIds] =
        useState<Set<number>>(new Set());

    const [speechError, setSpeechError] = useState('');

    const showMessage = useCallback((id: number) => {
        setVisibleSpeechIds(previous => {
            if (previous.has(id))
                return previous;

            const next = new Set(previous);
            next.add(id);

            return next;
        });
    }, []);

    const handleSpeechStart = useCallback((id: number) => {
        setSpeechError('');
        showMessage(id);
    }, [showMessage]);

    const handleSpeechEnd = useCallback((id: number) => {
        showMessage(id);
    }, [showMessage]);

    const handleSpeechError = useCallback((id: number) => {
        // Het antwoord blijft leesbaar als spraak mislukt.
        showMessage(id);

        setSpeechError(
            'Spraak kon niet worden afgespeeld. Probeer Luister opnieuw.'
        );
    }, [showMessage]);

    // Start een nieuwe conversatie.
    useEffect(() => {
        let active = true;

        requestVersion.current++;

        setPending(undefined);
        setBusy(true);
        setSession(undefined);
        setError('');
        setSpeechError('');
        setVisibleSpeechIds(new Set());

        if (!link) {
            setError('Kies eerst een artikel.');
            setBusy(false);
            return;
        }

        startChat(link, settingsRef.current)
            .then(s => {
                if (active)
                    setSession(s);
            })
            .catch(e => {
                if (active)
                    setError(e.message);
            })
            .finally(() => {
                if (active)
                    setBusy(false);
            });

        return () => {
            active = false;
        };
    }, [link]);

    // Haal de dynamische suggestievraag op.
    useEffect(() => {
        let active = true;

        setQuestion(null);

        if (session?.fase === 'gesprek') {
            getSuggestion(session.session_id)
                .then(result => {
                    if (active)
                        setQuestion(result.suggestie || null);
                })
                .catch(() => {});
        }

        return () => {
            active = false;
        };
    }, [session]);

    // Geen afzonderlijke audioverzoeken meer.
    // TalkingHead ontvangt de audio via WebSocket.
    const berichten = session?.berichten || [];

    const last = berichten
        .filter(m => m.rol === 'assistant')
        .at(-1);

    // Oudere antwoorden blijven altijd zichtbaar.
    // Alleen het nieuwste antwoord wacht op de spraak.
    const visibleMessages = berichten.filter(m => {
        if (m.rol === 'user')
            return true;

        if (!settings.stemAan)
            return true;

        if (m.spraak_id !== last?.spraak_id)
            return true;

        return visibleSpeechIds.has(m.spraak_id);
    });

    const waitingForSpeech = Boolean(
        last &&
        settings.stemAan &&
        !visibleSpeechIds.has(last.spraak_id)
    );

    const loading = busy || waitingForSpeech;

    // Voorkom dat tekst permanent verborgen blijft
    // wanneer de avatar of audiostream niet beschikbaar is.
    useEffect(() => {
        if (!waitingForSpeech || !last)
            return;

        const id = last.spraak_id;

        const timeout = window.setTimeout(() => {
            showMessage(id);
        }, 8000);

        return () => window.clearTimeout(timeout);
    }, [
        waitingForSpeech,
        last?.spraak_id,
        showMessage
    ]);

    // Toon het gebruikersbericht direct.
    async function run(
        fn: () => Promise<Session>,
        displayText?: string
    ) {
        if (loading)
            return;

        const version = requestVersion.current;

        setBusy(true);
        setError('');
        setSpeechError('');

        if (displayText) {
            setPending({
                rol: 'user',
                tekst: displayText,
                audio: null,
                spraak_id: -1
            });
        }

        try {
            const result = await fn();

            if (version === requestVersion.current)
                setSession(result);
        }
        catch (e) {
            if (version === requestVersion.current) {
                setError(
                    e instanceof Error
                        ? e.message
                        : 'Er ging iets mis.'
                );
            }
        }
        finally {
            if (version === requestVersion.current) {
                setPending(undefined);
                setBusy(false);
            }
        }
    }

    function send(text: string) {
        if (session) {
            void run(
                () => session.fase === 'spel'
                    ? answerInteraction(
                        session.session_id,
                        text,
                        settings
                    )
                    : sendMessage(
                        session.session_id,
                        text,
                        settings
                    ),
                text
            );
        }
    }

    // Antwoordmogelijkheden van de interactieve vraag.
    const choices = session?.fase === 'spel'
        ? (
            session.vraag?.soort === 'waar_niet_waar'
                ? ['Waar', 'Niet waar']
                : session.vraag?.opties
        )
        : undefined;

    const options = choices?.length &&
        !pending &&
        !waitingForSpeech ? (
        <div
            className="quiz-options chat-quiz"
            role="group"
            aria-label="Kies je antwoord"
        >
            <p>Kies je antwoord</p>

            {choices.map((o, i) => (
                <Button
                    key={o}
                    variant="contained"
                    disabled={loading}
                    onClick={() => send(o)}
                >
                    <span className="quiz-letter">
                        {String.fromCharCode(65 + i)}
                    </span>
                    {o}
                </Button>
            ))}
        </div>
    ) : undefined;

    return <>
        <Header
            title={
                session?.titel ||
                article?.titel ||
                'Nieuwsartikel'
            }
            date={article?.datum}
            onMenu={openMenu}
        />


        <div className="article-grid">
            <section className="sam-column">
                <DigitalHuman
                    message={last}
                    voiceEnabled={settings.stemAan}
                    onSpeechStart={handleSpeechStart}
                    onSpeechEnd={handleSpeechEnd}
                    onSpeechError={handleSpeechError}
                />

                <QuickActions
                    question={question}
                    source={
                        link.startsWith('https://nos.nl/')
                            ? link
                            : '#'
                    }
                    disabled={
                        loading ||
                        !session ||
                        session.fase !== 'gesprek'
                    }
                    onSend={send}
                    onOpinion={() =>
                        session && void run(
                            () => startInteraction(
                                session.session_id,
                                settings
                            ),
                            'Ik wil graag mijn mening geven over dit artikel.'
                        )
                    }
                />
            </section>

            <section className="conversation">
                <Chat
                    messages={
                        pending
                            ? [...visibleMessages, pending]
                            : visibleMessages
                    }
                    busy={loading}
                    options={options}
                />

                {error && (
                    <p role="alert" className="error">
                        {error}
                    </p>
                )}

                {speechError && (
                    <p role="status" className="error">
                        {speechError}
                    </p>
                )}

                {session?.fase === 'klaar' &&
                    !waitingForSpeech && (
                    <div className="quiz-options">
                        {session.volgend_artikel && (
                            <Button
                                variant="contained"
                                component={Link}
                                to={
                                    '/artikel?link=' +
                                    encodeURIComponent(
                                        session.volgend_artikel.link
                                    )
                                }
                                state={session.volgend_artikel}
                            >
                                Lees: {session.volgend_artikel.titel}
                            </Button>
                        )}

                        <Button component={Link} to="/">
                            Ander artikel kiezen
                        </Button>
                    </div>
                )}

                <ChatInput
                    onSend={send}
                    disabled={
                        loading ||
                        !session ||
                        session.fase === 'klaar'
                    }
                />
            </section>
        </div>
    </>;
}
