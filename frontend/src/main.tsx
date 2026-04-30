import React from 'react';
import ReactDOM from 'react-dom/client';
import { MarkdownContext } from '@a2ui/react/v0_9';
import { renderMarkdown } from '@a2ui/markdown-it';
import App from './App';
import './styles.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <MarkdownContext.Provider value={renderMarkdown}>
      <App />
    </MarkdownContext.Provider>
  </React.StrictMode>
);
