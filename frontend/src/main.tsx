import { Component, type ReactNode } from 'react';
import { createRoot } from 'react-dom/client';
import { ThemeProvider } from '@mui/material/styles';
import App from './App';
import { theme } from './styles/theme';
import './styles/theme.css';
class ErrorBoundary extends Component<{
    children: ReactNode;
}, {
    error: string;
}> {
    state = { error: '' };
    static getDerivedStateFromError(error: Error) {
        return { error: error.message };
    }
    render() {
        if (this.state.error) {
            return <section role="alert">
                <h1>Sam kon niet starten</h1>
                <p>
                    {this.state.error}
                </p>
                <button onClick={() => location.reload()}>Opnieuw proberen</button>
            </section>;
        }
        return this.props.children;
    }
}
const root = document.getElementById('root');
if (!root)
    throw new Error('Root-element ontbreekt');
createRoot(root).render(<ErrorBoundary>

    <ThemeProvider theme={theme}>

        <App />

    </ThemeProvider>

</ErrorBoundary>);
