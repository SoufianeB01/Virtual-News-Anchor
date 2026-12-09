import { IconButton, Button } from '@mui/material';
import { ArrowBack, OpenInNew, Menu } from '@mui/icons-material';
import { Link } from 'react-router-dom';
import Logo from '../Logo/Logo';
import { formatDate } from '../../utils/formatDate';
import './Header.css';

export default function Header({ title, source, date, onMenu }: {
    title?: string;
    source?: string;
    date?: string | null;
    onMenu: () => void;
}) {
    const formattedDate = formatDate(date);

    return <>
        <div className="mobile-header">
            <IconButton aria-label="Menu openen" onClick={onMenu}>
                <Menu />
            </IconButton>
            <Logo />
        </div>

        {title && <header className="article-header">
            <IconButton component={Link} to="/" aria-label="Terug naar nieuws">
                <ArrowBack />
            </IconButton>

            <div>
                <h1>{title}</h1>

                <p style={{ fontSize: 14, lineHeight: 1.5 }}>
                    {formattedDate && <>
                        <time dateTime={date || undefined}>
                            {formattedDate}
                        </time>
                        {'\n'}
                    </>}
                    <span style={{ display: 'block' }}>Bron: NOS</span>
                </p>
            </div>

            {source && <Button
                variant="outlined"
                href={source}
                target="_blank"
                rel="noopener noreferrer"
                startIcon={<OpenInNew />}
            >
                Originele bron
            </Button>}
        </header>}
    </>;
}