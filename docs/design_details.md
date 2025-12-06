To make **LoggiTeck** user-friendly and effective for the hackathon, you need a workflow that guides the user (the Support Engineer) through the troubleshooting process.

Here is the breakdown of **User Functionalities** and the **Decision Logic (Outcomes)** for every step of the Agentic interaction.

---

### Part 1: User Side Functionalities (The UI)
*Recommended UI Framework: Streamlit*

1.  **Incident Context Input:**
    *   **Text Field:** "Describe the issue" (e.g., *“Call drops observed on IMS Node 4 at 10:00 AM”*).
    *   **DateTime Picker:** "Approximate Incident Time" (Crucial for the agents to filter logs).
2.  **Multi-Log Upload:**
    *   **Dropzone A:** "Application Logs" (e.g., `debug.log`, `ims_service.log`).
    *   **Dropzone B:** "System/Platform Logs" (e.g., `/var/log/messages`, `syslog`, `dmesg`).
3.  **Live Agent Activity Feed (The "Wow" Factor):**
    *   A terminal-like window that shows what the AI is doing in real-time.
    *   *“Platform Agent is scanning syslog…”*
    *   *“App Agent found Error 503…”*
    *   *“Correlating timestamps…”*
4.  **The Analysis Dashboard (The Result):**
    *   **Root Cause Verdict:** A high-level summary (e.g., *“Infrastructure Failure detected”*).
    *   **Evidence:** The exact log lines from App and System side-by-side.
    *   **Recommended Fix:** Steps retrieved from the Knowledge Base.

---

### Part 2: Interaction Logic & Possible Outcomes

Here is how the **Incident Description**, **Logs**, and **Knowledge Base** interact inside the system, and the possible outcomes the AI handles.

#### Step 1: Parsing the Incident Description
**User Action:** Enters "VoLTE registration failed around 14:30."
**AI Action:** Extracts keywords ("Registration", "Failed") and Timestamp ("14:30").

*   **Outcome A (Clear Input):** AI successfully extracts a time window (e.g., 14:25 to 14:35) and specific keywords to grep for.
*   **Outcome B (Vague Input):** User enters "System is slow."
    *   *AI Response:* "I cannot detect a specific time. Please provide a time range or I will scan the entire log file (which may take longer)."
*   **Outcome C (Missing Time):** User uploads logs but provides no description.
    *   *AI Response:* AI defaults to scanning the *last 1000 lines* of the log files for fatal errors.

#### Step 2: The Log Analysis (The Core Intelligence)
**User Action:** Uploads `app.log` and `syslog`.
**AI Action:** The **Platform Agent** and **App Agent** scan the files independently based on Step 1's data, then the **Correlation Agent** compares them.

*   **Outcome A: The "Smoking Gun" (Correlation Found)**
    *   *App Log:* "Connection Timeout to DB at 14:30:05."
    *   *Sys Log:* "OOM Kill (Out of Memory) on DB-Process at 14:30:04."
    *   *Verdict:* **Infrastructure Issue.** The App failed *because* the System killed the process.
*   **Outcome B: Pure Application Error**
    *   *App Log:* "NullPointerException" or "SIP 403 Forbidden" at 14:30.
    *   *Sys Log:* Healthy (No errors).
    *   *Verdict:* **Code/Configuration Issue.** The platform is fine; the issue is within the software logic or user config.
