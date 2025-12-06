import { useState } from 'react';
import './GlobalDocsUpload.css';

interface GlobalDocsUploadProps {
    onUploadComplete?: (data: any) => void;
}

export function GlobalDocsUpload({ onUploadComplete }: GlobalDocsUploadProps) {
    const [file, setFile] = useState<File | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');
    const [uploadedDocs, setUploadedDocs] = useState<any[]>([]);

    const handleFileChange = (selectedFile: File | null) => {
        setFile(selectedFile);
        setError('');
        setSuccess('');
    };

    const handleUpload = async () => {
        if (!file) {
            setError('Please select a file to upload');
            return;
        }

        setLoading(true);
        setError('');
        setSuccess('');

        try {
            const formData = new FormData();
            formData.append('file', file);

            const response = await fetch('http://localhost:8000/upload/docs', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                throw new Error('Upload failed');
            }

            const result = await response.json();
            setSuccess(`✓ ${result.filename} uploaded successfully! (${result.chunks} chunks indexed)`);
            setFile(null);

            if (onUploadComplete) {
                onUploadComplete(result);
            }

            // Refresh docs list
            loadDocsList();
        } catch (err) {
            setError('Upload failed. Please try again.');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const loadDocsList = async () => {
        try {
            const response = await fetch('http://localhost:8000/docs/list');
            const data = await response.json();
            setUploadedDocs(data.documents || []);
        } catch (err) {
            console.error('Failed to load docs list:', err);
        }
    };

    // Load docs on mount
    useState(() => {
        loadDocsList();
    });

    return (
        <div className="global-docs-upload fade-in">
            <div className="upload-card">
                <h2>📚 Knowledge Base</h2>
                <p className="subtitle">Upload documentation for AI-powered troubleshooting</p>

                <div className="upload-section">
                    <h3>📄 Upload Documentation</h3>
                    <p className="hint">PDF, TXT files - Product manuals, runbooks, past incidents</p>

                    <label className="file-upload">
                        <input
                            type="file"
                            onChange={(e) => handleFileChange(e.target.files?.[0] || null)}
                            accept=".pdf,.txt,.log"
                        />
                        <div className="file-upload-label">
                            {file ? (
                                <>
                                    <span className="file-icon">✓</span>
                                    <span>{file.name}</span>
                                </>
                            ) : (
                                <>
                                    <span className="file-icon">📁</span>
                                    <span>Choose Documentation File</span>
                                </>
                            )}
                        </div>
                    </label>

                    {error && <div className="error-message">{error}</div>}
                    {success && <div className="success-message">{success}</div>}

                    <button
                        className="upload-btn"
                        onClick={handleUpload}
                        disabled={loading || !file}
                    >
                        {loading ? '⏳ Uploading & Indexing...' : '📤 Upload to Knowledge Base'}
                    </button>
                </div>

                {uploadedDocs.length > 0 && (
                    <div className="docs-list">
                        <h3>📋 Indexed Documents</h3>
                        <ul>
                            {uploadedDocs.map((doc, idx) => (
                                <li key={idx}>
                                    <span className="doc-icon">📄</span>
                                    <span className="doc-name">{doc.source}</span>
                                    <span className="doc-id">{doc.doc_id}</span>
                                </li>
                            ))}
                        </ul>
                    </div>
                )}
            </div>
        </div>
    );
}
