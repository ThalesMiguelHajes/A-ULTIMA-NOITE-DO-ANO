import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './App';
import { ErrorBoundary } from './components/ErrorBoundary';
import { registerServiceWorker } from './services/offline';
import '@fontsource/eb-garamond/latin-400.css';
import '@fontsource/eb-garamond/latin-400-italic.css';
import '@fontsource/eb-garamond/latin-600.css';
import '@fontsource/im-fell-english/latin-400.css';
import '@fontsource/im-fell-english/latin-400-italic.css';
import '@fontsource/special-elite/latin-400.css';
import '@fontsource/caveat/latin-500.css';
import './styles/base.css';
import './styles/player.css';
import './styles/tools.css';
import './styles/master.css';
import './styles/macabre.css';
import './styles/narrative.css';
import { InkFilters } from './components/Sigils';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ErrorBoundary>
      <InkFilters />
      <App />
    </ErrorBoundary>
  </StrictMode>,
);

registerServiceWorker();
