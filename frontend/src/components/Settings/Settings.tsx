import { useState, useEffect } from 'react';
import { Switch } from '@mui/material';
import { Mic, DarkModeOutlined } from '@mui/icons-material';
import type { Settings as Values } from '../../types/chat';
import './Settings.css';

export default function Settings({ value, onChange }: {
    value: Values;
    onChange: (v: Values) => void;
}) {
    const [darkMode, setDarkMode] = useState(
        () => localStorage.getItem('sam-darkmode') === 'true'
    );

    useEffect(() => {
        document.documentElement.classList.toggle('dark-mode', darkMode);
        localStorage.setItem('sam-darkmode', String(darkMode));
    }, [darkMode]);

    return <section className="settings">
        <h3>Instellingen</h3>

        <label>
            <Mic /> Stem
            <Switch
                checked={value.stemAan}
                onChange={e => onChange({
                    ...value,
                    stemAan: e.target.checked
                })}
            />
        </label>

        <label className="setting-select">Snelheid
            <select
                value={value.snelheid}
                onChange={e => onChange({
                    ...value,
                    snelheid: e.target.value
                })}
            >
                {["Langzaam", "Normaal", "Snel"].map(snelheid =>
                    <option key={snelheid}>{snelheid}</option>
                )}
            </select>
        </label>

        {/* <label className="dark-mode-setting">
            <DarkModeOutlined /> Dark mode
            <Switch
                checked={darkMode}
                onChange={e => setDarkMode(e.target.checked)}
            />
        </label> */}
    </section>;
}
