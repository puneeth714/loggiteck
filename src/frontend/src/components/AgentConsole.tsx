import { useEffect, useRef } from 'react';
import './AgentConsole.css';

interface Message {
    role: 'user' | 'assistant';
    content: string;
}

interface AgentConsoleProps {
    messages: Message[];
    loading: boolean;
}

export function AgentConsole({ messages, loading }: AgentConsoleProps) {
    const messagesEndRef = useRef<HTMLDivElement>(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, loading]);

    return (
        <div className="agent-console">
            <div className="console-header">
                <div className="window-controls">
                    <span className="control red"></span>
                    <span className="control yellow"></span>
                    <span className="control green"></span>
                </div>
                <div className="console-title">agent_orchestrator.py --env=prod</div>
                <div className="console-status">{loading ? 'RUNNING...' : 'WAITING FOR INPUT...'}</div>
            </div>

            <div className="console-body">
                <div className="console-output">
                    <div className="log-line system">
                        <span className="timestamp">[SYSTEM]</span> Initialized LoggiTeck Agent v2.0
                    </div>

                    {messages.map((msg, idx) => (
                        <div key={idx} className={`log-line ${msg.role}`}>
                            <span className="timestamp">[{msg.role.toUpperCase()}]</span>
                            <span className="content">{msg.content}</span>
                        </div>
                    ))}

                    {loading && (
                        <div className="log-line system loading">
                            <span className="timestamp">[SYSTEM]</span> Processing...
                            <span className="cursor">_</span>
                        </div>
                    )}

                    <div ref={messagesEndRef} />
                </div>
            </div>
        </div>
    );
}
