import PersonOutline from '@mui/icons-material/PersonOutlined';
import AudioPlayer from '../AudioPlayer/AudioPlayer';
import type { Message } from '../../types/chat';
import './ChatMessage.css';
export default function ChatMessage({ message }: {
    message: Message;
}) {
    const sam = message.rol === 'assistant';
    return <div className={'message ' + (sam ? 'sam-message' : 'user-message')}>
        <div className="message-avatar">
            {sam ? 'S' : <PersonOutline />}
        </div>
        <div className="message-bubble">
            {sam && <strong>Sam</strong>}
            <p>
                {message.tekst}
            </p>
            {!!message.bronnen?.length && <p className="message-sources">
                Bronnen:
                {message.bronnen.filter(([, url]) => /^https?:\/\//.test(url)).map(([titel, url]) => <a key={url} href={url} target="_blank" rel="noopener noreferrer">{titel}</a>)}
            </p>}
            {message.audio_bezig && <p className="audio-status">Stem wordt gemaakt…</p>}
            {message.audio && <AudioPlayer audio={message.audio} />}
        </div>
    </div>;
}
