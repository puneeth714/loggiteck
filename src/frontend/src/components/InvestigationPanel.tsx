import { useState } from 'react';
import { AgentConsole } from './AgentConsole';
import { DataIngestion } from './DataIngestion';
import { api } from '../services/api';
import './InvestigationPanel.css';

interface Message {
    role: 'user' | 'assistant';
    content: string;
}

export function InvestigationPanel() {
    const [description, setDescription] = useState('');
    const [sessionId, setSessionId] = useState<string | null>(null);
    const [messages, setMessages] = useState<Message[]>([]);
    const [requestedLogs, setRequestedLogs] = useState<string[]>([]);
    const [loading, setLoading] = useState(false);
    const [started, setStarted] = useState(false);
    const [selectedFiles, setSelectedFiles] = useState<File[]>([]);

    const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files) {
            setSelectedFiles(Array.from(e.target.files));
        }
    };

    const handleStart = async () => {
        if (!description.trim()) return;

        setStarted(true);
        setLoading(true);
        setMessages([{ role: 'user', content: `Incident Description: ${description}` }]);

        try {
            const response = await api.startInvestigation(description, selectedFiles);
            setSessionId(response.session_id);
            setMessages(prev => [...prev, ...response.messages]);
            setRequestedLogs(response.requested_logs || []);
        } catch (err) {
            console.error(err);
            setMessages(prev => [...prev, { role: 'assistant', content: '❌ Error starting investigation.' }]);
            setStarted(false); // Reset on error so user can try again
        } finally {
            setLoading(false);
        }
    };

    const handleAnalysisTrigger = async () => {
        if (!sessionId) return;

        setLoading(true);
        try {
            const response = await api.triggerAnalysis(sessionId);
            setMessages(prev => [...prev, ...response.messages]);
        } catch (err) {
            console.error(err);
            setMessages(prev => [...prev, { role: 'assistant', content: '❌ Error during analysis.' }]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="investigation-panel fade-in">
            <div className="panel-top-bar">
                <div className="incident-header">
                    <h2>Incident Investigation</h2>
                    {sessionId && <span className="session-badge">ID: {sessionId.slice(0, 8)}</span>}
                </div>
                <div className="engine-status">
                    <span className="status-dot"></span>
                    LLM Engine Online (Gemini 1.5 Flash)
                </div>
            </div>

            <div className="investigation-grid">
                <div className="left-column">
                    {!started ? (
                        <div className="start-form">
                            <h3>Describe the Incident</h3>
                            <textarea
                                placeholder="e.g., VoLTE call drops observed in cluster-04 since 10 AM..."
                                value={description}
                                onChange={(e) => setDescription(e.target.value)}
                            />

                            <div className="initial-upload-section">
                                <h4>Attach Logs (Optional)</h4>
                                <p className="hint-text">Upload logs now to skip the request step.</p>
                                <input
                                    type="file"
                                    multiple
                                    onChange={handleFileSelect}
                                    className="file-input"
                                />
                                {selectedFiles.length > 0 && (
                                    <div className="selected-files-list">
                                        {selectedFiles.map((f, i) => (
                                            <div key={i} className="file-chip">📄 {f.name}</div>
                                        ))}
                                    </div>
                                )}
                            </div>

                            <button onClick={handleStart} disabled={!description.trim() || loading}>
                                {loading ? 'Starting...' : 'Start Investigation'}
                            </button>
                        </div>
                    ) : (
                        <>
                            <DataIngestion
                                sessionId={sessionId || ''}
                                requestedLogs={requestedLogs}
                                onUploadComplete={handleAnalysisTrigger}
                            />

                            <div className="knowledge-base-mini">
                                <div className="panel-header">
                                    <h3>📚 Active Knowledge Base</h3>
                                </div>
                                <div className="kb-list">
                                    <div className="kb-item">📄 IMS_TS_Rel16.pdf</div>
                                    <div className="kb-item">📄 K8s_Troubleshoot.pdf</div>
                                </div>
                            </div>
                        </>
                    )}
                </div>

                <div className="right-column">
                    <AgentConsole messages={messages} loading={loading} />
                </div>
            </div>
        </div>
    );
}
