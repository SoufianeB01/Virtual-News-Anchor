import type { NewsArticle } from './news';
export interface Message {
    rol: 'assistant' | 'user';
    tekst: string;
    audio: string | null;
    woorden?: [
        string,
        number,
        number
    ][];
    spraak_id: number;
    audio_bezig?: boolean;
    bronnen?: [titel: string, url: string][];
}
export interface Session {
    session_id: string;
    fase: string;
    titel: string;
    bron: string;
    berichten: Message[];
    suggestie?: string | null;
    volgend_artikel?: NewsArticle | null;
    vraag?: {
        soort: string;
        vraag?: string;
        opties?: string[];
        [key: string]: unknown;
    };
}
export interface Settings {
    stemAan: boolean;
    stem: string;
    snelheid: string;
}
