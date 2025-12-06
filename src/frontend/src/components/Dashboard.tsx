import './Dashboard.css';

interface DashboardProps {
    analysisData: any;
}

export function Dashboard({ analysisData }: DashboardProps) {
    if (!analysisData) {
        return null;
    }

    return (
        <div className="dashboard fade-in">
            <h2>🔍 Root Cause Analysis Report</h2>

            <div className="analysis-grid">
                <div className="analysis-section platform-section">
                    <div className="section-header">
                        <h3>🖥️ Platform Analysis</h3>
                    </div>
                    <div className="analysis-content">
                        <pre>{analysisData.platform_analysis}</pre>
                    </div>
                </div>

                <div className="analysis-section app-section">
                    <div className="section-header">
                        <h3>📱 Application Analysis</h3>
                    </div>
                    <div className="analysis-content">
                        <pre>{analysisData.app_analysis}</pre>
                    </div>
                </div>
            </div>

            <div className="rca-report">
                <div className="rca-header">
                    <h3>⚡ Correlation & Root Cause</h3>
                </div>
                <div className="rca-content">
                    <pre>{analysisData.rca_report}</pre>
                </div>
            </div>
        </div>
    );
}
