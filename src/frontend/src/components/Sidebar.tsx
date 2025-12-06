import React from 'react';
import { Zap, UploadCloud } from 'lucide-react';

interface SidebarProps {
    onAddDoc?: (file: File) => void;
    uploadedDocs?: string[];
}

const Sidebar: React.FC<SidebarProps> = ({ onAddDoc, uploadedDocs = [] }) => {
    const fileInputRef = React.useRef<HTMLInputElement>(null);

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0] && onAddDoc) {
            onAddDoc(e.target.files[0]);
        }
    };

    return (
        <div className="w-64 bg-slate-950 border-r border-slate-800 flex flex-col hidden md:flex h-screen">
            <div className="p-4 border-b border-slate-800 flex items-center gap-2">
                <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
                    <Zap className="text-white w-5 h-5" />
                </div>
                <h1 className="font-bold text-xl tracking-tight text-white">LoggiTeck</h1>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-6">
                {/* History */}
                <div>
                    <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3">Recent Incidents</h3>
                    <div className="space-y-2">
                        <p className="text-xs text-slate-600 italic">No recent incidents.</p>
                    </div>
                </div>

                {/* RAG Status */}
                <div>
                    <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3">Knowledge Base (RAG)</h3>
                    <div className="space-y-2">
                        {uploadedDocs.length > 0 ? (
                            uploadedDocs.map((doc, idx) => (
                                <div key={idx} className="flex items-center gap-2 text-sm text-green-400">
                                    <div className="w-4 h-4 rounded-full bg-green-500/20 flex items-center justify-center">
                                        <div className="w-2 h-2 rounded-full bg-green-500"></div>
                                    </div>
                                    <span className="truncate">{doc}</span>
                                </div>
                            ))
                        ) : (
                            <p className="text-xs text-slate-600 italic">No documents loaded.</p>
                        )}

                        <input
                            type="file"
                            ref={fileInputRef}
                            className="hidden"
                            accept=".pdf,.txt,.md"
                            onChange={handleFileChange}
                        />
                        <button
                            className="flex items-center gap-2 text-sm text-slate-400 hover:text-white mt-2 w-full hover:bg-slate-800/50 p-2 rounded transition"
                            onClick={() => fileInputRef.current?.click()}
                        >
                            <UploadCloud className="w-4 h-4" />
                            <span>Add Documentation</span>
                        </button>
                    </div>
                </div>
            </div>

            <div className="p-4 border-t border-slate-800">
                <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded-full bg-indigo-500 flex items-center justify-center text-xs font-bold text-white">PK</div>
                    <div className="text-sm">
                        <div className="font-medium text-white">Puneeth K.</div>
                        <div className="text-xs text-slate-400">Platform Lead</div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Sidebar;
