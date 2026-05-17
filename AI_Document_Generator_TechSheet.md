|**AI Document Generator**  |  Tech Sheet v1.0|*Confidential*|
| :- | -: |

**AI Document Generator**

*Technical Specification  •  Agent Build Sheet*

|**🤖  Gemini 1.5 Pro**|**⚡  FastAPI**|**📄  python-docx**|**🐍  Python 3.11+**|
| :-: | :-: | :-: | :-: |

## **1.  System Overview**

A REST API service that accepts structured input (party names, financial data, document type) and returns a fully formatted .docx file. Gemini generates all prose content; python-docx assembles the final document with professional layout and styling.

|  |Critical principle: Gemini writes the narrative. You inject names, numbers, and dates directly — never let the model hallucinate structured facts.|
| :- | :- |

### **Request → Response Flow**

|Client POST /generate/{doc\_type}|
| :- |
|`       `↓|
|`  `FastAPI  →  Pydantic validation|
|`       `↓|
|`  `Prompt Builder  →  structured prompt with context|
|`       `↓|
|`  `Gemini API  →  returns JSON sections|
|`       `↓|
|`  `DocxBuilder  →  assembles .docx|
|`       `↓|
|`  `FileResponse  →  client downloads file|

## **2.  Technology Stack**

|**Package / Tool**|**Role**|
| :- | :- |
|**FastAPI**|Web framework — async, automatic OpenAPI docs, native Pydantic integration|
|**Pydantic v2**|Input validation and schema definition for all request models|
|**Google Generative AI SDK**|google-generativeai — official Python client for Gemini API|
|**Gemini 1.5 Pro**|Primary LLM — strong instruction following, JSON output mode, 1M context|
|**python-docx**|Assembles final .docx — paragraphs, tables, styles, headers/footers|
|**Jinja2**|Prompt templating — keeps prompts maintainable and version-controlled|
|**uvicorn**|ASGI server to run FastAPI in production|
|**python-dotenv**|Environment variable management (API keys, config)|

## **3.  Project Structure**

|doc-generator/|
| :- |
|├── main.py                     # FastAPI app entry point, route definitions|
|├── config.py                   # Settings, Gemini client init, env vars|
|├── models/|
|│   ├── nda.py                  # NDARequest Pydantic model|
|│   ├── financial.py            # FinancialSummaryRequest model|
|│   └── shared.py              # Base models, enums (DocumentType, etc.)|
|├── services/|
|│   ├── ai\_service.py           # All Gemini API calls, prompt → JSON|
|│   ├── prompt\_builder.py       # Assembles prompts from templates + data|
|│   ├── nda\_generator.py        # python-docx logic for NDA .docx|
|│   └── financial\_generator.py  # python-docx logic for Financial .docx|
|├── templates/|
|│   └── prompts/|
|│       ├── nda.j2              # Jinja2 NDA prompt template|
|│       └── financial.j2        # Jinja2 Financial Summary prompt template|
|├── utils/|
|│   └── docx\_helpers.py         # Reusable style functions (headings, tables)|
|├── output/                     # Temp directory for generated files|
|├── requirements.txt|
|└── .env                        # GEMINI\_API\_KEY=...|

## **4.  API Endpoints**

|**Endpoint**|**Description**|
| :- | :- |
|**POST /generate/nda**|Takes party details, jurisdiction, purpose → returns NDA .docx|
|**POST /generate/financial-summary**|Takes company financials → returns summary .docx|
|**POST /generate/employment-contract**|Takes employer/employee details → Employment Contract .docx|
|**POST /generate/service-agreement**|Takes service scope, fees → Service Agreement .docx|
|**POST /generate/offer-letter**|Takes candidate/role/comp data → Offer Letter .docx|
|**GET /health**|Health check — verifies API and Gemini connectivity|
|**GET /docs**|Auto-generated Swagger UI (FastAPI built-in)|

## **5.  Key Pydantic Models**

### **NDA Request**

