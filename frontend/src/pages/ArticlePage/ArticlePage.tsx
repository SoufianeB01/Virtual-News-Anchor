import { useEffect, useState, useRef } from 'react';
import { Link, useLocation, useOutletContext, useSearchParams } from 'react-router-dom';
import { Button } from '@mui/material';
import Header from '../../components/Header/Header';
import DigitalHuman from '../../components/DigitalHuman/DigitalHuman';
import Chat from '../../components/Chat/Chat';
import ChatInput from '../../components/ChatInput/ChatInput';
import QuickActions from '../../components/QuickActions/QuickActions';
import { startChat, sendMessage, startInteraction, answerInteraction, getSuggestion, getAudio } from '../../services/api';
import type { Message, Session } from '../../types/chat';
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
    // De stem komt los na de tekst binnen. Die bewaren we apart, zodat de sessie (en de suggestievraag) niet opnieuw laadt.
    const [stemmen, setStemmen] = useState<Record<number, Pick<Message, 'audio' | 'woorden'> | null>>({});
    const opgevraagd = useRef(new Set<string>());
    useEffect(() => {
        if (!session)
            return;
        for (const m of session.berichten) {
            const sleutel = `${session.session_id}:${m.spraak_id}`;
            if (!m.audio_bezig || opgevraagd.current.has(sleutel))
                continue;
            opgevraagd.current.add(sleutel);
            getAudio(session.session_id, m.spraak_id)
                .then(stem => setStemmen(s => ({ ...s, [m.spraak_id]: stem })))
                .catch(() => setStemmen(s => ({ ...s, [m.spraak_id]: null })));
        }
    }, [session]);
    const berichten = (session?.berichten || []).map(m => {
        if (!m.audio_bezig || !(m.spraak_id in stemmen))
            return m;
        const stem = stemmen[m.spraak_id];
        return { ...m, ...(stem || {}), audio_bezig: false };
    });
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
    // Het nieuwste antwoord van Sam; "Luister opnieuw" werkt zodra de stem daarvan binnen is.
    const last = berichten.filter(m => m.rol === 'assistant').at(-1);
    return <>
        <Header title={session?.titel || article?.titel || 'Nieuwsartikel'} source={link.startsWith('https://nos.nl/') ? link : undefined} onMenu={openMenu} />
        <div className="article-grid">
            <DigitalHuman message={last} />
            <section className="conversation">
                <Chat messages={berichten} busy={busy} />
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
                {session?.fase === 'klaar' && <div className="quiz-options">
                    {session.volgend_artikel && <Button variant="contained" component={Link} to={'/artikel?link=' + encodeURIComponent(session.volgend_artikel.link)} state={session.volgend_artikel}>
                        Lees: {session.volgend_artikel.titel}
                    </Button>}
                    <Button component={Link} to="/">
                        Ander artikel kiezen
                    </Button>
                </div>}
                <QuickActions question={question} source={link.startsWith('https://nos.nl/') ? link : '#'} disabled={busy || !session || session.fase !== 'gesprek'} onSend={send} onOpinion={() => session && void run(() => startInteraction(session.session_id, settings))} />
                <ChatInput onSend={send} disabled={busy || !session || session.fase === 'klaar'} />
            </section>
        </div>
    </>;
}
