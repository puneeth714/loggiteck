import { useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { InvestigationPanel } from './components/InvestigationPanel';
import { GlobalDocsUpload } from './components/GlobalDocsUpload';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState('investigation');

  return (
    <div className="app-container">
      <Sidebar activeTab={activeTab} onTabChange={setActiveTab} />

      <main className="main-view">
        {activeTab === 'investigation' && <InvestigationPanel />}

        {activeTab === 'kb' && (
          <div className="content-wrapper">
            <GlobalDocsUpload />
          </div>
        )}

        {(activeTab === 'history' || activeTab === 'config') && (
          <div className="placeholder-view">
            <h2>🚧 Coming Soon</h2>
            <p>This feature is under development.</p>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
