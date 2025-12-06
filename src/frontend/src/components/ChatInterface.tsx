import React, { useState, useRef, useEffect } from 'react';
import { Bot, Copy, Upload, Plus, Send } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { ProgressStepper } from './ProgressStepper';
import { ConfidenceMeter } from './ConfidenceMeter';

interface Message {
    role: 'user' | 'assistant';
    content: string;
    type?: 'text' | 'command' | 'analysis' | 'verdict' | 'system_log';
    metadata?: any;
    timestamp: string;
}

interface ChatInterfaceProps {
    messages: Message[];
    onSendMessage: (text: string) => void;
    onUpload: (files: FileList) => void;
    isProcessing: boolean;
    currentStep: 'triage' | 'analysis' | 'correlation' | 'rca' | 'complete';
    confidence: { level: 'High' | 'Medium' | 'Low'; percentage: number };
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({ messages, onSendMessage, onUpload, isProcessing, currentStep, confidence }) => {
    const [input, setInput] = useState('');
    const messagesEndRef = useRef<HTMLDivElement>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleSend = () => {
        if (input.trim()) {
            onSendMessage(input);
            setInput('');
        }
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    return (
        <div className="flex-1 flex flex-col bg-slate-900 relative h-screen">

            {/* Chat Header */}
            <div className="border-b border-slate-800 bg-slate-900/50 backdrop-blur z-10 flex flex-col">
                <div className="h-16 flex items-center justify-between px-6">
                    <div>
                        <h2 className="font-semibold text-lg text-white">Incident Investigation #INC-NEW</h2>
                        <span className="flex items-center gap-1 text-xs text-green-500">
                            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
                            Agent System Online
                        </span>
                    </div>
                    {currentStep === 'rca' && (
                        <ConfidenceMeter level={confidence.level} percentage={confidence.percentage} />
                    )}
                </div>
                <ProgressStepper currentStep={currentStep} />
            </div>

            {/* Chat Stream */}
            <div className="flex-1 overflow-y-auto p-6 space-y-8 scrollbar-hide" id="chat-container">

                {messages.filter(m => m.type !== 'system_log').map((msg, idx) => (
                    <div key={idx} className={`flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'} gap-2`}>

                        {msg.role === 'user' ? (
                            // User Message
                            <div className="bg-indigo-600 text-white px-5 py-3 rounded-2xl rounded-tr-none max-w-2xl shadow-lg">
                                <p>{msg.content}</p>
                            </div>
                        ) : (
                            // Agent Message
                            <div className="flex gap-4 max-w-4xl w-full">
                                <div className="w-10 h-10 rounded-full bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center shrink-0 shadow-lg">
                                    <Bot className="text-white w-6 h-6" />
                                </div>
                                <div className="space-y-4 w-full">

                                    {/* Thinking Process (Optional - can be conditional) */}
                                    {/* <div className="glass-panel rounded-xl p-3 text-sm text-slate-300 border-l-4 border-yellow-500">
                    <div className="flex items-center gap-2 mb-1 text-yellow-500 font-semibold uppercase text-xs tracking-wider">
                      <BrainCircuit className="w-4 h-4" /> Thinking Process
                    </div>
                    <p>Processing request...</p>
                  </div> */}

                                    {/* Main Response */}
                                    <div className="text-slate-200 space-y-2">
                                        {(() => {
                                            try {
                                                // Check if content is JSON
                                                const cleanContent = msg.content.replace(/```json\n|\n```/g, '').trim();
                                                if (cleanContent.startsWith('{') && cleanContent.endsWith('}')) {
                                                    const data = JSON.parse(cleanContent);
                                                    return (
                                                        <div className="space-y-4">
                                                            {data.explanation && (
                                                                <div className="prose prose-invert max-w-none">
                                                                    <ReactMarkdown>
                                                                        {data.explanation}
                                                                    </ReactMarkdown>
                                                                </div>
                                                            )}

                                                            {data.commands && data.commands.length > 0 && (
                                                                <div className="bg-slate-950 rounded-lg border border-slate-800 overflow-hidden">
                                                                    <div className="bg-slate-800 px-4 py-2 flex justify-between items-center text-xs text-slate-400">
                                                                        <span>Suggested Commands ({data.component})</span>
                                                                        <button
                                                                            className="hover:text-white flex items-center gap-1"
                                                                            onClick={() => navigator.clipboard.writeText(data.commands.join('\n'))}
                                                                        >
                                                                            <Copy className="w-3 h-3" /> Copy
                                                                        </button>
                                                                    </div>
                                                                    <pre className="p-4 text-green-400 font-mono text-sm overflow-x-auto">
                                                                        <code>{data.commands.join('\n')}</code>
                                                                    </pre>
                                                                </div>
                                                            )}
                                                        </div>
                                                    );
                                                }
                                                // Otherwise render as markdown
                                                return (
                                                    <div className="prose prose-invert max-w-none prose-headings:text-slate-100 prose-p:text-slate-200 prose-strong:text-slate-100 prose-code:text-green-400 prose-code:bg-slate-800 prose-code:px-1 prose-code:py-0.5 prose-code:rounded">
                                                        <ReactMarkdown>
                                                            {msg.content}
                                                        </ReactMarkdown>
                                                    </div>
                                                );
                                            } catch (e) {
                                                // Fallback to markdown
                                                return (
                                                    <div className="prose prose-invert max-w-none prose-headings:text-slate-100 prose-p:text-slate-200 prose-strong:text-slate-100 prose-code:text-green-400 prose-code:bg-slate-800 prose-code:px-1 prose-code:py-0.5 prose-code:rounded">
                                                        <ReactMarkdown>
                                                            {msg.content}
                                                        </ReactMarkdown>
                                                    </div>
                                                );
                                            }
                                        })()}
                                    </div>

                                    {/* Upload Widget (If requesting logs) */}
                                    {msg.content.includes("upload") && (
                                        <div
                                            className="border-2 border-dashed border-slate-700 bg-slate-800/30 rounded-xl p-6 text-center hover:border-indigo-500 transition cursor-pointer group"
                                            onClick={() => fileInputRef.current?.click()}
                                        >
                                            <div className="w-12 h-12 bg-slate-800 rounded-full flex items-center justify-center mx-auto mb-3 group-hover:bg-indigo-600 transition">
                                                <Upload className="text-slate-400 group-hover:text-white w-6 h-6" />
                                            </div>
                                            <p className="text-sm font-medium text-slate-300">Click to Upload Logs</p>
                                            <p className="text-xs text-slate-500 mt-1">Drag and drop or click to browse</p>
                                        </div>
                                    )}

                                </div>
                            </div>
                        )}
                        <span className="text-xs text-slate-500">{msg.timestamp}</span>
                    </div>
                ))}

                <div ref={messagesEndRef} />
            </div>

            {/* Input Area */}
            <div className="p-6 pt-2 bg-slate-900 z-10">
                <div className="bg-slate-800 border border-slate-700 rounded-xl flex items-end p-2 shadow-lg focus-within:border-indigo-500 transition">
                    <button
                        className="p-2 text-slate-400 hover:text-white rounded-lg hover:bg-slate-700 transition"
                        onClick={() => fileInputRef.current?.click()}
                    >
                        <Plus className="w-5 h-5" />
                    </button>
                    <textarea
                        className="bg-transparent border-0 flex-1 min-h-[50px] max-h-32 text-slate-200 p-2 focus:ring-0 resize-none placeholder-slate-500 scrollbar-hide focus:outline-none"
                        placeholder="Type a message or paste log snippets..."
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={handleKeyDown}
                    ></textarea>
                    <button
                        className="p-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-500 transition shadow-lg disabled:opacity-50"
                        onClick={handleSend}
                        disabled={!input.trim() || isProcessing}
                    >
                        <Send className="w-5 h-5" />
                    </button>
                </div>
                <div className="text-center mt-2">
                    <p className="text-xs text-slate-600">LoggiTeck AI Agent v2.1 • Internal Use Only</p>
                </div>
            </div>
            {/* Hidden File Input */}
            <input
                type="file"
                multiple
                className="hidden"
                ref={fileInputRef}
                onChange={(e) => e.target.files && onUpload(e.target.files)}
            />
        </div>
    );
};

export default ChatInterface;
