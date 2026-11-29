import { Switch } from '@mui/material';
import { Mic } from '@mui/icons-material';
import type { Settings as Values } from '../../types/chat';
import './Settings.css';
export default function Settings({ value, onChange }: {
    value: Values;
    onChange: (v: Values) => void;
}) {
    return <section className="settings">
        <h3>Instellingen</h3>
        <label>
            <Mic /> Stem
            <Switch checked={value.stemAan} onChange={e => onChange({ ...value, stemAan: e.target.checked })} />
        </label>
        <label className="setting-select">Stem kiezen
            <select value={value.stem} onChange={e => onChange({ ...value, stem: e.target.value })}>
                {["Colette", "Maarten", "Fenna", "Dena (Vlaams)", "Arnaud (Vlaams)"].map(stem => <option key={stem}>{stem}</option>)}
            </select>
        </label>
        <label className="setting-select">Snelheid
            <select value={value.snelheid} onChange={e => onChange({ ...value, snelheid: e.target.value })}>
                {["Langzaam", "Normaal", "Snel"].map(snelheid => <option key={snelheid}>{snelheid}</option>)}
            </select>
        </label>
    </section>;
}
