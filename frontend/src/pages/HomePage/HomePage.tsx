import { useEffect, useState } from 'react';
import { useOutletContext } from 'react-router-dom';
import { Button } from '@mui/material';
import Header from '../../components/Header/Header';
import DigitalHuman from '../../components/DigitalHuman/DigitalHuman';
import NewsCard from '../../components/NewsCard/NewsCard';
import { getNews } from '../../services/api';
import type { NewsArticle } from '../../types/news';
import type { Message } from '../../types/chat';
import type { LayoutContext } from '../../layouts/MainLayout/MainLayout';
import './HomePage.css';

const welcomeMessage: Message = {
    rol: 'assistant',
    tekst: 'Hoi! Ik ben Sam, jouw digitale nieuwslezer. Welk nieuws wil je vandaag ontdekken?',
    audio: null,
    spraak_id: 0
};

export default function HomePage() {
    const { openMenu, settings } = useOutletContext<LayoutContext>();

    const [news, setNews] = useState<NewsArticle[]>([]);
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(true);
    const [suggestion, setSuggestion] = useState<NewsArticle>();

    useEffect(() => {
        getNews()
            .then(setNews)
            .catch(e => setError(e.message))
            .finally(() => setLoading(false));
    }, []);

    return <>
        <Header onMenu={openMenu} />

        <h1 className="home-title">Nieuws ontdekken</h1>

        <div className="home-grid">
            <DigitalHuman
                message={welcomeMessage}
                voiceEnabled={settings.stemAan}
                greeting
            />

            <section className="home-news">
                <div className="welcome">
                    <strong>Sam</strong>

                    <p>{welcomeMessage.tekst}</p>

                    <Button
                        variant="contained"
                        disabled={!news.length}
                        onClick={() =>
                            setSuggestion(
                                news[Math.floor(Math.random() * news.length)]
                            )
                        }
                    >
                        Doe een suggestie
                    </Button>

                    {suggestion && <NewsCard article={suggestion} />}
                </div>
            </section>
        </div>

        <section className="latest-news">
            <h2>Laatste nieuws</h2>

            {loading && <p>Nieuws ophalen...</p>}

            {error && <p role="alert">{error}</p>}

            {!loading && !error && !news.length &&
                <p>Geen nieuws beschikbaar.</p>
            }

            <div className="news-grid">
                {news.map(a =>
                    <NewsCard key={a.link} article={a} />
                )}
            </div>
        </section>
    </>;
}
