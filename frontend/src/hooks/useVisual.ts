import { useEffect, useState } from 'react';
import { getVisual } from '../services/api';
import type { VisualResponse } from '../types/visual';

const VISUAL_TIMEOUT = 22000;

export function useVisual(
    sessionId: string | undefined,
    speechId: number | undefined,
    enabled: boolean
) {
    const [result, setResult] = useState<VisualResponse | null>(null);

    useEffect(() => {
        setResult(null);

        if (
            !enabled ||
            !sessionId ||
            speechId === undefined
        ) return;

        const controller = new AbortController();
        let active = true;

        const timeout = window.setTimeout(() => {
            controller.abort();
        }, VISUAL_TIMEOUT);

        getVisual(
            sessionId,
            speechId,
            controller.signal
        )
            .then(response => {
                if (
                    active &&
                    !controller.signal.aborted &&
                    response.spraak_id === speechId
                ) {
                    setResult(response);
                }
            })
            .catch(error => {
                if (!controller.signal.aborted) {
                    console.warn(
                        '[Visual] Afbeelding ophalen mislukt:',
                        error
                    );
                }
            })
            .finally(() => {
                window.clearTimeout(timeout);
            });

        return () => {
            active = false;
            controller.abort();
            window.clearTimeout(timeout);
        };
    }, [sessionId, speechId, enabled]);

    if (
        !enabled ||
        result?.spraak_id !== speechId
    ) return null;

    return result?.visual ?? null;
}
