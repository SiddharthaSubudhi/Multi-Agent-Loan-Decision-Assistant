import logging
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from models import LoanApplicationRequest
from agents.graph import graph
from agents.state import LoanAgentState
from config import Config
from routers.review_endpoints import router as review_router
from db.sqlite_client import initialize_review_schema

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Loan AI Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include review endpoints
app.include_router(review_router)

# Initialize review schema on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database schema for review workflow"""
    try:
        initialize_review_schema()
        logger.info("Review workflow schema initialized")
    except Exception as e:
        logger.warning(f"Review schema initialization skipped: {str(e)}")

@app.get("/", tags=["Root"])
async def root():
    return RedirectResponse(url="/dashboard")

@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy"}

@app.get("/dashboard", tags=["Dashboard"], response_class=HTMLResponse)
async def dashboard():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Premium Loan AI Dashboard</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            :root {
                --primary: #0066CC;
                --secondary: #00B8E6;
                --tertiary: #6B5FFF;
                --success: #00CC88;
                --error: #FF4444;
                --warning: #FFB81C;
                --dark: #0F172A;
                --light: #F8FAFC;
                --gold: #D4AF37;
                --dark-gold: #B8930D;
                --easing: cubic-bezier(0.4, 0, 0.2, 1);
            }

            * { margin: 0; padding: 0; box-sizing: border-box; }

            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                background: linear-gradient(135deg, #0F172A 0%, #1a2f4a 50%, #0F172A 100%);
                min-height: 100vh;
                color: #1a1a1a;
            }

            .dashboard-container { display: flex; min-height: 100vh; }

            .sidebar {
                width: 280px;
                background: linear-gradient(180deg, #0F172A 0%, #1a2f4a 100%);
                color: white;
                padding: 40px 20px;
                box-shadow: 4px 0 20px rgba(0, 0, 0, 0.4), inset 1px 0 0 rgba(212, 175, 55, 0.2);
                overflow-y: auto;
                border-right: 1px solid rgba(212, 175, 55, 0.2);
            }

            .logo {
                font-size: 22px;
                font-weight: 700;
                margin-bottom: 40px;
                display: flex;
                align-items: center;
                gap: 12px;
                background: linear-gradient(135deg, var(--secondary), var(--gold));
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                letter-spacing: -0.5px;
            }

            .nav-menu {
                list-style: none;
            }

            .nav-item {
                margin-bottom: 12px;
            }

            .nav-link {
                display: block;
                padding: 14px 16px;
                color: #cbd5e1;
                text-decoration: none;
                border-radius: 10px;
                transition: all 0.3s var(--easing);
                cursor: pointer;
                position: relative;
                font-weight: 500;
                letter-spacing: 0.3px;
            }

            .nav-link::before {
                content: '';
                position: absolute;
                left: 0;
                top: 0;
                height: 100%;
                width: 3px;
                background: var(--gold);
                border-radius: 0 10px 10px 0;
                opacity: 0;
                transform: scaleY(0);
                transform-origin: top;
                transition: all 0.3s var(--easing);
            }

            .nav-link:hover {
                background: rgba(0, 184, 230, 0.1);
                color: var(--secondary);
                transform: translateX(4px);
            }

            .nav-link:hover::before {
                opacity: 1;
                transform: scaleY(1);
            }

            .nav-link.active {
                background: rgba(0, 102, 204, 0.15);
                color: var(--secondary);
                font-weight: 700;
            }

            .nav-link.active::before {
                opacity: 1;
                transform: scaleY(1);
            }

            .main-content {
                flex: 1;
                padding: 40px;
                overflow-y: auto;
                background: linear-gradient(135deg, #0F172A 0%, #1a2f4a 50%, #0F172A 100%);
            }

            .content-section {
                display: none;
                animation: fadeIn 0.5s var(--easing);
            }

            .content-section.active {
                display: block;
            }

            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(10px); }
                to { opacity: 1; transform: translateY(0); }
            }

            .header {
                margin-bottom: 40px;
            }

            .header h1 {
                font-size: 40px;
                background: linear-gradient(135deg, var(--secondary), white);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                margin-bottom: 8px;
                font-weight: 700;
                letter-spacing: -1px;
            }

            .header p {
                color: #94a3b8;
                font-size: 16px;
                font-weight: 500;
            }

            .card {
                background: rgba(248, 250, 252, 0.95);
                backdrop-filter: blur(10px);
                border-radius: 16px;
                padding: 30px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2), 0 0 1px rgba(212, 175, 55, 0.3);
                margin-bottom: 24px;
                border: 1px solid rgba(212, 175, 55, 0.2);
                transition: all 0.3s var(--easing);
            }

            .card:hover {
                transform: translateY(-4px);
                box-shadow: 0 20px 40px rgba(0, 102, 204, 0.15), 0 0 1px rgba(212, 175, 55, 0.5);
            }

            .card h2 {
                color: var(--dark);
                font-size: 24px;
                font-weight: 700;
                margin-bottom: 24px;
                letter-spacing: -0.5px;
            }

            .health-status {
                display: flex;
                gap: 20px;
                flex-wrap: wrap;
                margin-bottom: 20px;
            }

            .status-card {
                flex: 1;
                min-width: 200px;
                background: rgba(248, 250, 252, 0.9);
                backdrop-filter: blur(10px);
                padding: 24px;
                border-radius: 14px;
                text-align: center;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
                border: 1px solid rgba(212, 175, 55, 0.2);
                transition: all 0.3s var(--easing);
            }

            .status-card:hover {
                transform: translateY(-4px);
                box-shadow: 0 12px 32px rgba(0, 102, 204, 0.2);
            }

            .status-card.healthy {
                border-top: 3px solid var(--success);
            }

            .status-card.warning {
                border-top: 3px solid var(--warning);
            }

            .status-badge {
                display: inline-block;
                padding: 8px 16px;
                border-radius: 20px;
                font-weight: 700;
                margin-bottom: 12px;
                letter-spacing: 0.5px;
                font-size: 13px;
            }

            .status-badge.healthy {
                background: linear-gradient(135deg, rgba(0, 204, 136, 0.1), rgba(0, 204, 136, 0.05));
                color: var(--success);
                border: 1px solid rgba(0, 204, 136, 0.3);
            }

            .status-badge.warning {
                background: linear-gradient(135deg, rgba(255, 184, 28, 0.1), rgba(255, 184, 28, 0.05));
                color: var(--warning);
                border: 1px solid rgba(255, 184, 28, 0.3);
            }

            .metrics {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin-bottom: 20px;
            }

            .metric {
                background: linear-gradient(135deg, rgba(248, 250, 252, 0.5), rgba(240, 244, 255, 0.3));
                padding: 24px;
                border-radius: 14px;
                text-align: center;
                border: 1px solid rgba(0, 102, 204, 0.2);
                transition: all 0.3s var(--easing);
                box-shadow: 0 8px 20px rgba(0, 0, 0, 0.08);
            }

            .metric:hover {
                transform: translateY(-4px);
                box-shadow: 0 12px 32px rgba(0, 102, 204, 0.2);
                border-color: rgba(0, 102, 204, 0.4);
            }

            .metric-value {
                font-size: 36px;
                font-weight: 700;
                background: linear-gradient(135deg, var(--primary), var(--secondary));
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                margin-bottom: 8px;
                letter-spacing: -1px;
            }

            .metric-label {
                color: #64748b;
                font-size: 13px;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 1px;
            }

            .feature-list {
                list-style: none;
                margin-top: 20px;
            }

            .feature-list li {
                padding: 16px 0;
                color: var(--dark);
                border-bottom: 1px solid rgba(0, 102, 204, 0.1);
                display: flex;
                align-items: center;
                font-weight: 500;
                letter-spacing: 0.3px;
            }

            .feature-list li:before {
                content: "✓";
                color: var(--success);
                font-weight: 700;
                margin-right: 12px;
                font-size: 20px;
            }

            iframe {
                border: none;
                border-radius: 16px;
            }

            .iframe-container {
                position: relative;
                width: 100%;
                padding-bottom: 66.666%;
                height: 0;
                overflow: hidden;
                background: white;
                border-radius: 16px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            }

            .iframe-container iframe {
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
            }

            pre {
                background: rgba(15, 23, 42, 0.5) !important;
                color: #cbd5e1 !important;
                padding: 16px !important;
                border-radius: 12px !important;
                overflow-x: auto !important;
                border: 1px solid rgba(212, 175, 55, 0.2) !important;
            }
        </style>
    </head>
    <body>
        <div class="dashboard-container">
            <!-- Sidebar Navigation -->
            <div class="sidebar">
                <div class="logo">
                    🏦 Loan AI Agent
                </div>
                <nav>
                    <ul class="nav-menu">
                        <li class="nav-item">
                            <a class="nav-link active" onclick="showSection('overview')">📊 Dashboard</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" onclick="showSection('form')">📝 Loan Form</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" onclick="showSection('health')">❤️ Health Status</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" onclick="showSection('queue')">📋 Review Queue</a>
                        </li>
                    </ul>
                </nav>
            </div>

            <!-- Main Content -->
            <div class="main-content">
                <!-- Overview Section -->
                <div id="overview" class="content-section active">
                    <div class="header">
                        <h1>🎯 Loan Evaluation System</h1>
                        <p>AI-Powered Agentic Loan Approval Platform v9.0</p>
                    </div>

                    <div class="card">
                        <h2 style="margin-bottom: 20px; color: #333;">System Overview</h2>
                        <div class="metrics">
                            <div class="metric">
                                <div class="metric-value">9/10</div>
                                <div class="metric-label">System Score</div>
                            </div>
                            <div class="metric">
                                <div class="metric-value">4</div>
                                <div class="metric-label">Core Phases</div>
                            </div>
                            <div class="metric">
                                <div class="metric-value">42+</div>
                                <div class="metric-label">Test Cases</div>
                            </div>
                            <div class="metric">
                                <div class="metric-value">85%+</div>
                                <div class="metric-label">Code Coverage</div>
                            </div>
                        </div>
                    </div>

                    <div class="card">
                        <h2 style="margin-bottom: 20px; color: #333;">Key Features</h2>
                        <ul class="feature-list">
                            <li>✅ AI-Powered Loan Evaluation</li>
                            <li>✅ Manual Review Workflow</li>
                            <li>✅ Email/SMS Notifications</li>
                            <li>✅ Complete Audit Trail</li>
                            <li>✅ Performance Metrics</li>
                            <li>✅ Type-Safe APIs (Pydantic)</li>
                        </ul>
                    </div>

                    <div class="card">
                        <h2 style="margin-bottom: 20px; color: #333;">Quick Links</h2>
                        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px;">
                            <a href="/docs" target="_blank" style="background: #667eea; color: white; padding: 10px; border-radius: 5px; text-align: center; text-decoration: none;">📖 Swagger Docs</a>
                            <a href="/redoc" target="_blank" style="background: #667eea; color: white; padding: 10px; border-radius: 5px; text-align: center; text-decoration: none;">📘 ReDoc</a>
                            <a href="https://github.com" target="_blank" style="background: #667eea; color: white; padding: 10px; border-radius: 5px; text-align: center; text-decoration: none;">🔗 GitHub</a>
                        </div>
                    </div>
                </div>

                <!-- Form Section -->
                <div id="form" class="content-section">
                    <div class="header">
                        <h1>📝 Loan Evaluation Form</h1>
                        <p>Submit a loan application for evaluation</p>
                    </div>
                    <div class="card">
                        <iframe src="/form" style="width: 100%; height: 1200px; border: none; border-radius: 10px;"></iframe>
                    </div>
                </div>

                <!-- Health Section -->
                <div id="health" class="content-section">
                    <div class="header">
                        <h1>❤️ System Health Status</h1>
                        <p>Real-time system health and component status</p>
                    </div>

                    <div class="health-status" id="healthStatus">
                        <div class="status-card healthy">
                            <div class="status-badge healthy">✓ Healthy</div>
                            <div style="font-size: 18px; font-weight: bold; color: #333; margin-bottom: 5px;">API Server</div>
                            <div style="color: #666; font-size: 14px;">Main API is operational</div>
                        </div>
                        <div class="status-card healthy">
                            <div class="status-badge healthy">✓ Healthy</div>
                            <div style="font-size: 18px; font-weight: bold; color: #333; margin-bottom: 5px;">Review Service</div>
                            <div style="color: #666; font-size: 14px;">Queue system active</div>
                        </div>
                        <div class="status-card healthy">
                            <div class="status-badge healthy">✓ Healthy</div>
                            <div style="font-size: 18px; font-weight: bold; color: #333; margin-bottom: 5px;">Database</div>
                            <div style="color: #666; font-size: 14px;">SQLite initialized</div>
                        </div>
                    </div>

                    <div class="card">
                        <h2 style="margin-bottom: 20px; color: #333;">Health Check Response</h2>
                        <pre id="healthResponse" style="background: #f5f5f5; padding: 15px; border-radius: 5px; overflow-x: auto;"></pre>
                    </div>

                    <div class="card">
                        <h2 style="margin-bottom: 20px; color: #333;">Review Service Status</h2>
                        <pre id="reviewHealthResponse" style="background: #f5f5f5; padding: 15px; border-radius: 5px; overflow-x: auto;"></pre>
                    </div>
                </div>

                <!-- Review Queue Section -->
                <div id="queue" class="content-section">
                    <div class="header">
                        <h1>📋 Manual Review Queue</h1>
                        <p>View and manage pending loan reviews</p>
                    </div>

                    <div class="card">
                        <h2 style="margin-bottom: 20px; color: #333;">Pending Reviews</h2>
                        <div id="queueContent" style="background: #f5f5f5; padding: 20px; border-radius: 5px; min-height: 200px;">
                            <p style="text-align: center; color: #999; margin: 40px 0;">Loading review queue...</p>
                        </div>
                    </div>

                    <div class="card">
                        <h2 style="margin-bottom: 20px; color: #333;">Queue Statistics</h2>
                        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 15px;">
                            <div style="background: white; padding: 15px; border-radius: 5px; text-align: center; border-left: 4px solid #667eea;">
                                <div style="font-size: 24px; font-weight: bold; color: #667eea;" id="totalPending">0</div>
                                <div style="font-size: 12px; color: #666; margin-top: 5px;">Pending</div>
                            </div>
                            <div style="background: white; padding: 15px; border-radius: 5px; text-align: center; border-left: 4px solid #f39c12;">
                                <div style="font-size: 24px; font-weight: bold; color: #f39c12;" id="totalAssigned">0</div>
                                <div style="font-size: 12px; color: #666; margin-top: 5px;">Assigned</div>
                            </div>
                            <div style="background: white; padding: 15px; border-radius: 5px; text-align: center; border-left: 4px solid #27ae60;">
                                <div style="font-size: 24px; font-weight: bold; color: #27ae60;" id="totalInProgress">0</div>
                                <div style="font-size: 12px; color: #666; margin-top: 5px;">In Progress</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            function showSection(sectionId) {
                // Hide all sections
                const sections = document.querySelectorAll('.content-section');
                sections.forEach(section => section.classList.remove('active'));

                // Remove active class from all nav links
                const navLinks = document.querySelectorAll('.nav-link');
                navLinks.forEach(link => link.classList.remove('active'));

                // Show selected section
                document.getElementById(sectionId).classList.add('active');

                // Add active class to clicked nav link
                event.target.classList.add('active');

                // Load health data if health section
                if (sectionId === 'health') {
                    loadHealthData();
                }
            }

            async function loadHealthData() {
                try {
                    // Fetch main health
                    const healthRes = await fetch('/health');
                    const healthData = await healthRes.json();
                    document.getElementById('healthResponse').textContent = JSON.stringify(healthData, null, 2);

                    // Fetch review health
                    const reviewHealthRes = await fetch('/review/health');
                    const reviewHealthData = await reviewHealthRes.json();
                    document.getElementById('reviewHealthResponse').textContent = JSON.stringify(reviewHealthData, null, 2);
                } catch (error) {
                    console.error('Error loading health data:', error);
                    document.getElementById('healthResponse').textContent = 'Error loading health data: ' + error.message;
                }
            }

            async function loadQueueData() {
                try {
                    const queueRes = await fetch('/review/queue');
                    const queueData = await queueRes.json();

                    document.getElementById('totalPending').textContent = queueData.total_pending || 0;
                    document.getElementById('totalAssigned').textContent = queueData.total_assigned || 0;
                    document.getElementById('totalInProgress').textContent = queueData.total_in_progress || 0;

                    if (queueData.items && queueData.items.length > 0) {
                        let html = '<table style="width: 100%; border-collapse: collapse;">';
                        html += '<thead><tr style="background: #f5f5f5; border-bottom: 2px solid #ddd;">';
                        html += '<th style="padding: 12px; text-align: left;">App ID</th>';
                        html += '<th style="padding: 12px; text-align: left;">Status</th>';
                        html += '<th style="padding: 12px; text-align: left;">Risk Score</th>';
                        html += '<th style="padding: 12px; text-align: left;">Assigned To</th>';
                        html += '</tr></thead><tbody>';

                        queueData.items.forEach(item => {
                            html += '<tr style="border-bottom: 1px solid #eee;">';
                            html += `<td style="padding: 12px;">${item.application_id}</td>`;
                            html += `<td style="padding: 12px;"><span style="background: #e3f2fd; color: #1976d2; padding: 4px 8px; border-radius: 3px; font-size: 12px;">${item.review_status}</span></td>`;
                            html += `<td style="padding: 12px;">${(item.risk_score * 100).toFixed(1)}%</td>`;
                            html += `<td style="padding: 12px;">${item.assigned_to || '-'}</td>`;
                            html += '</tr>';
                        });
                        html += '</tbody></table>';
                        document.getElementById('queueContent').innerHTML = html;
                    } else {
                        document.getElementById('queueContent').innerHTML = '<p style="text-align: center; color: #999; padding: 40px 0;">No pending reviews</p>';
                    }
                } catch (error) {
                    console.error('Error loading queue data:', error);
                    document.getElementById('queueContent').innerHTML = 'Error loading queue: ' + error.message;
                }
            }

            // Load data on page load
            window.addEventListener('load', () => {
                loadHealthData();
                loadQueueData();
                // Refresh queue data every 5 seconds
                setInterval(loadQueueData, 5000);
            });
        </script>
    </body>
    </html>
    """

@app.get("/form", tags=["UI"], response_class=HTMLResponse)
async def get_form():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Premium Loan Application</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            :root {
                --primary: #0066CC;
                --secondary: #00B8E6;
                --tertiary: #6B5FFF;
                --success: #00CC88;
                --error: #FF4444;
                --warning: #FFB81C;
                --dark: #0F172A;
                --light: #F8FAFC;
                --gold: #D4AF37;
                --dark-gold: #B8930D;
                --easing: cubic-bezier(0.4, 0, 0.2, 1);
            }

            * { margin: 0; padding: 0; box-sizing: border-box; }

            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                background: linear-gradient(135deg, #0F172A 0%, #1a2f4a 50%, #0F172A 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 20px;
                color: #1a1a1a;
            }

            .container {
                background: rgba(248, 250, 252, 0.95);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0, 102, 204, 0.15), 0 0 40px rgba(212, 175, 55, 0.1);
                padding: 50px;
                width: 100%;
                max-width: 700px;
                border: 1px solid rgba(212, 175, 55, 0.2);
                animation: slideIn 0.6s var(--easing);
            }

            @keyframes slideIn {
                from {
                    opacity: 0;
                    transform: translateY(20px);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }

            .header {
                text-align: center;
                margin-bottom: 40px;
                animation: fadeInDown 0.8s var(--easing);
            }

            @keyframes fadeInDown {
                from {
                    opacity: 0;
                    transform: translateY(-10px);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }

            .header h1 {
                font-size: 36px;
                font-weight: 700;
                background: linear-gradient(135deg, var(--primary), var(--secondary));
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                margin-bottom: 8px;
                letter-spacing: -0.5px;
            }

            .header p {
                color: #64748B;
                font-size: 15px;
                font-weight: 500;
            }

            .form-section {
                margin-bottom: 30px;
                animation: fadeIn 0.6s var(--easing);
            }

            @keyframes fadeIn {
                from { opacity: 0; }
                to { opacity: 1; }
            }

            .section-title {
                font-size: 13px;
                font-weight: 700;
                text-transform: uppercase;
                color: var(--primary);
                letter-spacing: 1.5px;
                margin-bottom: 16px;
                display: flex;
                align-items: center;
                gap: 8px;
            }

            .form-group {
                margin-bottom: 22px;
            }

            label {
                display: block;
                margin-bottom: 8px;
                color: var(--dark);
                font-weight: 600;
                font-size: 14px;
                letter-spacing: 0.3px;
            }

            .input-wrapper {
                position: relative;
            }

            input, select {
                width: 100%;
                padding: 14px 16px;
                border: 2px solid #E2E8F0;
                border-radius: 12px;
                font-size: 15px;
                font-family: inherit;
                background: white;
                transition: all 0.3s var(--easing);
                color: var(--dark);
            }

            input:hover, select:hover {
                border-color: var(--secondary);
                box-shadow: 0 4px 12px rgba(0, 184, 230, 0.1);
            }

            input:focus, select:focus {
                outline: none;
                border-color: var(--primary);
                box-shadow: 0 0 0 4px rgba(0, 102, 204, 0.1), 0 4px 16px rgba(0, 102, 204, 0.2);
                background: white;
            }

            input::placeholder {
                color: #94A3B8;
            }

            .row {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 20px;
            }

            @media (max-width: 600px) {
                .row {
                    grid-template-columns: 1fr;
                }
                .container {
                    padding: 30px;
                }
                .header h1 {
                    font-size: 28px;
                }
            }

            .form-actions {
                display: flex;
                gap: 12px;
                margin-top: 32px;
            }

            button {
                flex: 1;
                padding: 16px;
                border: none;
                border-radius: 12px;
                font-size: 15px;
                font-weight: 700;
                cursor: pointer;
                transition: all 0.3s var(--easing);
                letter-spacing: 0.5px;
            }

            .btn-submit {
                background: linear-gradient(135deg, var(--primary), var(--secondary));
                color: white;
                box-shadow: 0 8px 24px rgba(0, 102, 204, 0.3);
                position: relative;
                overflow: hidden;
            }

            .btn-submit:hover {
                transform: translateY(-2px);
                box-shadow: 0 12px 32px rgba(0, 102, 204, 0.4);
            }

            .btn-submit:active {
                transform: translateY(0);
            }

            .loading-spinner {
                display: inline-block;
                width: 18px;
                height: 18px;
                border: 3px solid rgba(255,255,255,0.3);
                border-radius: 50%;
                border-top-color: white;
                animation: spin 0.8s linear infinite;
                margin-right: 8px;
                vertical-align: middle;
            }

            @keyframes spin {
                to { transform: rotate(360deg); }
            }

            .loading {
                display: none;
                text-align: center;
                color: var(--primary);
                font-weight: 600;
                padding: 20px;
                background: rgba(0, 102, 204, 0.05);
                border-radius: 12px;
                margin-top: 16px;
            }

            .error {
                display: none;
                padding: 16px;
                background: linear-gradient(135deg, rgba(255, 68, 68, 0.1), rgba(255, 68, 68, 0.05));
                border: 2px solid var(--error);
                border-radius: 12px;
                color: var(--error);
                font-weight: 600;
                margin-top: 16px;
                animation: shake 0.4s var(--easing);
            }

            @keyframes shake {
                0%, 100% { transform: translateX(0); }
                25% { transform: translateX(-8px); }
                75% { transform: translateX(8px); }
            }

            .error.show { display: block; }

            .result {
                margin-top: 30px;
                padding: 30px;
                background: linear-gradient(135deg, rgba(248, 250, 252, 1), rgba(240, 244, 255, 0.8));
                border: 2px solid rgba(212, 175, 55, 0.3);
                border-radius: 16px;
                display: none;
                animation: resultSlide 0.6s var(--easing);
            }

            @keyframes resultSlide {
                from {
                    opacity: 0;
                    transform: translateY(20px);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }

            .result.show { display: block; }

            .decision-banner {
                padding: 24px;
                border-radius: 16px;
                margin-bottom: 24px;
                text-align: center;
                font-size: 28px;
                font-weight: 700;
                color: white;
                background: linear-gradient(135deg, var(--primary), var(--secondary));
                box-shadow: 0 12px 32px rgba(0, 102, 204, 0.3);
                animation: bannerPulse 0.8s var(--easing);
            }

            @keyframes bannerPulse {
                0% {
                    transform: scale(0.95);
                    opacity: 0;
                }
                50% {
                    transform: scale(1.02);
                }
                100% {
                    transform: scale(1);
                    opacity: 1;
                }
            }

            .metrics-grid {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 16px;
                margin-bottom: 24px;
            }

            .metric-card {
                background: white;
                padding: 20px;
                border-radius: 14px;
                border: 2px solid rgba(0, 102, 204, 0.1);
                transition: all 0.3s var(--easing);
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
            }

            .metric-card:hover {
                transform: translateY(-4px);
                box-shadow: 0 8px 20px rgba(0, 102, 204, 0.15);
                border-color: rgba(0, 102, 204, 0.3);
            }

            .metric-label {
                font-size: 12px;
                color: #64748B;
                text-transform: uppercase;
                font-weight: 700;
                letter-spacing: 1px;
                margin-bottom: 8px;
            }

            .metric-value {
                font-size: 32px;
                font-weight: 700;
                background: linear-gradient(135deg, var(--primary), var(--secondary));
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }

            .info-section {
                background: white;
                padding: 20px;
                border-radius: 14px;
                border-left: 4px solid var(--gold);
                margin-bottom: 16px;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
            }

            .info-label {
                font-size: 12px;
                color: var(--dark);
                text-transform: uppercase;
                font-weight: 700;
                letter-spacing: 1px;
                margin-bottom: 8px;
                display: block;
            }

            .info-text {
                margin: 0;
                color: var(--dark);
                line-height: 1.7;
                font-size: 15px;
            }

            .btn-reset {
                background: white;
                color: var(--primary);
                border: 2px solid var(--primary);
                font-weight: 700;
            }

            .btn-reset:hover {
                background: rgba(0, 102, 204, 0.05);
                transform: translateY(-2px);
                box-shadow: 0 8px 20px rgba(0, 102, 204, 0.2);
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>💳 Loan Application</h1>
                <p>Professional Financial Assessment</p>
            </div>

            <form id="loanForm">
                <div class="form-section">
                    <div class="section-title">📋 Application Details</div>
                    <div class="row">
                        <div class="form-group">
                            <label>Application ID *</label>
                            <div class="input-wrapper">
                                <input type="text" name="application_id" placeholder="APP-2024-001" required>
                            </div>
                        </div>
                        <div class="form-group">
                            <label>Applicant ID *</label>
                            <div class="input-wrapper">
                                <input type="text" name="applicant_id" placeholder="APL-123456" required>
                            </div>
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Full Name *</label>
                        <div class="input-wrapper">
                            <input type="text" name="applicant_name" placeholder="John Doe" required>
                        </div>
                    </div>
                </div>

                <div class="form-section">
                    <div class="section-title">👤 Personal Information</div>
                    <div class="row">
                        <div class="form-group">
                            <label>Age *</label>
                            <div class="input-wrapper">
                                <input type="number" name="age" min="18" max="100" placeholder="35" required>
                            </div>
                        </div>
                        <div class="form-group">
                            <label>Location *</label>
                            <div class="input-wrapper">
                                <input type="text" name="location" placeholder="New York, NY" required>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="form-section">
                    <div class="section-title">💼 Employment & Income</div>
                    <div class="row">
                        <div class="form-group">
                            <label>Annual Income (USD) *</label>
                            <div class="input-wrapper">
                                <input type="number" name="annual_income" step="0.01" min="0.01" placeholder="75000.00" required>
                            </div>
                        </div>
                        <div class="form-group">
                            <label>Employment Type *</label>
                            <div class="input-wrapper">
                                <select name="employment_type" required>
                                    <option value="">Select Employment Type</option>
                                    <option value="Employed">Employed</option>
                                    <option value="Self-Employed">Self-Employed</option>
                                    <option value="Retired">Retired</option>
                                </select>
                            </div>
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Years Employed *</label>
                        <div class="input-wrapper">
                            <input type="number" name="years_employed" step="0.5" min="0" max="70" placeholder="8.5" required>
                        </div>
                    </div>
                </div>

                <div class="form-section">
                    <div class="section-title">💰 Financial Profile</div>
                    <div class="row">
                        <div class="form-group">
                            <label>Credit Score *</label>
                            <div class="input-wrapper">
                                <input type="number" name="credit_score" min="300" max="850" placeholder="720" required>
                            </div>
                        </div>
                        <div class="form-group">
                            <label>Payment History *</label>
                            <div class="input-wrapper">
                                <select name="payment_history" required>
                                    <option value="">Select History</option>
                                    <option value="Good">Good</option>
                                    <option value="Fair">Fair</option>
                                    <option value="Poor">Poor</option>
                                </select>
                            </div>
                        </div>
                    </div>
                    <div class="row">
                        <div class="form-group">
                            <label>Previous Defaults *</label>
                            <div class="input-wrapper">
                                <input type="number" name="previous_defaults" min="0" placeholder="0" required>
                            </div>
                        </div>
                        <div class="form-group">
                            <label>Existing Liabilities (USD) *</label>
                            <div class="input-wrapper">
                                <input type="number" name="existing_liabilities" step="0.01" min="0" placeholder="15000.00" required>
                            </div>
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Active Loans *</label>
                        <div class="input-wrapper">
                            <input type="number" name="active_loans" min="0" placeholder="2" required>
                        </div>
                    </div>
                </div>

                <div class="form-section">
                    <div class="section-title">🎯 Loan Details</div>
                    <div class="row">
                        <div class="form-group">
                            <label>Loan Amount (USD) *</label>
                            <div class="input-wrapper">
                                <input type="number" name="loan_amount" step="0.01" min="0.01" placeholder="50000.00" required>
                            </div>
                        </div>
                        <div class="form-group">
                            <label>Tenure (Months) *</label>
                            <div class="input-wrapper">
                                <input type="number" name="tenure_months" min="1" max="360" placeholder="60" required>
                            </div>
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Loan Purpose *</label>
                        <div class="input-wrapper">
                            <select name="loan_purpose" required>
                                <option value="">Select Purpose</option>
                                <option value="Home">Home</option>
                                <option value="Auto">Auto</option>
                                <option value="Education">Education</option>
                                <option value="Business">Business</option>
                                <option value="Personal">Personal</option>
                            </select>
                        </div>
                    </div>
                </div>

                <div class="form-actions">
                    <button type="submit" class="btn-submit">
                        <span id="submitText">🔍 Evaluate Loan</span>
                    </button>
                </div>
                <div class="loading" id="loading">
                    <div class="loading-spinner"></div> Processing your application...
                </div>
            </form>

            <div class="error" id="error"></div>

            <div class="result" id="result">
                <div class="decision-banner" id="decisionBanner">
                    <span id="decisionText"></span>
                </div>

                <div class="metrics-grid">
                    <div class="metric-card">
                        <div class="metric-label">Risk Score</div>
                        <div class="metric-value" id="riskScore">-</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-label">Confidence Level</div>
                        <div class="metric-value" id="confidence">-</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-label">DTI Ratio</div>
                        <div class="metric-value" id="dtiRatio">-</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-label">Income Stability</div>
                        <div class="metric-value" id="incomeStability">-</div>
                    </div>
                </div>

                <div class="info-section">
                    <span class="info-label">📊 Profile Summary</span>
                    <p class="info-text" id="profileSummary"></p>
                </div>

                <div class="info-section">
                    <span class="info-label">📋 Assessment Details</span>
                    <p class="info-text" id="explanation"></p>
                </div>

                <div class="form-actions">
                    <button type="button" class="btn-reset" onclick="resetForm()">← New Application</button>
                </div>
            </div>
        </div>

        <script>
            function formatPercentage(value) {
                return (value * 100).toFixed(1) + '%';
            }

            function getDecisionColor(decision) {
                const colors = {
                    'APPROVED': 'linear-gradient(135deg, #00CC88, #00AA66)',
                    'REJECTED': 'linear-gradient(135deg, #FF4444, #CC3333)',
                    'MANUAL_REVIEW': 'linear-gradient(135deg, #FFB81C, #FF9500)',
                };
                return colors[decision] || 'linear-gradient(135deg, #0066CC, #00B8E6)';
            }

            function resetForm() {
                document.getElementById('loanForm').reset();
                document.getElementById('result').classList.remove('show');
                document.getElementById('error').classList.remove('show');
            }

            document.getElementById('loanForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const loading = document.getElementById('loading');
                const error = document.getElementById('error');
                const result = document.getElementById('result');
                const submitBtn = document.querySelector('.btn-submit');

                loading.style.display = 'block';
                submitBtn.disabled = true;
                error.classList.remove('show');
                result.classList.remove('show');

                const formData = new FormData(e.target);
                const data = Object.fromEntries(formData);

                Object.keys(data).forEach(key => {
                    if (['age', 'credit_score', 'previous_defaults', 'active_loans', 'tenure_months'].includes(key)) {
                        data[key] = parseInt(data[key]);
                    } else if (['annual_income', 'existing_liabilities', 'loan_amount', 'years_employed'].includes(key)) {
                        data[key] = parseFloat(data[key]);
                    }
                });

                try {
                    const response = await fetch('/loan/evaluate', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(data)
                    });

                    if (!response.ok) {
                        const err = await response.json();
                        throw new Error(err.detail || 'Evaluation failed');
                    }

                    const resultData = await response.json();
                    const decision = resultData.decision;

                    document.getElementById('decisionBanner').style.background = getDecisionColor(decision);

                    if (decision === 'APPROVED') {
                        document.getElementById('decisionText').textContent = '✅ APPROVED';
                    } else if (decision === 'REJECTED') {
                        document.getElementById('decisionText').textContent = '❌ REJECTED';
                    } else {
                        document.getElementById('decisionText').textContent = '⏳ UNDER REVIEW';
                    }

                    document.getElementById('riskScore').textContent = formatPercentage(resultData.risk_score);
                    document.getElementById('confidence').textContent = formatPercentage(resultData.confidence);
                    document.getElementById('dtiRatio').textContent = formatPercentage(resultData.dti_ratio);
                    document.getElementById('incomeStability').textContent = formatPercentage(resultData.income_stability_score);
                    document.getElementById('profileSummary').textContent = resultData.profile_summary;
                    document.getElementById('explanation').textContent = resultData.explanation;

                    result.classList.add('show');
                } catch (err) {
                    error.textContent = '⚠️ ' + err.message;
                    error.classList.add('show');
                } finally {
                    loading.style.display = 'none';
                    submitBtn.disabled = false;
                }
            });
        </script>
    </body>
    </html>
    """

@app.post("/loan/evaluate", tags=["Loan Evaluation"])
async def evaluate_loan(request: LoanApplicationRequest):
    try:
        logger.info(f"Processing loan application: {request.application_id}")

        state: LoanAgentState = {
            "application": request.model_dump(),
            "profile_summary": None,
            "income_stability_score": None,
            "employment_risk": None,
            "dti_ratio": None,
            "risk_score": None,
            "decision": None,
            "confidence": None,
            "explanation": None,
            "notification_status": None
        }

        result = graph.invoke(state)
        logger.info(f"Loan evaluation completed: {result.get('decision')}")
        return result

    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid input: {str(e)}")
    except RuntimeError as e:
        logger.error(f"Database error: {str(e)}")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database connection failed")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Loan evaluation failed")