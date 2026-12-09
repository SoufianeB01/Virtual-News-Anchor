import { useState } from 'react';
import type { Visual } from '../../types/visual';
import './NewsVisual.css';

interface Props {
    visual: Visual;
}

export default function NewsVisual({ visual }: Props) {
    const [loaded, setLoaded] = useState(false);
    const [failed, setFailed] = useState(false);

    if (failed)
        return null;

    return (
        <figure
            className={`news-visual ${loaded ? 'visible' : ''}`}
        >
            <a
                href={visual.bron_url}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={`Bekijk de originele afbeelding: ${visual.titel}`}
            >
                <img
                    src={visual.url}
                    alt={visual.titel}
                    referrerPolicy="no-referrer"
                    onLoad={() => setLoaded(true)}
                    onError={() => setFailed(true)}
                />
            </a>

            <figcaption>
                <span className="news-visual-label">
                    Illustratief beeld
                </span>

                <div className="news-visual-credit">
                    <a
                        href={visual.bron_url}
                        target="_blank"
                        rel="noopener noreferrer"
                    >
                        {visual.titel}
                    </a>

                    <span>{visual.maker}</span>

                    <a
                        href={visual.bron_url}
                        target="_blank"
                        rel="noopener noreferrer"
                    >
                        {visual.bron}
                    </a>

                    {visual.licentie_url ? (
                        <a
                            href={visual.licentie_url}
                            target="_blank"
                            rel="noopener noreferrer"
                        >
                            {visual.licentie}
                        </a>
                    ) : (
                        <span>{visual.licentie}</span>
                    )}
                </div>
            </figcaption>
        </figure>
    );
}
