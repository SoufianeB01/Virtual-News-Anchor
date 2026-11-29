import { NavLink } from 'react-router-dom';
import { HomeOutlined, Close } from '@mui/icons-material';
import ChatBubbleOutline from '@mui/icons-material/ChatBubbleOutlineOutlined';
import { IconButton } from '@mui/material';
import Logo from '../Logo/Logo';
import Settings from '../Settings/Settings';
import type { Settings as Values } from '../../types/chat';
import './SidebarLeft.css';
export default function SidebarLeft({ open, close, settings, onChange, articlePath }: {
    open: boolean;
    close: () => void;
    settings: Values;
    onChange: (v: Values) => void;
    articlePath: string | null;
}) {
    return <aside className={'sidebar ' + (open ? 'sidebar-open' : '')}>
        <div className="sidebar-brand">
            <Logo />
            <IconButton className="sidebar-close" onClick={close} aria-label="Menu sluiten">
                <Close />
            </IconButton>
        </div>
        <nav>
            <NavLink end to="/" onClick={close}>
                <HomeOutlined />Nieuws ontdekken
            </NavLink>
            {articlePath ? <NavLink to={articlePath} onClick={close}>
                <ChatBubbleOutline />Gesprek
            </NavLink> : <span className="nav-disabled">
                <ChatBubbleOutline />Gesprek
            </span>}
        </nav>
        <Settings value={settings} onChange={onChange} />
    </aside>;
}
