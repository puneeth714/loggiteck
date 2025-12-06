import { useState } from 'react';
import { api } from '../services/api';
import './LogUpload.css';

interface LogUploadProps {
    onAnalysisComplete: (data: any) => void;
}

export function LogUpload({ onAnalysisComplete }: LogUploadProps) {
    const [platformLog, setPlatformLog] = useState<File | null>(null);
    const [appLog, setAppLog] = useState<File | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleFileChange = (type: 'platform' | 'app', file: File | null) => {
        if (type === 'platform') {
            setPlatformLog(file);
        } else {
            setAppLog(file);
        }
        setError('');
    };

    const handleAnalyze = async () => {
        if (!platformLog || !appLog) {
            setError('Please upload both platform and application logs');
            return;
        }

        setLoading(true);
        setError('');

        try {
            // Upload both files
            const platformUpload = await api.uploadLog(platformLog);
            const appUpload = await api.uploadLog(appLog);

            // Trigger analysis
            const analysis = await api.analyzeLogs(
                platformUpload.path,
                appUpload.path
            );

            onAnalysisComplete(analysis);
        } catch (err) {
            setError('Analysis failed. Please try again.');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="log-upload fade-in">
            <div className="upload-card">
                <h2>📊 Log Analysis</h2>
                <p className="subtitle">Upload your system and application logs for automated RCA</p>

                <div className="upload-grid">
                    <div className="upload-section">
                        <h3>🖥️ Platform Logs</h3>
                        <p className="hint">System logs, syslog, kernel messages</p>
                        <label className="file-upload">
                            <input
                                type="file"
                                onChange={(e) => handleFileChange('platform', e.target.files?.[0] || null)}
                                accept=".log,.txt"
                            />
                            <div className="file-upload-label">
                                {platformLog ? (
                                    <>
                                        <span className="file-icon">✓</span>
                                        <span>{platformLog.name}</span>
                                    </>
                                ) : (
                                    <>
                                        <span className="file-icon">📁</span>
                                        <span>Choose Platform Log</span>
                                    </>
                                )}
                            </div>
                        </label>
                    </div>

                    <div className="upload-section">
                        <h3>📱 Application Logs</h3>
                        <p className="hint">IMS, EPC, service logs</p>
                        <label className="file-upload">
                            <input
                                type="file"
                                onChange={(e) => handleFileChange('app', e.target.files?.[0] || null)}
                                accept=".log,.txt"
                            />
                            <div className="file-upload-label">
                                {appLog ? (
                                    <>
                                        <span className="file-icon">✓</span>
                                        <span>{appLog.name}</span>
                                    </>
                                ) : (
                                    <>
                                        <span className="file-icon">📁</span>
                                        <span>Choose App Log</span>
                                    </>
                                )}
                            </div>
                        </label>
                    </div>
                </div>

                {error && <div className="error-message">{error}</div>}

                <button
                    className="analyze-btn"
                    onClick={handleAnalyze}
                    disabled={loading || !platformLog || !appLog}
                >
                    {loading ? '⏳ Analyzing...' : '🚀 Start Analysis'}
                </button>
            </div>
        </div>
    );
}
