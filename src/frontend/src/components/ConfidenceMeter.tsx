import React from 'react';
import { ShieldCheck, ShieldAlert, ShieldQuestion } from 'lucide-react';

interface ConfidenceMeterProps {
    level: 'High' | 'Medium' | 'Low';
    percentage: number;
}

export const ConfidenceMeter: React.FC<ConfidenceMeterProps> = ({ level, percentage }) => {
    const getColor = () => {
        switch (level) {
            case 'High': return 'text-green-400 border-green-500/30 bg-green-500/10';
            case 'Medium': return 'text-yellow-400 border-yellow-500/30 bg-yellow-500/10';
            case 'Low': return 'text-red-400 border-red-500/30 bg-red-500/10';
        }
    };

    const getIcon = () => {
        switch (level) {
            case 'High': return <ShieldCheck size={18} />;
            case 'Medium': return <ShieldAlert size={18} />;
            case 'Low': return <ShieldQuestion size={18} />;
        }
    };

    return (
        <div className={`flex items-center gap-3 px-4 py-2 rounded-lg border ${getColor()}`}>
            {getIcon()}
            <div className="flex flex-col">
                <span className="text-xs uppercase tracking-wider opacity-80">Confidence</span>
                <span className="text-sm font-bold">{level} ({percentage}%)</span>
            </div>
            <div className="ml-auto w-24 h-2 bg-gray-700 rounded-full overflow-hidden">
                <div
                    className={`h-full transition-all duration-500 ${level === 'High' ? 'bg-green-500' :
                            level === 'Medium' ? 'bg-yellow-500' : 'bg-red-500'
                        }`}
                    style={{ width: `${percentage}%` }}
                />
            </div>
        </div>
    );
};
