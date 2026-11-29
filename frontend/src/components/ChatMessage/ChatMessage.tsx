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
            {message.audio && <AudioPlayer audio={message.audio} />}
        </div>
    </div>;
}
