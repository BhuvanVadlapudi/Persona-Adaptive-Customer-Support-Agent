# Persona-Adaptive Customer Support Agent

An AI-powered customer support agent that detects the customer persona, retrieves relevant information from a knowledge base using RAG, generates grounded persona-aware responses, and escalates cases to a human support representative when needed.

This project was built for the Adsparkx AI Engineering Intern assignment.

---

## Project Overview

This application simulates a customer support assistant for a SaaS product called **CloudDesk Pro**.

The system can:

* Detect the customer's persona from the incoming message
* Support three personas:

  * Technical Expert
  * Frustrated User
  * Business Executive
* Retrieve relevant support articles from a knowledge base
* Generate answers grounded only in retrieved documents
* Adapt tone and response style based on persona
* Escalate conversations when confidence is low or the issue is sensitive
* Generate a structured human handoff summary
* Run through both CLI and Streamlit web UI
* Export or save chat conversations as Markdown

---

## Tech Stack

| Component             | Technology              |
| --------------------- | ----------------------- |
| Language              | Python 3.11+            |
| LLM                   | Google Gemini 2.5 Flash |
| Embeddings            | Gemini Embeddings       |
| RAG Framework         | LangChain               |
| Vector Database       | ChromaDB                |
| Web UI                | Streamlit               |
| Document Parsing      | PyPDF, Markdown, TXT    |
| Environment Variables | python-dotenv           |

Main libraries used:

```txt
langchain==0.3.25
langchain-google-genai==2.1.4
langchain-community==0.3.24
chromadb==1.0.8
streamlit==1.45.1
sentence-transformers==4.1.0
pypdf==5.5.0
python-dotenv==1.1.0
google-genai
```

---

## Architecture Diagram

```mermaid
flowchart TD
    A[User Query] --> B[Greeting / Small Talk Check]
    B -->|Greeting| C[Return Welcome Message]
    B -->|Support Query| D[Persona Detection]

    D --> E[Knowledge Base Retrieval]
    E --> F[Retrieve Top-K Chunks from ChromaDB]

    F --> G[Escalation Check]
    G -->|Escalate| H[Human Handoff Summary]
    G -->|Do Not Escalate| I[Persona-Adaptive Response Generation]

    I --> J[Grounded Support Response]
    H --> K[Escalation Output]

    J --> L[Streamlit UI / CLI]
    K --> L
```

---

## Project Structure

