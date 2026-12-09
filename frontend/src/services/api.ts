import type { Session, Settings } from '../types/chat';
import type { NewsArticle } from '../types/news';

const base = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export async function api<T>(path: string, body?: unknown): Promise<T> {
    const response = await fetch(
        base + path,
        body === undefined
            ? undefined
            : {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body)
            }
    );

    if (!response.ok) {
        const data = await response.json().catch(() => null);

        throw new Error(
            typeof data?.detail === 'string'
                ? data.detail
                : `Verzoek mislukt (${response.status})`
        );
    }

    return response.json() as Promise<T>;
}

export const getNews = () =>
    api<NewsArticle[]>('/api/news');

const voice = (settings: Settings) => ({
    stem_aan: settings.stemAan,
    stem: settings.stem,
    tempo: settings.snelheid
});

export const startChat = (link: string, settings: Settings) =>
    api<Session>('/api/chat/start', {
        link,
        ...voice(settings),
        zoeken: true
    });

export const sendMessage = (
    session_id: string,
    message: string,
    settings: Settings
) =>
    api<Session>('/api/chat/message', {
        session_id,
        message,
        ...voice(settings)
    });

export const startInteraction = (
    session_id: string,
    settings: Settings
) =>
    api<Session>('/api/interactions/start', {
        session_id,
        ...voice(settings)
    });

export const answerInteraction = (
    session_id: string,
    answer: string,
    settings: Settings
) =>
    api<Session>('/api/interactions/answer', {
        session_id,
        answer,
        ...voice(settings)
    });

export const getSuggestion = (session_id: string) =>
    api<Session>('/api/chat/suggestion', {
        session_id,
        message: ''
    });
