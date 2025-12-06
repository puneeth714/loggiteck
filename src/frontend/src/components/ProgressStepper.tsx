import React from 'react';
import { CheckCircle, Circle, Loader2 } from 'lucide-react';

interface ProgressStepperProps {
    currentStep: 'triage' | 'analysis' | 'correlation' | 'rca' | 'complete';
}

const steps = [
    { id: 'triage', label: 'Triage' },
    { id: 'analysis', label: 'Analysis' },
    { id: 'correlation', label: 'Correlation' },
    { id: 'rca', label: 'RCA' },
];

export const ProgressStepper: React.FC<ProgressStepperProps> = ({ currentStep }) => {
    const getStepStatus = (stepId: string) => {
        const stepOrder = ['triage', 'analysis', 'correlation', 'rca', 'complete'];
        const currentIndex = stepOrder.indexOf(currentStep);
        const stepIndex = stepOrder.indexOf(stepId);

        if (stepIndex < currentIndex) return 'completed';
        if (stepIndex === currentIndex) return 'active';
        return 'pending';
    };

    return (
        <div className="w-full py-4 px-6 bg-gray-900/50 border-b border-gray-800">
            <div className="flex items-center justify-between max-w-3xl mx-auto">
                {steps.map((step, index) => {
                    const status = getStepStatus(step.id);
                    return (
                        <div key={step.id} className="flex items-center flex-1 last:flex-none">
                            <div className="flex items-center relative">
                                <div className={`
                  flex items-center justify-center w-8 h-8 rounded-full border-2 
                  ${status === 'completed' ? 'bg-green-500/20 border-green-500 text-green-500' :
                                        status === 'active' ? 'bg-blue-500/20 border-blue-500 text-blue-500 animate-pulse' :
                                            'bg-gray-800 border-gray-700 text-gray-500'}
                `}>
                                    {status === 'completed' ? <CheckCircle size={16} /> :
                                        status === 'active' ? <Loader2 size={16} className="animate-spin" /> :
                                            <Circle size={16} />}
                                </div>
                                <span className={`ml-3 text-sm font-medium ${status === 'active' ? 'text-blue-400' :
                                        status === 'completed' ? 'text-green-400' : 'text-gray-500'
                                    }`}>
                                    {step.label}
                                </span>
                            </div>
                            {index < steps.length - 1 && (
                                <div className={`flex-1 h-0.5 mx-4 ${status === 'completed' ? 'bg-green-500/30' : 'bg-gray-800'
                                    }`} />
                            )}
                        </div>
                    );
                })}
            </div>
        </div>
    );
};
