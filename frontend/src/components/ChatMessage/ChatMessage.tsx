import type { ReactNode } from 'react';
import PersonOutline from '@mui/icons-material/PersonOutlined';
import type { Message } from '../../types/chat';
import './ChatMessage.css';

export default function ChatMessage({ message, children }: {
    message: Message;
    children?: ReactNode;
}) {
    const sam = message.rol === 'assistant';

    return <div
        className={'message ' + (sam ? 'sam-message' : 'user-message')}
        aria-label={sam ? 'Sam' : 'Jij'}
    >
        <div className="message-avatar" aria-hidden="true">
            {sam ? (
            <img src="/images/samprofielfoto.png" alt="Sam" />
        ) : (
            <PersonOutline />
        )}
        </div>

        <div className="message-bubble">
            <p>
                {message.tekst}
            </p>

            {!!message.bronnen?.length && <p className="message-sources">
                Bronnen:
                {message.bronnen
                    .filter(([, url]) => /^https?:\/\//.test(url))
                    .map(([titel, url]) => <a
                        key={url}
                        href={url}
                        target="_blank"
                        rel="noopener noreferrer"
                    >
                        {titel}
                    </a>)}
            </p>}

            {children}
        </div>
    </div>;
}
