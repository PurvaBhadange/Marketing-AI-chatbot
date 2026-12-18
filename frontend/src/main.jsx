import React from 'react';
import ReactDOM from 'react-dom/client';
import App from 'cjn-entry';
import './index.css';
import './widget.css';
import Preview from './Preview';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    {new URLSearchParams(location.search).get('widget')==='1'?<App/>:<Preview/>}
  </React.StrictMode>
);