```txt
Customer Support Agent/
├── data/
│   ├── password_reset_guide.md
│   ├── account_lockout_troubleshooting.md
│   ├── api_authentication_errors.md
│   ├── webhook_delivery_troubleshooting.md
│   ├── billing_invoice_faq.md
│   ├── refund_and_cancellation_policy.md
│   ├── subscription_plan_changes.md
│   ├── data_export_and_retention.md
│   ├── dashboard_performance_latency.md
│   ├── email_notifications_setup.md
│   ├── sso_saml_setup.md
│   ├── integrations_troubleshooting.md
│   ├── incident_status_communication.md
│   ├── agent_response_style_guide.txt
│   └── sla_and_escalation_policy.pdf
│
├── src/
│   ├── app.py
│   ├── config.py
│   ├── escalation.py
│   ├── ingest_kb.py
│   ├── kb_loader.py
│   ├── persona.py
│   ├── response_generator.py
│   ├── search_kb.py
│   └── support_cli.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Knowledge Base

The knowledge base contains realistic SaaS support documents for CloudDesk Pro.

It includes:

* Password reset guide
* Account lockout troubleshooting
* API authentication errors
* Webhook delivery troubleshooting
* Billing and invoice FAQ
* Refund and cancellation policy
* Subscription plan changes
* Data export and retention
* Dashboard performance and latency
* Email notification setup
* SSO and SAML setup
* Integration troubleshooting
* Incident status communication
* Agent response style guide
* SLA and escalation policy PDF

At least one PDF document is included:

```txt
data/sla_and_escalation_policy.pdf
```

---

## Persona Detection Strategy

Persona detection is implemented using a rule-based classifier.

The system checks the user message for keyword patterns and assigns one of the following personas:

### Technical Expert

Detected when the user uses technical language such as:

* API
* logs
* status code
* token
* authentication
* webhook
* endpoint
* SAML
* SSO
* JSON
* headers

Example:

```txt
My API request is failing with 401 invalid token.
```

Detected persona:

```txt
Technical Expert
```

Response style:

* Technical
* Detailed
* Step-by-step troubleshooting
* Includes root cause when supported by retrieved context

---

### Frustrated User

Detected when the user expresses frustration, urgency, or repeated failure.

Example keywords:

* nothing works
* tried everything
* urgent
* immediately
* not working
* frustrated
* stuck

Example:

```txt
I tried everything and nothing works. My password reset link expired again.
```

Detected persona:

```txt
Frustrated User
```

Response style:

* Empathetic
* Simple
* Reassuring
* Action-oriented

---

### Business Executive

Detected when the user focuses on business impact, SLA, operations, ETA, or risk.

Example keywords:

* business impact
* operations
* downtime
* SLA
* ETA
* priority
* revenue
* risk

Example:

```txt
Our dashboard is slow and affecting operations. What is the impact and expected resolution guidance?
```

Detected persona:

```txt
Business Executive
```

Response style:

* Concise
* Business-focused
* Minimal technical jargon
* Focused on impact and resolution guidance

---

## RAG Pipeline Design

The Retrieval-Augmented Generation pipeline works as follows:

1. Load support documents from the `/data` folder
2. Parse Markdown, TXT, and PDF files
3. Split documents into smaller chunks
4. Generate embeddings using Gemini Embeddings
5. Store embeddings in ChromaDB
6. Retrieve top-k relevant chunks for each user query
7. Generate a grounded response using only retrieved context

### Chunking Strategy

Documents are split using `RecursiveCharacterTextSplitter`.

Current settings:

```python
CHUNK_SIZE = 800
CHUNK_OVERLAP = 120
TOP_K = 4
```

Chunk metadata includes:

* Source document name
* Section name
* Page number for PDF files
* File type
* Chunk ID

Example metadata:

```json
{
  "source": "password_reset_guide.md",
  "section": "Password Reset Guide",
  "file_type": ".md",
  "chunk_id": 2
}
```

---

## Vector Database

ChromaDB is used as the local vector database.

The vector store is created during ingestion and saved locally inside:

```txt
chroma_db/
```

This folder is ignored in Git because it can be rebuilt from the `/data` folder.

To rebuild the vector database:

```bash
python src/ingest_kb.py
```

---

## Response Generation

The system uses Gemini 2.5 Flash to generate the final support response.

The model is instructed to:

* Use only retrieved knowledge base content
* Avoid hallucination
* Not invent product features, policies, prices, or timelines
* Adapt tone based on detected persona
* Provide a direct answer to the latest user question
* Include sources used

For Gemini 2.5 Flash, thinking is disabled during response generation to keep output concise and complete.

---

## Escalation Logic

The system escalates conversations when one or more of these conditions are met:

1. No relevant information is found
2. Retrieval confidence is low
3. The user remains dissatisfied after multiple messages
4. Billing, legal, refund, or account-sensitive issues are detected
5. The issue cannot be resolved using available documentation

Current configurable values:

```python
LOW_CONFIDENCE_DISTANCE = 0.70
MAX_DISSATISFACTION_MESSAGES = 2
```

Sensitive escalation keywords include:

```txt
billing
charged twice
double charged
refund
invoice dispute
payment failed
legal
lawsuit
lawyer
compliance
account owner
identity verification
delete account
data deletion
```

---

## Human Handoff Summary

When escalation occurs, the system generates a structured handoff summary containing:

* Detected persona
* Current user issue
* Escalation reasons
* Reliable documents used
* Actions already attempted
* Recommended next steps
* Conversation history in backend state

Example:

```txt
Detected Persona: Frustrated User

Current Issue:
I was charged twice and need a refund immediately.

Escalation Reasons:
- Billing, legal, or account-sensitive issue detected.

Reliable Documents Used:
- refund_and_cancellation_policy.md
- sla_and_escalation_policy.pdf

Actions Already Attempted:
- No troubleshooting steps attempted yet

Recommended Next Steps:
Route this conversation to a human support representative. Review the escalation reason, verify account-specific details if needed, and continue from the latest customer message.
```

---

## User Interface

The project includes two interfaces.

### 1. CLI Interface

Run:

```bash
python src/support_cli.py
```

The CLI displays:

* User message
* Detected persona
* Retrieved sources
* Escalation status
* Generated response
* Human handoff summary if escalated

### 2. Streamlit Web UI

Run:

```bash
python -m streamlit run src/app.py
```

The Streamlit UI displays:

* Chat-style interface
* Direct AI response
* Detected persona
* Escalation status
* Retrieved sources in expandable section
* Human handoff summary in readable format
* Save chat / download chat feature

---

## Save Chat Feature

The Streamlit UI supports simple chat saving.

Available options:

* Download current chat as Markdown
* Save current chat locally inside `/exports`

The `/exports` folder is ignored in Git because exported chats may contain user conversation data.

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
cd "Customer Support Agent"
```

### 2. Create Virtual Environment

