import { useState } from 'react';
import { api } from '../services/api';
import './ChatInterface.css';

interface Message {
    role: 'user' | 'assistant';
    content: string;
}

export function ChatInterface() {
    const [messages, setMessages] = useState<Message[]>([]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const [docFile, setDocFile] = useState<File | null>(null);
    const [uploading, setUploading] = useState(false);

    const handleSend = async () => {
        if (!input.trim()) return;

        const userMessage: Message = { role: 'user', content: input };
        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setLoading(true);

        try {
            const response = await api.queryKnowledgeBase(input);
            const assistantMessage: Message = { role: 'assistant', content: response.answer };
            setMessages(prev => [...prev, assistantMessage]);
        } catch (err) {
            const errorMessage: Message = {
                role: 'assistant',
                content: 'Sorry, I encountered an error. Please try again.'
            };
            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setLoading(false);
        }
    };

    const handleDocUpload = async () => {
        if (!docFile) return;

        setUploading(true);
        try {
            await api.ingestDocument(docFile);
            const successMessage: Message = {
                role: 'assistant',
                content: `✅ Document "${docFile.name}" has been ingested into the knowledge base!`
            };
            setMessages(prev => [...prev, successMessage]);
            setDocFile(null);
        } catch (err) {
            const errorMessage: Message = {
                role: 'assistant',
                content: '❌ Failed to ingest document. Please try again.'
            };
            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="chat-interface fade-in">
            <div className="chat-header">
                <h2>💬 Knowledge Base Chat</h2>
                <p>Ask questions about your technical documentation</p>
            </div>

            <div className="doc-upload-section">
                <label className="doc-upload-label">
                    <input
                        type="file"
                        accept=".pdf,.txt"
                        onChange={(e) => setDocFile(e.target.files?.[0] || null)}
                    />
                    📄 {docFile ? docFile.name : 'Upload Documentation'}
                </label>
                {docFile && (
                    <button
                        className="upload-doc-btn"
                        onClick={handleDocUpload}
                        disabled={uploading}
                    >
                        {uploading ? 'Uploading...' : 'Add to KB'}
                    </button>
                )}
            </div>

            <div className="chat-messages">
                {messages.length === 0 ? (
                    <div className="empty-state">
                        <div className="empty-icon">🤖</div>
                        <h3>Ask me anything!</h3>
                        <p>I can help you find information from your ingested documentation.</p>
                    </div>
                ) : (
                    messages.map((msg, idx) => (
                        <div key={idx} className={`message ${msg.role}`}>
                            <div className="message-avatar">
                                {msg.role === 'user' ? '👤' : '🤖'}
                            </div>
                            <div className="message-content">
                                {msg.content}
                            </div>
                        </div>
                    ))
                )}
                {loading && (
                    <div className="message assistant loading">
                        <div className="message-avatar">🤖</div>
                        <div className="message-content">
                            <div className="typing-indicator">
                                <span></span>
                                <span></span>
                                <span></span>
                            </div>
                        </div>
                    </div>
                )}
            </div>

            <div className="chat-input-container">
                <input
                    type="text"
                    className="chat-input"
                    placeholder="Ask a question..."
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && handleSend()}
                    disabled={loading}
                />
                <button
                    className="send-btn"
                    onClick={handleSend}
                    disabled={loading || !input.trim()}
                >
                    {loading ? '⏳' : '📤'}
                </button>
            </div>
        </div>
    );
}
