import {
    MenuBookOutlined,
    HelpOutlined as HelpOutline,
    OpenInNew,
    ChatBubbleOutlined as ChatBubbleOutline
} from '@mui/icons-material';
import { Button } from '@mui/material';
import './QuickActions.css';
export default function QuickActions({ onSend, onOpinion, source, disabled, question }: {
    onSend: (s: string) => void;
    onOpinion: () => void;
    source: string;
    question?: string | null;
    disabled: boolean;
}) {
    return <div className="quick-actions">
        <Button disabled={disabled} onClick={() => onSend('Kun je meer context geven?')} startIcon={<MenuBookOutlined />}>Meer context</Button>
        <Button disabled={disabled || !question} onClick={() => question && onSend(question)} startIcon={<HelpOutline />}>{question || 'Vraag bedenken…'}</Button>
        <Button href={source} target="_blank" rel="noopener noreferrer" startIcon={<OpenInNew />}>Originele bron</Button>
        <Button disabled={disabled} onClick={onOpinion} startIcon={<ChatBubbleOutline />}>Wat vind jij?</Button>
    </div>;
}