For macOS / Linux:

```bash
python3.11 -m venv venv
source venv/bin/activate
```

For Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create Environment File

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
```

Do not commit the `.env` file to GitHub.

### 5. Ingest Knowledge Base

```bash
python src/ingest_kb.py
```

Expected output:

```txt
Loading documents from /data...
Loaded document sections/pages
Splitting documents into chunks...
Created chunks
Creating Gemini embeddings...
Saving chunks into ChromaDB...
Phase 3 ingestion complete
```

### 6. Run CLI App

```bash
python src/support_cli.py
```

### 7. Run Streamlit App

```bash
python -m streamlit run src/app.py
```

---

## Environment Variables

Create a `.env` file with:

```env
GOOGLE_API_KEY=google_gemini_api_key_here
```

An example file is included:

```txt
.env.example
```

---

## Example Queries

### Greeting Test

```txt
Hi
```

Expected behavior:

```txt
The system returns a greeting and asks the user to enter a support issue.
RAG retrieval is not triggered.
```

---

### Technical Expert

```txt
My API request is failing with 401 invalid token. Can you explain the cause and troubleshooting steps?
```

Expected behavior:

```txt
Detected Persona: Technical Expert
Retrieved Source: api_authentication_errors.md
Escalation Status: Not escalated
```

---

### Frustrated User

```txt
I tried everything and nothing works. My password reset link expired again.
```

Expected behavior:

```txt
Detected Persona: Frustrated User
Retrieved Source: password_reset_guide.md
Escalation Status: Not escalated
```

---

### Business Executive

```txt
Our dashboard is slow and affecting operations. What is the impact and expected resolution guidance?
```

Expected behavior:

```txt
Detected Persona: Business Executive
Retrieved Source: dashboard_performance_latency.md
Escalation Status: Not escalated
```

---

### Billing Escalation

```txt
I was charged twice and need a refund immediately.
```

Expected behavior:

```txt
Escalation Status: ESCALATED
Reason: Billing, legal, or account-sensitive issue detected.
Human handoff summary is generated.
```

---

### Low Confidence Escalation

```txt
I need to install pip in my system.
```

Expected behavior:

```txt
Escalation Status: ESCALATED
Reason: Retrieval confidence is low.
Reliable Documents Used: No reliable knowledge base document used.
```

---

## Demo Recording Checklist

The demo video should show:

1. Project folder structure
2. Knowledge base documents inside `/data`
3. At least one PDF document
4. Knowledge base ingestion using `python src/ingest_kb.py`
5. Streamlit app running
6. Persona detection examples:

   * Technical Expert
   * Frustrated User
   * Business Executive
7. Retrieved sources displayed
8. Grounded responses from knowledge base
9. Escalation scenario
10. Human handoff summary
11. One technical design decision explanation

Recommended demo queries:

```txt
Hi
My API request is failing with 401 invalid token. Can you explain the cause and troubleshooting steps?
I tried everything and nothing works. My password reset link expired again.
Our dashboard is slow and affecting operations. What is the impact and expected resolution guidance?
I was charged twice and need a refund immediately.
I need to install pip in my system.
```

---

## Technical Design Decision

One important design decision was to use **rule-based persona detection** instead of an LLM classifier.

Reason:

* It is simple and explainable
* It avoids extra LLM calls
* It is easy to debug
* It works well for the required three personas
* It keeps the assignment implementation clear and practical

In a production system, this could be upgraded to an LLM-based classifier or a hybrid classifier using both rules and model confidence.

---

## Known Limitations

* Persona detection is rule-based and may misclassify ambiguous messages
* The knowledge base is small and created for demonstration
* ChromaDB is stored locally, not in a hosted production vector database
* Escalation confidence uses vector distance threshold, which may need tuning
* The system does not authenticate real users
* Billing and account-sensitive issues are escalated but not actually processed
* The current implementation does not include a real human support dashboard
* Multi-turn memory is stored only in Streamlit session state
* The system does not support real ticket creation yet

---

## Future Improvements

Possible improvements:

* Add LangGraph workflow orchestration
* Add LLM-based persona classifier
* Add user feedback buttons
* Add analytics dashboard
* Add real ticket creation system
* Add database storage using SQLite or PostgreSQL
* Add human approval workflow
* Add admin dashboard for escalated cases
* Add authentication and role-based access
* Add support for more file formats

---

## Git Ignore

The following files and folders should not be committed:

```gitignore
.env
venv/
__pycache__/
*.pyc
chroma_db/
exports/
```


---

## Author

Built by:

```txt
Bhuvan Vadlapudi
```

For:

```txt
Adsparkx AI Engineering Intern Assignment
```
