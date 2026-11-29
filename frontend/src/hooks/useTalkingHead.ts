import { useRef, useState } from 'react';
import type { Message } from '../types/chat';
export function useTalkingHead() {
    const frame = useRef<HTMLIFrameElement>(null);
    const [ready, setReady] = useState(false);
    function speak(message: Message) {
        if (!message.audio)
            return;
        frame.current?.contentWindow?.postMessage({ type: 'sam-speak', audio: message.audio, woorden: message.woorden || [] }, window.location.origin);
    }
    return { frame, ready, setReady, speak };
}
