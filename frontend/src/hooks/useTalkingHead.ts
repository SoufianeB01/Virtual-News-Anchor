import { useRef, useState, useCallback } from 'react';
import type { Message } from '../types/chat';

export function useTalkingHead() {
    const frame = useRef<HTMLIFrameElement>(null);
    const [ready, setReady] = useState(false);

    const speak = useCallback((message: Message) => {
        if (!message.tekst.trim())
            return;

        frame.current?.contentWindow?.postMessage({
            type: 'sam-stream',
            tekst: message.tekst,
            spraak_id: message.spraak_id
        }, window.location.origin);
    }, []);

    const stop = useCallback(() => {
        frame.current?.contentWindow?.postMessage({
            type: 'sam-stop'
        }, window.location.origin);
    }, []);

    return { frame, ready, setReady, speak, stop };
}
