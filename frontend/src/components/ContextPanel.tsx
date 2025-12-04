import React from 'react';
import { BarChart2 } from 'lucide-react';

interface ContextPanelProps {
    activeAgents?: string[];
    timeWindow?: string;
    logsScanned?: number;
    errorsFound?: number;
}

const ContextPanel: React.FC<ContextPanelProps> = ({
    activeAgents = [],
    timeWindow = "Waiting for input...",
    logsScanned = 0,
    errorsFound = 0
}) => {
    return (
        <div className="w-80 bg-slate-950 border-l border-slate-800 hidden xl:flex flex-col p-6 space-y-8 h-screen">

            {/* Context: Active Agents */}
            <div>
                <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-4">Active Agents</h3>
                <div className="space-y-3">
                    {activeAgents.length > 0 ? (
                        activeAgents.map((agent, idx) => (
                            <div key={idx} className="bg-slate-900 border border-slate-800 p-3 rounded-lg flex items-center gap-3">
                                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                                <div>
                                    <div className="text-sm font-medium text-slate-200">{agent}</div>
                                    <div className="text-xs text-slate-500">Active</div>
                                </div>
                            </div>
                        ))
                    ) : (
                        <p className="text-xs text-slate-600 italic">No agents active.</p>
                    )}
                </div>
            </div>

            {/* Context: Loaded Data */}
            <div>
                <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-4">Current Data Context</h3>
                <div className="space-y-2">
                    <div className="flex items-center justify-between text-sm text-slate-400 border-b border-slate-800 pb-2">
                        <span>Time Window</span>
                        <span className="text-white">{timeWindow}</span>
                    </div>
                    <div className="flex items-center justify-between text-sm text-slate-400 border-b border-slate-800 pb-2">
                        <span>Log Lines Scanned</span>
                        <span className="text-white">{logsScanned.toLocaleString()}</span>
                    </div>
                    <div className="flex items-center justify-between text-sm text-slate-400 pb-2">
                        <span>Errors Found</span>
                        <span className="text-red-400">{errorsFound} Critical</span>
                    </div>
                </div>
            </div>

            {/* Visualizer Placeholder */}
            <div className="flex-1 bg-slate-900 border border-slate-800 rounded-xl p-4 flex flex-col items-center justify-center text-center opacity-50">
                <BarChart2 className="w-8 h-8 text-slate-600 mb-2" />
                <span className="text-xs text-slate-500">Timeline Visualizer<br />(Waiting for Data)</span>
            </div>

        </div>
    );
};

export default ContextPanel;