|class NDARequest(BaseModel):|
| :- |
|`    `disclosing\_party: str|
|`    `receiving\_party: str|
|`    `effective\_date: date|
|`    `jurisdiction: str                      # e.g. 'State of California'|
|`    `confidentiality\_period\_years: int = 2|
|`    `purpose: str                           # e.g. 'Evaluating a business partnership'|
|`    `include\_non\_compete: bool = False|
|`    `governing\_law: str | None = None       # Defaults to jurisdiction if None|

### **Financial Summary Request**

|class FinancialSummaryRequest(BaseModel):|
| :- |
|`    `company\_name: str|
|`    `period: str                            # e.g. 'Q3 2024' or 'FY 2023'|
|`    `revenue: float|
|`    `gross\_profit: float|
|`    `operating\_expenses: float|
|`    `net\_income: float|
|`    `cash\_and\_equivalents: float|
|`    `total\_assets: float|
|`    `total\_liabilities: float|
|`    `yoy\_revenue\_growth: float | None = None   # percentage|
|`    `analyst\_notes: str | None = None|

## **6.  Gemini Integration**

All Gemini calls go through ai\_service.py. The service uses JSON mode to guarantee structured output — no markdown stripping needed.

|# ai\_service.py|
| :- |
|import google.generativeai as genai|
||
|genai.configure(api\_key=settings.GEMINI\_API\_KEY)|
|model = genai.GenerativeModel('gemini-1.5-pro')|
||
|async def generate\_document\_sections(prompt: str) -> dict:|
|`    `response = model.generate\_content(|
|`        `prompt,|
|`        `generation\_config=genai.GenerationConfig(|
|`            `response\_mime\_type='application/json',   # structured output|
|`            `temperature=0.4,    # low temp = consistent legal language|
|`        `)|
|`    `)|
|`    `return json.loads(response.text)|

|  |Use temperature 0.3–0.5 for legal/financial docs. Higher creativity = higher hallucination risk. JSON mode eliminates parsing fragility entirely.|
| :- | :- |

### **Prompt Strategy — NDA**

The prompt explicitly grounds all names and dates, then asks for structured sections as JSON keys:

|# templates/prompts/nda.j2|
| :- |
|You are a professional legal document drafter.|
|Generate NDA content with EXACTLY these verified details:|
||
|`  `Disclosing Party: {{ disclosing\_party }}|
|`  `Receiving Party:  {{ receiving\_party }}|
|`  `Effective Date:   {{ effective\_date }}|
|`  `Jurisdiction:     {{ jurisdiction }}|
|`  `Purpose:          {{ purpose }}|
|`  `Term:             {{ period }} years|
||
|Return ONLY a JSON object with these exact keys:|
|{|
|`  `'recitals': '...',|
|`  `'definition\_of\_confidential\_information': '...',|
|`  `'obligations\_of\_receiving\_party': '...',|
|`  `'exclusions\_from\_confidentiality': '...',|
|`  `'term\_and\_termination': '...',|
|`  `'governing\_law': '...',|
|`  `'remedies': '...'|
|}|
|No markdown, no preamble. Only valid JSON.|

## **7.  Supported Document Types**

|**Document Type**|**Required Inputs**|
| :- | :- |
|**NDA (Non-Disclosure Agreement)**|Party names, jurisdiction, purpose, term, non-compete flag|
|**Financial Summary Report**|Company name, period, P&L data, balance sheet, analyst notes|
|**Employment Contract**|Employer, employee, role, salary, start date, benefits, notice period|
|**Service Agreement**|Service provider, client, scope of work, deliverables, payment terms|
|**Offer Letter**|Candidate name, position, compensation, reporting line, start date|
|**MOU (Memorandum of Understanding)**|Party details, objectives, responsibilities, timeline|
|**Termination Letter**|Employee, reason category, effective date, severance terms|
|**Invoice / Payment Summary**|Vendor, client, line items, subtotal, tax, payment terms|

