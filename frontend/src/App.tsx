import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from './layouts/MainLayout/MainLayout';
import HomePage from './pages/HomePage/HomePage';
import ArticlePage from './pages/ArticlePage/ArticlePage';
export default function App() {
    return (<BrowserRouter>

        <Routes>

            <Route element={<MainLayout />}>

                <Route index element={<HomePage />} />

                <Route path="artikel" element={<ArticlePage />} />

                <Route path="*" element={<Navigate to="/" replace />} />

            </Route>

        </Routes>

    </BrowserRouter>);
}
