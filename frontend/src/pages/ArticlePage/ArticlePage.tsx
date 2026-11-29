import { useEffect, useState, useRef } from 'react';
import { useLocation, useOutletContext, useSearchParams } from 'react-router-dom';
import { Button } from '@mui/material';
import Header from '../../components/Header/Header';
import DigitalHuman from '../../components/DigitalHuman/DigitalHuman';
import Chat from '../../components/Chat/Chat';
import ChatInput from '../../components/ChatInput/ChatInput';
import QuickActions from '../../components/QuickActions/QuickActions';
import { startChat, sendMessage, startInteraction, answerInteraction, getSuggestion } from '../../services/api';
import type { Session } from '../../types/chat';
import type { NewsArticle } from '../../types/news';
import type { LayoutContext } from '../../layouts/MainLayout/MainLayout';
import './ArticlePage.css';
export default function ArticlePage() {
    const { settings, openMenu } = useOutletContext<LayoutContext>();
    const settingsRef = useRef(settings);
    useEffect(() => { settingsRef.current = settings; }, [settings]);
    const [question, setQuestion] = useState<string | null>(null);
    const [params] = useSearchParams();
    const link = params.get('link') || '';
    const article = useLocation().state as NewsArticle | null;
    const [session, setSession] = useState<Session>();
    const [busy, setBusy] = useState(true);
    const [error, setError] = useState('');
    useEffect(() => {
        let active = true;
        setBusy(true);
        setSession(undefined);
        setError('');
        if (!link) {
            setError('Kies eerst een artikel.');
            setBusy(false);
            return;
        }
        startChat(link, settingsRef.current).then(s => {
            if (active)
                setSession(s);
        }).catch(e => {
            if (active)
                setError(e.message);
        }).finally(() => {
            if (active)
                setBusy(false);
        });
        return () => {
            active = false;
        };
    }, [link]);
    useEffect(() => {
        let active = true;
        setQuestion(null);
        if (session?.fase === 'gesprek') {
            getSuggestion(session.session_id).then(result => {
                if (active) setQuestion(result.suggestie || null);
            }).catch(() => {});
        }
        return () => { active = false; };
    }, [session]);
    async function run(fn: () => Promise<Session>) {
        if (busy)
            return;
        setBusy(true);
        setError('');
        try {
            setSession(await fn());
        }
        catch (e) {
            setError(e instanceof Error ? e.message : 'Er ging iets mis.');
        }
        finally {
            setBusy(false);
        }
    }
    function send(text: string) {
        if (session)
            void run(() => session.fase === 'spel' ? answerInteraction(session.session_id, text, settings) : sendMessage(session.session_id, text, settings));
    }
    const last = session?.berichten.filter(m => m.rol === 'assistant' && m.audio).at(-1);
    return <>
        <Header title={session?.titel || article?.titel || 'Nieuwsartikel'} source={link.startsWith('https://nos.nl/') ? link : undefined} onMenu={openMenu} />
        <div className="article-grid">
            <DigitalHuman message={last} />
            <section className="conversation">
                <Chat messages={session?.berichten || []} busy={busy} />
                {error && <p role="alert" className="error">
                    {error}
                </p>}
                {session?.vraag?.opties && <div className="quiz-options">
                    {session.vraag.opties.map(o => <Button key={o} disabled={busy} onClick={() => send(o)}>
                        {o}
                    </Button>)}
                </div>}
                {session?.vraag?.soort === 'waar_niet_waar' && <div className="quiz-options">
                    {['Waar', 'Niet waar'].map(o => <Button key={o} disabled={busy} onClick={() => send(o)}>
                        {o}
                    </Button>)}
                </div>}
                <QuickActions question={question} source={link.startsWith('https://nos.nl/') ? link : '#'} disabled={busy || !session || session.fase !== 'gesprek'} onSend={send} onOpinion={() => session && void run(() => startInteraction(session.session_id, settings))} />
                <ChatInput onSend={send} disabled={busy || !session || session.fase === 'klaar'} />
            </section>
        </div>
    </>;
}
