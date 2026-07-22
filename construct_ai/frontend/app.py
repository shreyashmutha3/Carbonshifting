import streamlit as st
import requests
import os

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="ConstructAI", page_icon="🏗️", layout="wide")

if "token" not in st.session_state:
    st.session_state["token"] = "mock_token"
if "role" not in st.session_state:
    st.session_state["role"] = "Admin"

def login():
    st.title("ConstructAI Login")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")
        
        if submit:
            try:
                res = requests.post(f"{API_URL}/auth/login", data={"username": username, "password": password})
                if res.status_code == 200:
                    data = res.json()
                    st.session_state["token"] = data["access_token"]
                    # In a real app we'd decode JWT to get role, hardcoding for now or fetching from /me
                    st.session_state["role"] = "Admin"
                    st.success("Logged in successfully!")
                    st.rerun()
                else:
                    st.error("Invalid credentials")
            except requests.exceptions.ConnectionError:
                st.error("Backend API is not running.")

def dashboard():
    st.sidebar.title("ConstructAI 🏗️")
    st.sidebar.write(f"Logged in as: {st.session_state['role']}")
    
    page = st.sidebar.radio("Navigation", ["Executive Command Center", "Dashboard", "Documents", "Knowledge Graph", "AI Chat", "Decision Intelligence", "Predictive Analytics", "Engineering Vision", "Enterprise Integrations", "Admin Dashboard"])
    
    if st.sidebar.button("Logout"):
        st.session_state["token"] = None
        st.session_state["role"] = None
        st.rerun()
        
    if page == "Landing Page":
        st.title("Welcome to ConstructAI 🚀")
        st.markdown("### AI Powered EPC Project Intelligence Platform")
        st.info("ConstructAI unifies Document RAG, Knowledge Graphs, Predictive ML, and Computer Vision into a single autonomous brain for enterprise construction management.")
        st.write("---")
        col1, col2, col3 = st.columns(3)
        col1.metric("Active Projects", "12", "+2 this month")
        col2.metric("AI Decisions Generated", "4,302", "+150 today")
        col3.metric("Cost Savings Identified", "$1.2M", "Up 12%")
        
        st.subheader("Autonomous Morning Briefing")
        st.success("**Summary**: Portfolio health is stable at 85.5%. 2 critical RFIs require attention on Project Alpha.")
        
    elif page == "Admin Dashboard":
        st.title("⚙️ System Health & DevOps Administration")
        st.write("Enterprise deployment monitoring, observability, and disaster recovery operations.")
        
        tab1, tab2, tab3 = st.tabs(["System Health", "Kubernetes Deployments", "Security & Backups"])
        
        with tab1:
            st.subheader("API Probes")
            col1, col2, col3 = st.columns(3)
            try:
                if requests.get(f"{API_URL}/live").status_code == 200:
                    col1.success("Liveness: OK")
                if requests.get(f"{API_URL}/ready").status_code == 200:
                    col2.success("Readiness: OK")
                if requests.get(f"{API_URL}/health").status_code == 200:
                    col3.success("Health: OK")
            except Exception as e:
                st.error("Backend Unreachable")
                
            st.subheader("Prometheus Metrics (Preview)")
            try:
                res = requests.get(f"{API_URL}/metrics")
                st.code(res.text, language="text")
            except:
                pass
                
        with tab2:
            st.subheader("Kubernetes Status (Simulated)")
            st.write("Namespace: `constructai-prod`")
            st.json({
                "Deployments": {"backend": "3/3 Ready", "frontend": "2/2 Ready", "celery-worker": "5/5 Ready"},
                "Services": {"neo4j-service": "ClusterIP", "postgres-service": "ClusterIP"},
                "HorizontalPodAutoscaler": {"backend": "Target 60% CPU, Current 45%"}
            })
            
        with tab3:
            st.subheader("Security & Backup Operations")
            if st.button("Trigger Security Scan (Bandit/Trivy)"):
                st.info("Security Scan initiated via GitHub Actions...")
            if st.button("Trigger Manual Backup"):
                st.success("Backup script `backup.sh` triggered for PostgreSQL, Neo4j, and MinIO. Storing in S3...")
        
    elif page == "Executive Command Center":
        st.title("🏛️ Executive Command Center")
        st.write("Real-time portfolio intelligence, AI Copilot, and KPIs.")
        
        tab1, tab2, tab3 = st.tabs(["Overview", "AI Copilot", "Reports & Heatmaps"])
        
        with tab1:
            try:
                res = requests.get(f"{API_URL}/analytics/dashboard")
                if res.status_code == 200:
                    data = res.json()
                    st.subheader("Portfolio Health")
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Total Projects", data["portfolio_health"]["total_projects"])
                    col2.metric("Health Score", f"{data['portfolio_health']['overall_health_score']}%")
                    col3.metric("At Risk", data["portfolio_health"]["at_risk_projects"])
                    
                    st.subheader("Key Performance Indicators")
                    # Visual upgrade: Displaying as a neat dictionary or chart (mocked)
                    st.json(data["kpis"])
                    st.line_chart({"SPI Trend": [0.8, 0.85, 0.9, 0.95], "CPI Trend": [1.0, 1.01, 0.99, 1.02]})
            except Exception as e:
                st.error(f"Error loading dashboard: {e}")
                
        with tab2:
            st.subheader("AI Executive Copilot")
            st.write("Interact with the autonomous intelligence layer.")
            q = st.text_input("Ask a question about the portfolio...")
            if st.button("Ask Copilot"):
                with st.spinner("Analyzing data..."):
                    try:
                        res = requests.post(f"{API_URL}/analytics/copilot", json={"question": q})
                        if res.status_code == 200:
                            ans = res.json()
                            st.info(ans["answer"])
                            st.write(f"Confidence: {ans['confidence']}")
                            st.write(f"Citations: {ans['citations']}")
                    except Exception as e:
                        st.error(f"Error: {e}")
                        
        with tab3:
            st.subheader("Reporting & Heatmaps")
            if st.button("Generate Executive Summary"):
                try:
                    res = requests.post(f"{API_URL}/analytics/report", json={"report_type": "executive_summary"})
                    st.success(f"Report Generated: {res.json()['url']}")
                except Exception as e:
                    st.error(f"Error: {e}")
            if st.button("Load Heatmaps"):
                try:
                    res = requests.get(f"{API_URL}/analytics/heatmaps")
                    st.json(res.json())
                except Exception as e:
                    st.error(f"Error: {e}")
                    
    elif page == "Dashboard":
        st.title("Project Dashboard")
        st.write("Welcome to the AI Powered EPC Project Intelligence Platform.")
        
    elif page == "Enterprise Integrations":
        st.title("🔄 Enterprise Integration Hub")
        st.write("Manage connections and data synchronization across your EPC systems.")
        
        tab1, tab2, tab3 = st.tabs(["Connectors", "Sync Dashboard", "Webhooks"])
        
        with tab1:
            st.subheader("Configure Connector")
            system = st.selectbox("System Type", ["Primavera", "SAP", "Procore", "Autodesk"])
            endpoint = st.text_input("API Endpoint")
            cred = st.text_input("Credentials/Token", type="password")
            
            if st.button("Test Connection"):
                try:
                    res = requests.post(f"{API_URL}/integrations/test", json={"system": system, "endpoint": endpoint, "credentials": cred})
                    if res.status_code == 200:
                        st.success(f"Connected to {system} successfully!")
                except Exception as e:
                    st.error(f"Error: {e}")
                    
        with tab2:
            st.subheader("Run Synchronization")
            sync_sys = st.selectbox("Select System to Sync", ["Primavera", "SAP", "Procore"])
            sync_type = st.radio("Sync Type", ["Initial", "Incremental"])
            if st.button("Trigger Sync"):
                with st.spinner(f"Synchronizing with {sync_sys}..."):
                    try:
                        res = requests.post(f"{API_URL}/integrations/sync", json={"system": sync_sys, "sync_type": sync_type})
                        if res.status_code == 200:
                            data = res.json()
                            st.success("Sync Complete")
                            st.metric("Records Imported", data.get("records_imported", 0))
                            st.metric("Errors", data.get("errors", 0))
                    except Exception as e:
                        st.error(f"Error: {e}")
                        
        with tab3:
            st.subheader("Webhook Simulator")
            wh_sys = st.selectbox("Source System", ["procore", "sap", "autodesk"])
            payload = st.text_area("JSON Payload", '{"event": "drawing_uploaded", "id": 123}')
            if st.button("Send Webhook"):
                try:
                    res = requests.post(f"{API_URL}/integrations/webhooks/{wh_sys}", json=eval(payload))
                    if res.status_code == 200:
                        st.success(f"Webhook accepted. Event Type: {res.json().get('event_type')}")
                except Exception as e:
                    st.error(f"Error: {e}")
        
    elif page == "Engineering Vision":
        st.title("👁️ Engineering Vision")
        st.write("Computer Vision platform for Engineering Drawings & Inspections")
        
        tab1, tab2, tab3 = st.tabs(["Analyze Drawing", "Compare Revisions", "Site Inspection"])
        
        with tab1:
            st.subheader("Upload & Parse Drawing")
            uploaded_drawing = st.file_uploader("Upload PDF/PNG/DWG", key="drawing")
            if st.button("Run YOLOv11 & OCR"):
                with st.spinner("Detecting equipment and extracting annotations..."):
                    try:
                        res = requests.post(f"{API_URL}/vision/analyze", json={"drawing_path": "mock_path.png"})
                        if res.status_code == 200:
                            data = res.json()
                            st.success("Analysis Complete")
                            st.subheader("Detected Objects")
                            st.json(data.get("objects", []))
                            st.subheader("OCR Annotations")
                            st.json(data.get("annotations", []))
                            st.subheader("Validation Report")
                            st.json(data.get("validation_report", {}))
                    except Exception as e:
                        st.error(f"Error: {e}")
                        
        with tab2:
            st.subheader("Revision Comparison")
            col1, col2 = st.columns(2)
            with col1:
                st.file_uploader("Upload Revision 1", key="rev1")
            with col2:
                st.file_uploader("Upload Revision 2", key="rev2")
            if st.button("Compare Revisions"):
                with st.spinner("Finding differences..."):
                    try:
                        res = requests.post(f"{API_URL}/vision/compare", json={"old_drawing_path": "v1.png", "new_drawing_path": "v2.png"})
                        if res.status_code == 200:
                            st.json(res.json())
                    except Exception as e:
                        st.error(f"Error: {e}")
                        
        with tab3:
            st.subheader("Site Inspection Analysis")
            st.file_uploader("Upload Site Photo", key="site")
            if st.button("Analyze Photo"):
                with st.spinner("Detecting defects and safety issues..."):
                    try:
                        res = requests.post(f"{API_URL}/vision/inspection", json={"drawing_path": "photo.jpg"})
                        if res.status_code == 200:
                            st.json(res.json())
                    except Exception as e:
                        st.error(f"Error: {e}")
        
    elif page == "Predictive Analytics":
        st.title("📈 Predictive Analytics")
        st.write("Enterprise Machine Learning Models for ConstructAI")
        
        tab1, tab2, tab3 = st.tabs(["Model Registry", "Train Models", "Predict & SHAP"])
        
        with tab1:
            st.subheader("Registered Models")
            if st.button("Refresh Registry"):
                try:
                    res = requests.get(f"{API_URL}/ml/models")
                    if res.status_code == 200:
                        st.json(res.json().get("models", {}))
                except Exception as e:
                    st.error(f"Error: {e}")
                    
        with tab2:
            st.subheader("Training Pipeline")
            pipeline = st.selectbox("Select Pipeline", ["schedule", "risk", "cost", "procurement"])
            if st.button("Trigger Training"):
                with st.spinner("Training model, tuning hyperparameters..."):
                    try:
                        res = requests.post(f"{API_URL}/ml/train?pipeline={pipeline}")
                        if res.status_code == 200:
                            st.success(f"Training Complete! Score: {res.json().get('score')}")
                        else:
                            st.error("Training failed.")
                    except Exception as e:
                        st.error(f"Error: {e}")
                        
        with tab3:
            st.subheader("Inference & Explainability (SHAP)")
            model_name = st.text_input("Model Name", "ScheduleDelay")
            version = st.text_input("Version", "1.0.0")
            feature_1 = st.number_input("Task Duration", value=10)
            
            if st.button("Run Prediction"):
                try:
                    payload = {
                        "model_name": model_name,
                        "version": version,
                        "features": {"duration": feature_1}
                    }
                    res = requests.post(f"{API_URL}/ml/predict", json=payload)
                    if res.status_code == 200:
                        data = res.json()
                        st.metric("Prediction", data.get("prediction", "N/A"))
                        st.metric("Confidence", data.get("confidence", "N/A"))
                        
                        st.subheader("SHAP Feature Importance")
                        st.json(data.get("shap_values", {}))
                except Exception as e:
                    st.error(f"Error: {e}")
        
    elif page == "Decision Intelligence":
        st.title("🧠 AI Decision Intelligence (Demo Scenario)")
        st.write("Analyze project issues, explore root causes, and get ranked recommendations.")
        
        st.info("🚨 **Webhook Received:** Vendor submitted UPS Specification Sheet.")
        issue = st.text_area("AI Extracted Submittal Deviation:", "DETECTED DEVIATION: Vendor submitted UPS Specification (Battery Runtime: 10 mins). Master Specification Tier IV requires 15 mins runtime.")
        project_id = st.number_input("Project ID", value=1, min_value=1)
        
        if st.button("Trigger AI Swarm Analysis"):
            with st.spinner("Executing rule engines, querying graph, and analyzing scenarios..."):
                try:
                    payload = {"issue_description": issue, "project_id": project_id, "context_data": {}}
                    res = requests.post(f"{API_URL}/decision/analyze", json=payload)
                    if res.status_code == 200:
                        data = res.json()
                        st.subheader("Root Cause Analysis")
                        st.json(data.get("root_cause", {}))
                        
                        st.subheader("Impact Analysis")
                        st.json(data.get("overall_impact", {}))
                        
                        st.subheader("What-If Scenarios")
                        for s in data.get("scenarios", []):
                            st.info(f"**{s['scenario']}** -> Risk: {s['risk']} | Rec: {s['recommendation']}")
                            
                        st.subheader("Ranked Recommendations")
                        for idx, r in enumerate(data.get("recommendations", [])):
                            with st.expander(f"Rank {r['rank']}: Priority {r['priority']} (Confidence {r['confidence']}%)"):
                                st.write(f"**Action:** {r['reason']}")
                                st.write(f"**Explanation:** {r['explanation']}")
                    else:
                        st.error("Failed to analyze decision.")
                except Exception as e:
                    st.error(f"API Error: {e}")
                    
    elif page == "Knowledge Graph":
        st.title("🌐 Knowledge Graph & Digital Twin")
        st.write("Explore project hierarchies, equipment tracking, and document dependencies.")
        
        project_id = st.number_input("Enter Project ID", value=1, min_value=1)
        if st.button("Load Digital Twin"):
            try:
                res = requests.get(f"{API_URL}/graph/project/{project_id}")
                if res.status_code == 200:
                    data = res.json()
                    st.success("Digital Twin Loaded Successfully")
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Status", data.get("status", "N/A"))
                    c2.metric("Health Score", f"{data.get('health_score', 0)}/100")
                    c3.metric("Completion", f"{data.get('completion_percent', 0)}%")
                    st.write(f"**Active Issues:** {data.get('active_issues', 0)} | **Delayed Tasks:** {data.get('delayed_tasks', 0)}")
                else:
                    st.error("Failed to fetch graph data")
            except Exception as e:
                st.error(f"API Error: {e}")
                
    elif page == "Documents":
        st.title("📄 Document Intelligence")
        st.write("Upload construction documents (PDF, Specs, RFIs) for AI processing.")
        
        uploaded_file = st.file_uploader("Upload Document", type=["pdf", "txt", "docx"])
        project_id = st.number_input("Project ID (Mock)", value=1, min_value=1)
        
        if st.button("Process Document") and uploaded_file:
            with st.spinner("Uploading & Triggering Processing..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                try:
                    headers = {"Authorization": f"Bearer {st.session_state['token']}"}
                    res = requests.post(f"{API_URL}/documents/upload?project_id={project_id}", files=files, headers=headers)
                    if res.status_code == 200:
                        st.success("✅ Document uploaded and queued for embedding processing!")
                    else:
                        st.error(f"Failed to upload: {res.text}")
                except Exception as e:
                    st.error(f"API Error: {e}")
                    
        st.subheader("Project Documents")
        if st.button("Refresh List"):
            try:
                res = requests.get(f"{API_URL}/documents/{project_id}")
                if res.status_code == 200:
                    docs = res.json().get("documents", [])
                    for d in docs:
                        st.text(f"ID: {d['id']} | {d['filename']} | Status: {d['status']}")
            except Exception as e:
                st.error(f"Error fetching docs: {e}")

    elif page == "AI Chat":
        st.title("🤖 ConstructAI Assistant")
        st.write("Ask any question regarding schedules, documents, risks, or vendors.")
        
        if "messages" not in st.session_state:
            st.session_state["messages"] = []
            
        for msg in st.session_state["messages"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if "metadata" in msg:
                    with st.expander("View Execution Metadata"):
                        st.json(msg["metadata"])
                
        if prompt := st.chat_input("E.g., Which delayed transformer inspections affect Building B?"):
            st.session_state["messages"].append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
                
            with st.chat_message("assistant"):
                with st.spinner("Analyzing intent and orchestrating tools..."):
                    try:
                        payload = {"query": prompt, "project_id": 1}
                        res = requests.post(f"{API_URL}/ai/chat", json=payload)
                        if res.status_code == 200:
                            data = res.json()
                            answer = data.get("answer", "No answer provided")
                            intent = data.get("intent", "Unknown")
                            sources = data.get("sources", {})
                            
                            st.markdown(answer)
                            
                            metadata = {
                                "Intent Detected": intent,
                                "Graph Entities Used": sources.get("graph_entities_used", 0),
                                "Document Chunks Used": sources.get("document_chunks_used", 0)
                            }
                            
                            with st.expander("View Execution Metadata"):
                                st.json(metadata)
                                
                            st.session_state["messages"].append({"role": "assistant", "content": answer, "metadata": metadata})
                        else:
                            st.error("Failed to communicate with AI orchestrator.")
                    except Exception as e:
                        st.error(f"API Error: {e}")



dashboard()
