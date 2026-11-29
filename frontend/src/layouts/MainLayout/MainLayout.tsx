import { useState } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import SidebarLeft from '../../components/SidebarLeft/SidebarLeft';
import type { Settings } from '../../types/chat';
import './MainLayout.css';
export interface LayoutContext {
    settings: Settings;
    openMenu: () => void;
}
export default function MainLayout() {
    const [open, setOpen] = useState(false);
    const [settings, setSettings] = useState<Settings>({ stemAan: true, stem: 'Maarten', snelheid: 'Normaal' });
    const location = useLocation();
    const [last, setLast] = useState<string | null>(null);
    const current = location.pathname === '/artikel' ? location.pathname + location.search : null;
    return <div className="main-layout">
        <SidebarLeft open={open} close={() => setOpen(false)} settings={settings} onChange={setSettings} articlePath={current || last} />
        <main className={current ? "article-main" : "home-main"} onClick={() => {
            if (current && current !== last)
                setLast(current);
        }}>
            <Outlet context={{ settings, openMenu: () => setOpen(true) } satisfies LayoutContext} />
        </main>
    </div>;
}
