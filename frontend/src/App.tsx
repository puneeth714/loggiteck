import { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import ContextPanel from './components/ContextPanel';
import ChatInterface from './components/ChatInterface';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);

  // Context State
  const [activeAgents, setActiveAgents] = useState<string[]>([]);
  const [logsScanned, setLogsScanned] = useState(0);
  const [errorsFound, setErrorsFound] = useState(0);

  const handleSendMessage = async (text: string) => {
    // Add user message immediately
    const userMsg: Message = {
      role: 'user',
      content: text,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };
    setMessages(prev => [...prev, userMsg]);
    setIsProcessing(true);

    try {
      if (!sessionId) {
        // Start new investigation
        const formData = new FormData();
        formData.append('description', text);

        const response = await fetch('http://localhost:8000/api/start', {
          method: 'POST',
          body: formData,
        });

        const data = await response.json();
        setSessionId(data.session_id);

        // Check if RAG was consulted FIRST (so it appears before the response)
        if (data.triage_result) {
          // Check if RAG was used
          if (data.triage_result.rag_context) {
            setMessages(prev => [...prev, {
              role: 'assistant',
              content: `📚 **Consulted Knowledge Base:**\nFound relevant info in documentation. Using this context to guide the investigation.`,
              timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            }]);
          }
        }

        // Add agent responses AFTER showing RAG consultation
        if (data.messages) {
          const agentMsgs = data.messages.map((m: any) => ({
            role: 'assistant',
            content: m.content,
            timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
          }));
          setMessages(prev => [...prev, ...agentMsgs]);
        }

      } else {
        // Continue conversation
        const response = await fetch(`http://localhost:8000/api/${sessionId}/chat`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ message: text }),
        });

        const data = await response.json();

        if (data.messages) {
          // Append only new messages (filtering out what we already have to avoid dupes if backend returns full history)
          // For simplicity, we just take the last message if it's from assistant
          const lastMsg = data.messages[data.messages.length - 1];
          if (lastMsg.type !== 'human') { // LangChain uses 'human'/'ai', we map to 'user'/'assistant'
            setMessages(prev => [...prev, {
              role: 'assistant',
              content: lastMsg.content,
              timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            }]);
          }
        }
      }
    } catch (error) {
      console.error("Error:", error);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: "Error communicating with the agent. Please check the backend connection.",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleUpload = async (files: FileList) => {
    if (!sessionId) {
      alert("Please start an investigation first.");
      return;
    }

    setIsProcessing(true);

    // Add upload message
    const uploadMsg: Message = {
      role: 'user',
      content: `Uploaded ${files.length} files: ${Array.from(files).map(f => f.name).join(', ')}`,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };
    setMessages(prev => [...prev, uploadMsg]);

    try {
      // Upload each file
      for (let i = 0; i < files.length; i++) {
        const formData = new FormData();
        formData.append('file', files[i]);

        await fetch(`http://localhost:8000/api/${sessionId}/upload`, {
          method: 'POST',
          body: formData,
        });
      }

      // Trigger Analysis
      const response = await fetch(`http://localhost:8000/api/${sessionId}/analyze`, {
        method: 'POST'
      });

      const data = await response.json();

      // Add agent responses (Analysis results)
      if (data.messages) {
        const agentMsgs = data.messages.map((m: any) => ({
          role: 'assistant',
          content: m.content,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }));
        setMessages(prev => [...prev, ...agentMsgs]);
      }

      // Update context
      setLogsScanned(15000); // Mock
      setErrorsFound(3); // Mock
      setActiveAgents(['Platform', 'App', 'Correlation']);

    } catch (error) {
      console.error("Error uploading/analyzing:", error);
    } finally {
      setIsProcessing(false);
    }
  };

  // RAG State
  const [uploadedDocs, setUploadedDocs] = useState<string[]>([]);

  // Fetch uploaded docs on mount
  useEffect(() => {
    const fetchDocs = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/rag/documents');
        if (response.ok) {
          const data = await response.json();
          setUploadedDocs(data.documents || []);
        }
      } catch (error) {
        console.error("Error fetching documents:", error);
      }
    };
    fetchDocs();
  }, []);

  const handleAddDoc = async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/api/rag/ingest', {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        setUploadedDocs(prev => [...prev, data.filename]);
        // Optional: Add a system message confirming upload
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: `Successfully ingested ${data.filename} into Knowledge Base.`,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }]);
      }
    } catch (error) {
      console.error("Error uploading doc:", error);
    }
  };

  // Workflow State
  const [currentStep, setCurrentStep] = useState<'triage' | 'analysis' | 'correlation' | 'rca' | 'complete'>('triage');
  const [confidence, setConfidence] = useState<{ level: 'High' | 'Medium' | 'Low'; percentage: number }>({ level: 'Low', percentage: 0 });

  // Update step based on messages and agents
  useEffect(() => {
    if (activeAgents.includes('Correlation')) {
      setCurrentStep('correlation');
    } else if (activeAgents.includes('Platform') || activeAgents.includes('App')) {
      setCurrentStep('analysis');
    } else if (messages.length > 0) {
      // Check for RCA
      const lastMsg = messages[messages.length - 1];
      if (lastMsg.role === 'assistant' && lastMsg.content.includes('Root Cause Analysis')) {
        setCurrentStep('rca');
        setConfidence({ level: 'High', percentage: 95 }); // Mock for now
      } else if (lastMsg.role === 'assistant' && lastMsg.content.includes('Insufficient Evidence')) {
        setCurrentStep('analysis'); // Go back to analysis
        setConfidence({ level: 'Low', percentage: 20 });
      }
    }
  }, [activeAgents, messages]);

  return (
    <div className="flex h-screen bg-slate-900 text-slate-100 font-sans antialiased overflow-hidden">
      <Sidebar onAddDoc={handleAddDoc} uploadedDocs={uploadedDocs} />
      <ChatInterface
        messages={messages}
        onSendMessage={handleSendMessage}
        onUpload={handleUpload}
        isProcessing={isProcessing}
        currentStep={currentStep}
        confidence={confidence}
      />
      <ContextPanel
        activeAgents={activeAgents}
        logsScanned={logsScanned}
        errorsFound={errorsFound}
      />
    </div>
  );
}

export default App;
