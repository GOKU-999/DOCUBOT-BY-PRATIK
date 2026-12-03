CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp {
    background: linear-gradient(145deg, #eef4ff 0%, #f8fafc 55%, #ecfeff 100%);
}

[data-testid="stSidebar"] {
    background: rgba(255, 255, 255, 0.94);
    border-right: 1px solid #e2e8f0;
}

[data-testid="stChatInput"] {
    border-radius: 14px;
}

[data-testid="stChatMessage"] {
    background: rgba(255, 255, 255, 0.82);
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    margin-bottom: 8px;
}

button[kind="primary"] {
    background: #2563eb;
    border: none;
    border-radius: 10px;
}

button[kind="primary"]:hover { background: #1d4ed8; }
</style>
"""
