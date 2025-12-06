import { useState } from 'react';
import { api } from '../services/api';
import './DataIngestion.css';

interface DataIngestionProps {
    sessionId: string;
    requestedLogs: string[];
    onUploadComplete: () => void;
}

export function DataIngestion({ sessionId, requestedLogs, onUploadComplete }: DataIngestionProps) {
    const [uploadedFiles, setUploadedFiles] = useState<Set<string>>(new Set());
    const [uploading, setUploading] = useState(false);

    const handleFileUpload = async (file: File) => {
        if (!sessionId) return;

        setUploading(true);
        try {
            await api.uploadInvestigationLog(sessionId, file);
            setUploadedFiles(prev => new Set(prev).add(file.name));
        } catch (err) {
            console.error('Upload failed', err);
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="data-ingestion">
            <div className="panel-header">
                <h3>📤 Local Incident Logs</h3>
                <p className="panel-subtitle">Upload logs for this specific incident</p>
            </div>

            <div className="ingestion-content">
                {requestedLogs.length === 0 ? (
                    <div className="empty-state">
                        <p>No specific logs requested yet. You can upload relevant logs below.</p>
                    </div>
                ) : (
                    <div className="log-requests">
                        <h4>Requested Logs:</h4>
                        {requestedLogs.map((logName, idx) => {
                            const isUploaded = Array.from(uploadedFiles).some(f => f.includes(logName) || logName.includes(f));
                            return (
                                <div key={idx} className={`log-request-item ${isUploaded ? 'uploaded' : 'pending'}`}>
                                    <div className="log-icon">{isUploaded ? '✅' : '📄'}</div>
                                    <div className="log-info">
                                        <div className="log-name">{logName}</div>
                                        <div className="log-status">{isUploaded ? 'Uploaded' : 'Pending Upload'}</div>
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                )}

                <div className="generic-upload-section">
                    <label className="upload-btn">
                        {uploading ? 'Uploading...' : 'Select Log File'}
                        <input
                            type="file"
                            onChange={(e) => e.target.files?.[0] && handleFileUpload(e.target.files[0])}
                            disabled={uploading}
                        />
                    </label>
                </div>

                <div className="uploaded-list">
                    {Array.from(uploadedFiles).map((file, idx) => (
                        <div key={idx} className="uploaded-file-item">
                            ✅ {file}
                        </div>
                    ))}
                </div>

                <button
                    className="start-analysis-btn"
                    onClick={onUploadComplete}
                    disabled={uploading || (requestedLogs.length > 0 && uploadedFiles.size === 0)}
                >
                    ⚡ Start Agentic Analysis
                </button>
            </div>
        </div>
    );
}
