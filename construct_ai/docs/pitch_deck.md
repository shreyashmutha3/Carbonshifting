---
title: "ConstructAI: The Ultimate EPC Project Intelligence Platform"
author: "The ConstructAI Team"
theme: "dark"
---

# Slide 1: Title Slide
## ConstructAI
**The Ultimate Intelligence Layer for Data Centre Construction**
*Winning the Hackathon through Industrial Intelligence*

---

# Slide 2: The Data Centre Construction Boom
- **The Context:** India and the world are in the middle of a massive hyperscale data centre construction boom.
- **The Complexity:** 40,000+ equipment items, 200+ contractors, rigorous Tier IV certifications.
- **The Problem:** Fragmented data. Specs in PDFs, schedules in Primavera, procurement in SAP.
- **The Result:** 15-20% budget overruns, delayed go-live dates, and operational risk.

---

# Slide 3: The Broken Workflow
- **The Status Quo:** Passive Systems of Record (Procore, Autodesk, Aconex).
- **The Reality:** Project Managers manually compare 500-page UPS specs against vendor submittals. RFI responses take 3 weeks.
- **The Bottleneck:** Lack of cross-system intelligence. If a ship is delayed in the Suez Canal, the schedule doesn't know until it's too late.

---

# Slide 4: Enter ConstructAI
**Not a System of Record. A System of Intelligence.**
- ConstructAI is an active, autonomous multi-agent platform.
- It constantly reads specs, monitors live supply chains, parses site photos, and recalculates schedule risks automatically.

---

# Slide 5: The Autonomous Swarm (Multi-Agent System)
**15+ Specialized AI Agents Working 24/7:**
- *Spec Compliance Agent:* Validates vendor PDFs instantly.
- *Schedule Risk Agent:* Links weather/shipping APIs to critical path.
- *Quality Inspection Agent:* OCRs installed equipment nameplates vs BOM.
- *Supply Chain Agent:* Tracks physical movement of Tier IV equipment.

---

# Slide 6: The Living Knowledge Graph
**Neo4j Digital Twin Integration**
- Every RFI, Task, Equipment, and Vendor is a node.
- Real-time impact analysis: "If Transformer X is delayed, which downstream commissioning task is blocked?"
- True Semantic RAG: Vector search powered by graph relationships.

---

# Slide 7: Predictive Analytics
**Machine Learning on Top of Construction Data**
- *Schedule Delay Prediction:* Random Forest forecasting bottlenecks.
- *Vendor Trust Score (VTS):* Dynamic ML scoring based on historical delivery timelines and QA/QC audit pass rates.
- *Cost Overrun Prediction:* XGBoost models anticipating commodity spikes.

---

# Slide 8: The Demonstration Scenario
**The UPS Deviation Risk (Live Demo)**
1. Vendor submits UPS spec (10 min runtime vs 15 min requirement).
2. AI detects the deviation via Semantic RAG.
3. Knowledge Graph calculates a 4-week critical path delay.
4. AI auto-drafts a rejection RFI & recommends a pre-approved vendor.
5. PM clicks "Approve" — disaster averted.

---

# Slide 9: Computer Vision & Quality Control
**Bringing the Field into the Graph**
- Mobile App + YOLOv8 computer vision.
- Workers snap a photo of installed Switchgear.
- AI OCRs the serial number and cross-references it against the approved submittal package instantly.

---

# Slide 10: Technical Architecture
- **Frontend:** Next.js / Streamlit Command Center
- **Backend:** FastAPI Microservices
- **Orchestration:** LangChain / LangGraph Multi-Agent framework
- **Databases:** PostgreSQL (pgvector) + Neo4j + Redis Cache
- **Deployment:** Docker, Kubernetes ready.

---

# Slide 11: Business Model & ROI
- **Target Market:** Hyperscalers (AWS, Google, Microsoft) and Tier 1 GCs.
- **Pricing:** SaaS Subscription (0.1% of Total Installed Cost).
- **ROI Justification:** A single 4-week delay on a $500M DC costs ~$5M. ConstructAI pays for itself on day 1 by preventing a single Tier IV commissioning failure.

---

# Slide 12: Why We Win: Innovation (25%)
- Moving beyond passive PDF hosting to **Autonomous Self-Healing Schedules**.
- Multi-Agent swarm intelligence applied directly to industrial engineering.

---

# Slide 13: Why We Win: Technical Excellence (25%)
- **Hybrid RAG:** Combining dense vector embeddings (PgVector) with exact relational impacts (Neo4j).
- Highly scalable, containerized microservice architecture.

---

# Slide 14: Future Roadmap
- **BIM Integration (Digital Twin):** Visualizing AI risks directly on 3D Revit models.
- **Drone Analytics:** Progress tracking via photogrammetry.
- **Predictive Maintenance:** Handing over the active Knowledge Graph to facility operations post-construction.

---

# Slide 15: Conclusion
**ConstructAI**
*Building the Future of Infrastructure with Autonomous Intelligence.*
**Q & A**
