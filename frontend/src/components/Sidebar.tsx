import './Sidebar.css';

interface SidebarProps {
    activeTab: string;
    onTabChange: (tab: string) => void;
}

export function Sidebar({ activeTab, onTabChange }: SidebarProps) {
    return (
        <div className="sidebar">
            <div className="sidebar-header">
                <div className="logo-icon">⚡</div>
                <h1>LoggiTeck</h1>
            </div>

            <nav className="sidebar-nav">
                <button
                    className={`nav-item ${activeTab === 'investigation' ? 'active' : ''}`}
                    onClick={() => onTabChange('investigation')}
                >
                    <span className="icon">🪄</span>
                    Active Investigation
                </button>
                <button
                    className={`nav-item ${activeTab === 'history' ? 'active' : ''}`}
                    onClick={() => onTabChange('history')}
                >
                    <span className="icon">📜</span>
                    History
                </button>
                <button
                    className={`nav-item ${activeTab === 'kb' ? 'active' : ''}`}
                    onClick={() => onTabChange('kb')}
                >
                    <span className="icon">📚</span>
                    Knowledge Base (RAG)
                </button>
                <button
                    className={`nav-item ${activeTab === 'config' ? 'active' : ''}`}
                    onClick={() => onTabChange('config')}
                >
                    <span className="icon">⚙️</span>
                    Agent Config
                </button>
            </nav>

            <div className="sidebar-footer">
                <div className="user-profile">
                    <div className="avatar">PK</div>
                    <div className="user-info">
                        <div className="name">Puneeth K.</div>
                        <div className="role">Platform Lead</div>
                    </div>
                </div>
            </div>
        </div>
    );
}