|  |Architecture note: Adding a new document type only requires (1) a new Pydantic model, (2) a new Jinja2 prompt template, and (3) a new python-docx builder function. No core changes needed.|
| :- | :- |

## **8.  .docx Generation Pattern**

Each document type has its own generator function. The generator receives the Gemini JSON output plus the original request object (for injecting verified data directly).

|# services/nda\_generator.py|
| :- |
|def build\_nda\_docx(request: NDARequest, sections: dict) -> bytes:|
|`    `doc = Document()|
|`    `\_apply\_styles(doc)                             # fonts, heading styles|
||
|`    `# Inject verified data directly — never from AI|
|`    `doc.add\_heading('NON-DISCLOSURE AGREEMENT', 0)|
|`    `doc.add\_paragraph(|
|`        `f'Between {request.disclosing\_party} and '|
|`        `f'{request.receiving\_party}, effective {request.effective\_date}'|
|`    `)|
||
|`    `# AI-generated sections|
|`    `for section\_title, content in sections.items():|
|`        `doc.add\_heading(section\_title.replace('\_', ' ').title(), 1)|
|`        `doc.add\_paragraph(content)|
||
|`    `buffer = BytesIO()|
|`    `doc.save(buffer)|
|`    `return buffer.getvalue()|

## **9.  Agent Build Directives**

|  |These are the rules your AI coding agent must follow when building this system.|
| :- | :- |

### **Must Do**

- Use Pydantic v2 models for ALL request input — no raw dict access
- Call Gemini with response\_mime\_type='application/json' — always use JSON mode
- Set temperature to 0.4 or lower for all document generation calls
- Inject names, dates, and numbers from request object directly into python-docx — never from Gemini output
- Return files as FastAPI FileResponse with media\_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
- Delete temp files after sending FileResponse using BackgroundTasks
- Wrap every Gemini call in try/except — return 502 with clear error if API fails
- Store GEMINI\_API\_KEY in .env only — never hardcode

### **Must Not Do**

- Do not trust Gemini to produce party names, dollar amounts, or dates in output
- Do not use string formatting (.format() or f-strings) inside docx paragraphs for injecting AI text — use python-docx runs
- Do not block the event loop — use asyncio or run\_in\_executor for docx generation
- Do not serve files from output/ without authentication in production
- Do not set temperature above 0.6 for legal or financial documents

## **10.  Environment & Dependencies**

### **requirements.txt**

|fastapi>=0.111.0|
| :- |
|uvicorn[standard]>=0.29.0|
|pydantic>=2.7.0|
|google-generativeai>=0.7.0|
|python-docx>=1.1.2|
|jinja2>=3.1.4|
|python-dotenv>=1.0.1|
|python-multipart>=0.0.9    # for file upload support (financial docs)|
|aiofiles>=23.2.1           # async file I/O|

### **.env**

|GEMINI\_API\_KEY=your\_key\_here|
| :- |
|OUTPUT\_DIR=./output|
|MAX\_FILE\_AGE\_SECONDS=300|
|ENVIRONMENT=development|

### **Run locally**

|pip install -r requirements.txt|
| :- |
|uvicorn main:app --reload --port 8000|
|# Swagger UI available at http://localhost:8000/docs|

## **11.  Error Handling Strategy**

|**Scenario**|**Handling**|
| :- | :- |
|**Gemini API failure**|Return HTTP 502 with message: 'AI generation failed, retry'|
|**Invalid JSON from Gemini**|Retry once with stricter prompt; if fails, return 502|
|**Pydantic validation error**|FastAPI auto-returns 422 Unprocessable Entity with field details|
|**Docx generation error**|Return 500, log full traceback, clean up temp file|
|**Missing required fields**|Caught by Pydantic — 422 with specific field path in response|
|**File cleanup failure**|Log warning only — do not fail the request|

*Tech Sheet prepared for AI agent implementation  •  Start with NDA endpoint, validate end-to-end, then expand.*
Gemini-Powered  •  FastAPI  •  python-docxv1.0
