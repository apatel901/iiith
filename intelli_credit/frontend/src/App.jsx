import { Routes, Route } from 'react-router-dom';
import Header from './components/Header';
import Dashboard from './pages/Dashboard';
import Ingestion from './pages/Ingestion';
import Research from './pages/Research';
import Scoring from './pages/Scoring';
import CAMPreview from './pages/CAMPreview';

function Layout({ children, variant = 'primary' }) {
  return (
    <div className="min-h-screen flex flex-col bg-background-light">
      <Header variant={variant} />
      <main className="flex-1">{children}</main>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout><Dashboard /></Layout>} />
      <Route path="/ingestion" element={<Layout variant="light"><Ingestion /></Layout>} />
      <Route path="/research" element={<Research />} />
      <Route path="/scoring" element={<Layout variant="light"><Scoring /></Layout>} />
      <Route path="/cam" element={<Layout variant="light"><CAMPreview /></Layout>} />
    </Routes>
  );
}