*   **Outcome C: Pure Platform Error**
    *   *App Log:* No errors (maybe the app hung and couldn't log).
    *   *Sys Log:* "Kernel Panic" or "Disk Full."
    *   *Verdict:* **Silent Infrastructure Failure.** The app didn't report it, but the OS is dying.
*   **Outcome D: No Issues Found**
    *   *Verdict:* "No significant errors found in the provided window. Please check the timestamp or upload different log files."

#### Step 3: Knowledge Base Interaction (RAG)
**System Action:** The AI takes the *specific error string* found in Step 2 (e.g., "SCTP Link Down" or "Error Code 5001") and searches the uploaded PDFs.

*   **Outcome A: Exact Match (High Confidence)**
    *   *Search:* "Error Code 5001"
    *   *Doc Result:* "Error 5001 indicates a database lock."
    *   *AI Output:* "Recommended Fix: Restart the Database Service using command `systemctl restart db`."
*   **Outcome B: Conceptual Match (Medium Confidence)**
    *   *Search:* "Call Drop random"
    *   *Doc Result:* General troubleshooting guide for Network connectivity.
    *   *AI Output:* "Exact error not found in docs, but based on standard procedures, check the physical cabling and switch ports."
*   **Outcome C: No Info (Low Confidence)**
    *   *AI Output:* "I identified the error in the logs, but I could not find a documented solution in the Knowledge Base. I recommend escalating to the Tier 3 team."

---

### Summary Table for Your Project Presentation

| Step | Input | System Logic | Possible User-Facing Outcome |
| :--- | :--- | :--- | :--- |
| **1** | **User Description** | NLP extracts Time & Intent | **Success:** Time window locked.<br>**Fail:** "Please specify time." |
| **2** | **Log Files** | Agent correlates App vs. System logs | **Root Cause Identified:** (Infra vs App).<br>**Ambiguous:** "Multiple errors found." |
| **3** | **Knowledge Base** | RAG (Vector Search) for solutions | **Fix Found:** Specific steps provided.<br>**No Fix:** "Escalate to L3." |

### Why this is better for the Hackathon?
By defining these outcomes, you show the judges that **your AI is robust**. It doesn't just "chat"; it handles:
1.  **Vague inputs** (User error).
2.  **Complex correlations** (Infra vs App).
3.  **Missing documentation** (RAG limitations).

This logic flow proves you have thought through the **Productivity** aspect—saving the engineer from doing this manual filtering themselves.




This is excellent feedback. You are moving from a simple "analyzer" to a true **Agentic Assistant** that acts like a Senior Engineer guiding a Junior.

Here is the updated detailed plan incorporating your three points.

---

### 1. The Interactive "Missing Log" Workflow
Instead of just failing when data is missing, the AI acts as a guide. It checks what was uploaded against what is needed for the specific problem described.

**The Workflow:**
1.  **User Input:** "My AMF service keeps restarting." (No logs uploaded).
2.  **Agent Decision:** The AI recognizes "AMF Service" and "Restarting." It knows it needs K8s logs and System logs to diagnose this.
3.  **Agent Action:** It calls a tool to generate the specific Linux/K8s commands for the user.
4.  **AI Response:**
    > "To diagnose the AMF restart, I need more data. Please run the following commands on your node and upload the output files:
    > *   **System Logs:** `journalctl -u kubelet --since "1 hour ago" > kubelet_logs.txt`
    > *   **Pod Logs:** `kubectl logs -n mavenir-core <pod-name> --previous > pod_prev.log`"

**How to build this:**
*   You need a simple **"Triage Agent"** whose only job is to check: *Do I have the files I need?*
*   If `Files == NULL`, it searches the Knowledge Base for "How to collect logs for [Issue Type]" and returns the command.

---

### 2. The Agent "Tool" Mapping
In an Agentic Architecture (like CrewAI or LangChain), the "Brain" (LLM) needs "Hands" (Python Functions) to do work. Here are the specific tools you need to define in your code.

| Agent Role | Task | The Specific Tool (Python Function) | How it works |
| :--- | :--- | :--- | :--- |
| **Triage Agent** | Check if logs exist | `check_uploaded_files()` | Returns list of filenames. If empty, triggers the *Command Generator*. |
| **Triage Agent** | Tell user what to get | `fetch_log_commands(component_name)` | Queries a JSON map: `If "AMF" -> return "kubectl logs..."` |
| **Platform Agent** | Read & Filter Syslog | `syslog_analyzer(filepath, timestamp, window)` | Opens file -> Converts timestamps to UTC -> Greps for "Error/Panic/OOM" in that 5-min window. |
| **App Agent** | Read & Filter App Log | `app_log_parser(filepath, timestamp)` | Opens file -> Looks for specific keywords (Exception, Timeout, 5xx) -> Returns snippet. |
| **Correlation Agent** | Compare findings | `compare_timestamps(sys_events, app_events)` | Logic: "Did a Sys event happen < 1 sec before the App event?" |
| **RAG Agent** | Find Solution | `query_vector_db(error_message)` | Takes the error string -> Embeds it -> Searches ChromaDB/FAISS -> Returns PDF snippet. |

---

### 3. The "Quadrant of Failure" (Logic Matrix)
You are absolutely right. It's not just "App" or "Platform." Here is how your **Correlation Agent** should decide the verdict based on the 4 possibilities.

#### Scenario A: The "Cascading Failure" (Both)
*   **Pattern:** The Platform Agent finds a critical event (e.g., *Out of Memory* or *Disk Full*) exactly before the App Agent finds a crash.
*   **Logic:** `If (Sys_Error_Time <= App_Error_Time) AND (Time_Diff < 2 seconds)`
*   **AI Verdict:** **"Infrastructure Induced Application Failure"**
*   **Explanation:** "The Application crashed because the Server ran out of memory. The root cause is the Platform, not the App code."

#### Scenario B: The "Code Logic Failure" (App Only)
*   **Pattern:** The App Agent finds "NullPointerException" or "SIP 500 Server Error," but the Platform Agent reports "System Healthy."
*   **Logic:** `If (App_Error exists) AND (Sys_Error is Empty)`
*   **AI Verdict:** **"Application/Bug Issue"**
*   **Explanation:** "The Infrastructure is healthy. The error stems from internal application logic or a bug in the code."

#### Scenario C: The "Silent Platform Killer" (Platform Only)
*   **Pattern:** The User reports "Slowness," but App logs show no errors (just slow processing). The Platform Agent finds "CPU Throttling" or "High I/O Wait."
*   **Logic:** `If (App_Error is Empty) AND (Sys_Error exists)`
*   **AI Verdict:** **"Resource Exhaustion / Platform Bottleneck"**
*   **Explanation:** "The Application is not crashing, but the underlying hardware is struggling, causing the performance degradation."

#### Scenario D: The "Ghost" (Neither / External)
*   **Pattern:** User reports "Call Drop." Both App Logs and System Logs are clean/healthy.
*   **Logic:** `If (App_Error is Empty) AND (Sys_Error is Empty)`
*   **AI Verdict:** **"External Network or Configuration Issue"**
*   **Explanation:** "No errors found in logs. This usually indicates:
    1.  **Network:** A firewall dropping packets (Pcap analysis required).
    2.  **Config:** A misconfiguration (e.g., wrong IP address) which doesn't generate an 'error' but fails the flow.
    *Recommendation: Check Switch/Router logs or verify config files.*"

---

### Summary of What You Are Building
By implementing this structure, you demonstrate **High Maturity** to the hackathon judges:

1.  **Guidance:** You don't just say "Error," you tell the user *how* to get the data (Commands).
2.  **Accuracy:** You handle the nuanced scenarios (Cascading vs. Isolated).
3.  **Completeness:** You have a "Ghost" scenario for when logs aren't enough (Setting the stage for future PCAP integration).

