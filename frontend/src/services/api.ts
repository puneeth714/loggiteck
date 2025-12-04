const API_BASE_URL = 'http://localhost:8000';

export interface InvestigationResponse {
    session_id: string;
    messages: any[];
    triage_result?: any;
    next_step: string;
    requested_logs?: string[];
}

export const api = {
    uploadLog: async (file: File) => {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/upload/logs`, {
            method: 'POST',
            body: formData,
        });

        return response.json();
    },

    uploadDoc: async (file: File) => {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/upload/docs`, {
            method: 'POST',
            body: formData,
        });

        return response.json();
    },

    listDocs: async () => {
        const response = await fetch(`${API_BASE_URL}/docs/list`);
        return response.json();
    },

    analyzeLogs: async (platformLogPath: string, appLogPath: string) => {
        const response = await fetch(`${API_BASE_URL}/api/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                platform_log_path: platformLogPath,
                app_log_path: appLogPath,
            }),
        });

        return response.json();
    },

    ingestDocument: async (file: File) => {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/api/ingest`, {
            method: 'POST',
            body: formData,
        });

        return response.json();
    },

    queryKnowledgeBase: async (query: string) => {
        const response = await fetch(`${API_BASE_URL}/api/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ query }),
        });

        return response.json();
    },

    async startInvestigation(description: string, files?: File[]): Promise<InvestigationResponse> {
        const formData = new FormData();
        formData.append('description', description);
        if (files) {
            files.forEach(file => {
                formData.append('files', file);
            });
        }

        const response = await fetch(`${API_BASE_URL}/api/start`, {
            method: 'POST',
            body: formData,
        });
        if (!response.ok) throw new Error('Failed to start investigation');
        return response.json();
    },

    uploadInvestigationLog: async (sessionId: string, file: File) => {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/api/${sessionId}/upload`, {
            method: 'POST',
            body: formData,
        });
        return response.json();
    },

    triggerAnalysis: async (sessionId: string) => {
        const response = await fetch(`${API_BASE_URL}/api/${sessionId}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
        });
        return response.json();
    },
};
