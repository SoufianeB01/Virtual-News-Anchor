import { createTheme } from '@mui/material/styles';
export const theme = createTheme({ palette: { primary: { main: '#6020b5' }, background: { default: '#ffffff' }, text: { primary: '#101020' } }, typography: { fontFamily: 'Arial, sans-serif' }, shape: { borderRadius: 12 }, components: { MuiButton: { styleOverrides: { root: { textTransform: 'none' } } } } });
