# DocoDive — Product Requirements Document (PRD)

## Intelligent Learning, Synapse, Assessment and Student Analytics

**Status: Proposed.** Sections 4.2–4.5 establish the original intent. This specification governs the proposed extension. Existing authored lessons, book links, practice modes, browser-local progress and legacy badge choices are implemented and locally verified within their scopes. Server-graded assessments, a governed question bank, verified cross-device progress, mastery, the planner, and new reward processing are proposed. Sensitive policy and operational approval remain separate.

| Requirement | Reader or staff journey and proposed acceptance |
| --- | --- |
| LRN-01 Paths and resume | Open the existing Python hub, choose a level, see authored objectives, prerequisites, reviewed examples and rights-eligible resources, complete a lesson, and resume at the first incomplete required item in the enrolled revision. Preserve previous/next navigation and the scoped device convenience state. Use stable subject, topic, path, lesson and exercise identities. |
| ASM-01 Assessment | Start or resume a bounded fixed MCQ set with the existing account. Save answers, review missing items, submit once and read the committed result. Initial scope is one reviewed Python topic. Chapter and course assessments follow comparable coverage. Timed mocks, adaptive selection and additional grading types require reviewed contracts. Practice permits immediate explanations. Assessment withholds grading material during the attempt and discloses only the feedback permitted by its result policy. |
| QB-01 Editorial workflow | Authorized Studio authors draft, preview and submit questions. An approved reviewer checks educational accuracy, clarity, provenance, license, difficulty and duplicates before publication. Report, correct or retire by revision. Imports are staged with a dry run, stable source IDs and review. Exports use scoped permission and exclude protected answer keys from learner views. Never auto-publish AI output. |
| ANA-01 Private analytics | Dashboard and result detail show accepted lesson completion, progress by versioned path, submitted attempt counts, correct/incorrect/skipped, score and topic trends, attempts, weak-topic evidence, practice history, calendar, resume and next steps. Filter by bounded date ranges. Show tracking start, missing evidence and stale results honestly. Chart values have a table or text equivalent. |
| PLN-01 Planner | Learner chooses a goal, sees daily/weekly tasks and a deterministic revision queue, and reviews mistakes or completes recommended practice. Prioritize approved weak-topic and spacing rules, then unmet prerequisites and incomplete lessons. Explain suggestions, preserve overrides, and distinguish suggested duration from measured activity. Optional pacing does not affect entitlement to education. |
| GOV-01 Learning administration | Studio may eventually author and revise paths, lessons and assessments, review reports and licensing, and view privacy-safe aggregates. Require approved granular grants, audited publication/correction and separate aggregate controls. Support escalates issues within existing scope. |
| ENG-01 Cross-system credit | Only commit-backed validated learning and eligible contribution events can feed achievements, XP, streaks, profiles and rankings. Retakes remain educational and never double award. Use the [stable 60-rule inventory](ACHIEVEMENT_CATALOG.md) and the existing engagement PRD below for thresholds, fairness, correction and consent. |
| ALC-01 Account continuity and erasure | Preserve the current 15-day restoration window and the existing 30-day archive measured from completed database deletion. Keep existing verification, reason, revocation and approval. Proposed optional feedback, private receipts, overdue escalation and independent provider/storage erasure need E2 approval. Staff delay alone is insufficient reason to cancel automatically. |

### Proposed measurement rules

- Separate visit, self-mark, accepted lesson completion, verified exercise outcome, assessment score and proficiency. Legacy unowned device data stays unassigned. An approved import could mark it as self-reported only.
- Path completion is distinct accepted required lesson IDs divided by the frozen required set of that path revision. An empty required set is unavailable. A lesson or exercise may count once per approved rule even when revisited. Do not invent duration, levels or history.
- Per submitted graded attempt, report correct, incorrect and skipped separately. Proposed v1 score is earned points divided by all eligible available points, with skips earning zero. Answered-item accuracy uses correct divided by correct plus incorrect. Return unavailable at a zero denominator. Attempt count excludes open, expired and abandoned attempts. Show the observation window, counts and scoring version beside trends.
- Topic trends compare the same blueprint, grading and difficulty band or an approved equivalence map. A proposed revision-priority rule needs at least five distinct reviewed items across at least two submitted attempts with comparable coverage. Treat it as a study suggestion. Any proficiency level requires representative calibration and independent owner review. A partial quiz, browser practice result or completion percentage cannot establish mastery.
- Calendar uses eligible dated outcomes and displays the approved timezone and tracking start. Practice result history is distinct from scored assessment history. Preserve views and current facts at flag-off.

### Evidence and design decisions

- Separate task completion from assessed proficiency and prioritize spaced retrieval and reviewed follow-up practice. [Khan Academy mastery](https://support.khanacademy.org/hc/en-us/articles/115002552631-What-are-Course-and-Unit-Mastery) · [IES practice guide](https://ies.ed.gov/ncee/wwc/PracticeGuide/1)
- Keep stable revision and provenance fields suitable for a later interoperability evaluation. QTI import/export and Open Badges credentials remain optional and separate from v1. [1EdTech QTI](https://www.1edtech.org/standards/qti) · [Open Badges 3.0](https://standards.1edtech.org/open-badges/specifications/standards/v3p0)
- Keep scores, evidence and earned dates private by default. Feature approved public recognition and published eligible contribution cards only by explicit selection. [GitHub profile visibility concepts](https://docs.github.com/en/account-and-profile/concepts/personal-profile)

The [advanced engagement specification](#advanced-engagement-achievements-and-account-lifecycle--29-november-2026) governs new planning. The existing ads-only rule and authorized reference roadmap govern the current product.

**Last updated:** 2026-11-19

This document defines the vision, scope, features, system design, and implementation plan for **DocoDive**, a free, advertisement-supported online learning platform. DocoDive will provide students worldwide with free educational resources (books, tutorials, quizzes) and interactive learning tools, using a secure and scalable architecture. This PRD covers functional requirements, non-functional requirements, system architecture, data model, security, accessibility, SEO, monetization, and a phased 4-year roadmap (2026–2030).

**Current authority.** The original sections and research schedule are preserved as history and future intent. [Current requirements](#intelligent-learning-synapse-assessment-and-student-analytics), the verified [project structure](PROJECT_STRUCTURE.md), and canonical [phases](PHASES.md) govern. The old premium-service suggestion and claims of completed redesign do not apply. DocoDive remains free with advertisements as its sole revenue source.

## 1. Vision and Goals

DocoDive’s vision is to **democratize education** by offering *“Learn, Practice, Analyze, Grow”* – all free for students. Its core goals are:

- **Free Access:** All learning content (notes, books, courses, quizzes) is free. Students pay nothing; revenue is from advertisements only.
- **Integrated Platform:** Combine digital library (PDF books, notes, tutorials) with interactive assessment (quizzes, mock tests) in one unified site.
- **Personalized Learning:** Provide analytics and feedback so students know their strengths and weaknesses. Recommend resources and adaptive practice (in long term) to improve learning outcomes.
- **Quality Content:** Partner with universities, educators, and open-license publishers to offer syllabus-aligned, high-quality study material (especially for Computer Science, Data Science, and related fields initially).
- **Scalable & Secure:** Architect the system to handle growing traffic (students across Pakistan and beyond), ensure data privacy, security (following OWASP Top 10 standards【12†L4-L12】), and compliance with policies (copyright, AdSense, accessibility).

*Roman Urdu:* *DocoDive ka mansoobah hai ke har talib-ilm ko muft taleemi resources, test aur analytics muhayya kiye jain. Yeh platform ads ke zariye chaleyga, taake students par kisi qisam ka bojh na ho. Hum khud ko “Statisticians aur Developers ke liye Khan Academy” banana chahte hain – sab kuch free aur structured learning ke sath.*

## 2. Stakeholders and Personas

- **Students (Primary Users):** University students (BS CS, Statistics, Data Science, etc.) and independent learners who need free learning materials and practice tests. They will **browse books**, take quizzes, and track progress.\
- **Educators/Teachers:** University faculty and tutors who can **contribute content** (notes, question banks) or recommend DocoDive to students. They might also use analytics to identify common weak areas in their classes.\
- **Administrators:** System admins or moderators who manage content approval, user accounts, site settings, and compliance. Roles include *Content Moderators*, *Course Administrators*, and *Support Staff*.\
- **Support Team:** A small team handling user support tickets, feedback, and platform announcements (the “Official Support” role seen in UI references).\
- **Founder (You) / Development Team:** Overseeing product strategy, development roadmap, partnerships, and funding (ads revenue).\

## 3. User Journeys

- **Student Learning Journey:** A student logs in, selects a subject or searches the library (e.g. “Probability”), reads tutorials/books, then takes a Synapse quiz on the same topic. The system analyzes results, shows topic-level weaknesses, and suggests follow-up lessons or exercises. The student tracks their progress dashboard (score charts, streaks, badges). *(Roman Urdu: Talib-e-ilm khud dekhega ke uska kamzori wala topic kya hai aur phir usay dobara padh sakta hai.)*\
- **Administrator Content Workflow:** An admin receives a new book upload or question bank submission. They review metadata (title, author, license) and approve it. The content then appears in the library or quiz catalog. *(Roman Urdu: Admin naye kitab upload ki tafseel check kare ga, aur agar sab theek ho to usay approve kar dega.)*\
- **Support Interaction:** A user encounters an issue or has feedback, submits a support ticket via the Official Support portal. A support rep replies, and the conversation is logged for future reference.

## 4. Functional Requirements

### 4.1 Digital Library (Books & Resources)

- **Resource Types:** Support PDF books, lecture notes, slides, and multimedia (e.g. embedded videos or interactive notebooks) categorized by subject and topic.
- **Browsing & Search:** Users can browse categories or search by keywords (title, author, subject). Implement advanced filters (subject, difficulty, license).\
- **Book Details:** Each resource page shows metadata (title, author, license, description, contributor), download link, preview (first page or excerpt in an online reader), user reviews/discussion (if any), and related resources.\
- **PDF Handling:** Allow secured viewing and downloading of authorized PDFs. Use **Cloudflare R2** (or similar) for storage, and validate uploaded files on server side (check MIME type, file signature, size limits)【4†L220-L228】. All files must be virus-scanned or sanitized before publishing.\
- **Content Submission:** Authorized users (e.g. teachers, admins) can upload new content. An upload workflow (visible in Admin Studio UI) places items in **“Pending Approval”** until an admin reviews them. Ensure users accept content license terms on upload (no copyrighted content without permission).\
- **Recommendation Engine (Future):** Based on user history, suggest relevant new books or lessons. At minimum, highlight “Popular Books” or “Recommended for You” using simple heuristics (e.g. trending topics).\
- **Reporting & Analytics:** Track downloads and page views for content. Admin dashboards display top resources (for future improvement).\

> **Citation:** The design follows secure file upload best practices【4†L220-L228】 (whitelist extensions, limit size, sanitize content) and uses CDN-backed storage for scalability. All metadata (including license/permissions) must be clearly listed to respect copyright.

### 4.2 Learning Hubs and Courses

- **Structured Learning Paths:** Curated “Learning Hubs” for major topics (e.g. *Python Programming*, *Statistics Fundamentals*). Each hub is a sequence of lessons/modules (text, examples, code snippets) building knowledge step by step.\
- **Interactive Content:** Where applicable, include code examples (e.g. live Python snippets), diagrams, and embedded quizzes from Synapse. Each lesson ends with a short quiz to reinforce learning.\
- **Progress Tracking:** Track completion of lessons. Students see how far they’ve advanced in a hub. Offer certificates or badges upon completing a full hub (future enhancement).\
- **Admin Tools:** Admins can create/update learning hubs. Hubs have defined prerequisites and estimated time. Lessons can be authored with a simple CMS/editor in Admin Studio or via Markdown in repository.\
- **Integration:** Link each lesson to relevant library resources (books/notes) and corresponding Synapse quizzes. For example, a *“Probability”* hub includes chapter texts and a *Probability Quiz*.\
- **Multi-language:** Initially, lessons in English. In future, support other languages (Urdu translations) using localization (see Non-Functional).\

*Roman Urdu:* *Learning Hubs ka matlab hai ke ham ek complete course structure banaenge jisme students ko sequential taur par padhna hoga, har lesson ke bad quiz hoga. Aise students ko bohat clear study plan mil jaye ga.*

### 4.3 Synapse — Assessment & Practice Engine

- **Quiz Bank:** A central **Question Bank** of multiple-choice questions, tagged by subject, topic, and difficulty. For example, tables: `subjects`, `topics`, `questions`, `answer_options`, etc. A question record includes one correct answer. **Server-side scoring** only (no answers exposed in client code).\
- **Quiz Interface:** Students select a quiz (by subject/topic or within a Learning Hub). The UI (per new design) presents questions one at a time (or multiple per page), with optional timer mode for mock exams. Students submit answers and see immediate scores. Provide brief explanations for each question (if available) to aid learning.\
- **Adaptive Quizzing (Future):** While MVP may start with fixed quizzes, plan for adaptive testing: e.g. adjust difficulty based on performance, or generate quizzes focusing on weak topics.\
- **Quiz Results & Analytics:** After completion, show performance breakdown by topic (e.g. bar chart of accuracy per subject) and identify weakest areas. These analytics motivate review and personalized recommendations. (The earlier UI references showed illustrative charts).\
- **Performance Metrics:** Track cumulative stats per user (e.g. average quiz score, attempts). Award badges or streaks for participation (motivation).\
- **Admin QA:** Admin Studio provides tools to **add/edit questions**, review flagged questions, and calibrate difficulty levels. Bulk import (CSV) of questions could be supported.\
- **Rate Limiting & Security:** To prevent abuse (e.g. automated brute-forcing), rate-limit quiz attempts per user and require login. Use CSRF tokens on quiz submission forms.\

> **Citation:** Focusing on user engagement and mastery, quizzes incorporate analytics so students know which topics to improve【17†L149-L157】. We will log quiz attempts to build learning profiles and ensure feedback is meaningful.

### 4.4 User Profiles and Community

- **User Dashboard:** Upon login, each student sees a **profile dashboard** with:
  - **Learning Stats:** Total quizzes taken, average scores, recent results, badges earned, and progress in Learning Hubs (e.g. 3/10 lessons completed in *Python Basics*).
  - **Visual Charts:** Graphs of performance over time (score vs attempt) and subject accuracy (from Synapse). *(Example UI designs had line/bar charts illustrating improvement.)*\
  - **Achievements:** Badges or streaks (e.g. “Studied 7 days in a row”, “Completed first quiz”).\
  - **Recommended Next Steps:** Suggestions of lessons or quizzes to take next, based on current weaknesses or incomplete hubs.\
- **Leaderboards:** Global or subject-specific leaderboards showcase top performers (motivational). Users can opt-out of ranking if desired.\
- **Forum/Discussion (Optional):** If implemented, a space for students to ask questions or discuss topics. To start, we may allow comments under resource pages or a shared Q&A section. Must be moderated to maintain quality.\
- **Notifications:** Users receive in-app or email notifications for events: quiz results posted, new recommended content, replies from support, etc. Users can configure notification preferences in their profile.\
- **Account Settings:** Allow users to edit profile info, change password, set privacy options, and delete account. All personal data collection is minimal (email, username, password), with clear privacy policy (see *Non-Functional*).\

*Roman Urdu:* *Profile dashboard pe student apne quiz scores, badges aur recommended courses dekh sakta hai. Leaderboard ya forum se wo apni ranking aur dusron se maloomat share kar sakta hai.*

### 4.5 Admin Studio (Content & User Management)

- **Admin Dashboard (System Health):** Upon admin login, show high-level metrics: active users, new signups, quiz completion rates, recent uploads, site uptime, etc.\
- **Content Management:**
  - **Books & Resources:** View lists of all uploaded content (Approved and Pending). Actions: approve, reject, or delete. Edit metadata (title, description, tags).\
  - **Quiz Questions:** Manage question bank by subject/topic. Add new questions, edit existing ones, or remove. Bulk operations and imports supported. Flag duplicate or invalid questions for review.\
  - **Learning Hubs:** Create or modify courses/hubs: add lessons, reorder content, define prerequisites.\
- **User Management:** View and manage user accounts. Capabilities: reset password, change roles, suspend or delete user. Search/filter users by activity.\
- **Role & Permissions:** Define roles (Admin, Moderator, Support) and their capabilities. For example, Support role can view users and tickets but not delete content. Implement **RBAC** so front-end and back-end check every action for proper authorization.\
- **Moderation Tools:** View flagged user-generated content (if any, such as comments or quiz questions). See history of moderator actions.\
- **Settings & Configuration:** Adjust system settings: site branding, advertisement slots (positions of ad banners), allowed file types, global announcements.\
- **Security Controls:**
  - Force Multi-Factor Authentication for admin logins.
  - Audit Log: record all critical admin actions (who approved which book when, who changed roles, etc.) for accountability.\
- **Reports:** Generate reports (exportable to CSV) on usage, content performance, and compliance metrics (e.g. count of copyrighted content removed).\

### 4.6 Official Support Portal

- **Ticket System:** A lightweight helpdesk where users can submit issues (technical problems, content requests, copyright claims). Tickets have categories (Technical, Content, Other).\
- **Support Workspace:** As per UI references, a dedicated interface for support staff to:
  - View incoming tickets in an inbox.
  - Assign tickets to team members.
  - Send replies (templates and canned responses for FAQs).
  - Mark tickets resolved.
  - Escalate to admins if needed (e.g. for legal or content issues).\
- **Knowledge Base:** A public FAQ/help pages where common questions and answers (from Support) are published. Users can search before filing tickets.\
- **Analytics:** Track support stats (average response time, ticket volume). Use these to improve the platform and documentation.\

## 5. Non-Functional Requirements

### 5.1 Security & Compliance

- **OWASP Standards:** Follow **OWASP ASVS** and **Top 10** guidelines【12†L4-L12】. Implement defenses against injection, XSS, CSRF, authentication flaws, etc.\
- **Authentication:** Use secure password hashing (bcrypt/PBKDF2). Require email verification on signup. Session cookies must be `HttpOnly`, `Secure`, and use `SameSite` flags. Implement rate limiting on login and CAPTCHA for repeated failures. Support OAuth or social logins (optional, only if it improves security via OAuth).\
- **Authorization (RBAC):** Enforce strict server-side permission checks for every action. Merely hiding buttons in UI is insufficient; the backend must verify user role for content uploads, admin pages, data access, etc. Maintain an explicit **Role-Permission Matrix** (see section *RBAC* below).\
- **Data Validation:** All user input (forms, API requests) must be validated and sanitized. Use ORM or parameterized queries to prevent SQL injection. Escape all dynamic content in HTML to prevent XSS.\
- **HTTPS Everywhere:** Encrypt all traffic with TLS (use a valid SSL certificate, e.g. via Let’s Encrypt).\
- **Secrets Management:** Store API keys, database passwords, and other secrets in environment variables or a secure vault, not in code. Rotate keys periodically.\
- **Encryption:** Sensitive data at rest (user credentials) are hashed/encrypted. Backups must be encrypted. Consider using full-disk encryption on servers.\
- **File Upload Security:** Validate file type on upload (check file headers, not just extension)【4†L220-L228】. Limit file sizes and scan for malware. Store uploads outside the webroot and serve them via a controlled handler.\
- **Privacy Compliance:**
  - Comply with applicable data protection laws (e.g. **GDPR** if serving EU students) by collecting only necessary data and providing a clear privacy policy.
  - Allow users to request data export or deletion.
  - Do not collect sensitive personal data (e.g. do not require National ID).
  - If targeting under-13 users, follow **COPPA** guidelines (obtaining parental consent)【7†L18-L21】.\
- **Content Licensing:** Only publish content with clear permission. Encourage **Creative Commons** or open-license materials. Maintain metadata (source URL, license, copyright holder) for every resource. Do not host pirated textbooks.\
- **Ad Policies:** Adhere strictly to Google AdSense Program Policies【8†L0-L8】. Avoid invalid click practices, obscured ads, or incentivized clicks. Provide a clear AdSense privacy disclosures and cookie consent (if serving EU users) 【10†L176-L184】.\

### 5.2 Accessibility

- **Standards:** Conform to **WCAG 2.2 AA** guidelines (accessible design). This includes keyboard navigation, sufficient color contrast, screen-reader compatibility, and alternative text for all images and media.\
- **Responsive Design:** Ensure the UI works on mobile and tablets. The new design references are mobile-friendly (mobile-first). Test with accessibility tools (axe, WAVE) and manually (keyboard only, screen readers).\
- **Internationalization:** Initially use English text. Architect all UI strings for translation (e.g. use Flask-Babel or similar). Later add Urdu and other languages; ensure RTL layout for Urdu support.\
- *Citation:* The WCAG 2.2 Level AA standard defines 55 checkpoints for accessibility【15†L1-L4】, which we will aim to satisfy. Common examples: a visible focus indicator on links, form labels, captions on videos, etc.

### 5.3 Performance and Scalability

- **Core Web Vitals:** Strive for **LCP ≤ 2.5s**, **INP < 200ms**, **CLS < 0.1** at the 75th percentile【17†L149-L157】. Use lazy loading, optimized images (WebP/AVIF), and efficient code to meet these targets.\
- **Caching:** Employ client-side caching, CDN (for static files and library PDFs), and HTTP caching headers. Use pagination or infinite scroll for long lists.\
- **Backend Efficiency:** Index database columns (e.g. on foreign keys, search fields) to speed up queries. Use asynchronous background tasks (e.g. Celery) for sending emails or processing large uploads.\
- **Load Handling:** Design for horizontal scaling: run multiple Flask worker processes behind a load balancer. TiDB (a distributed MySQL-compatible DB) can scale read/write across nodes.\
- **Monitoring & SLAs:** Aim for 99.9% uptime. Monitor server health (CPU, memory, disk) and application logs (errors). Use services like Prometheus or hosted monitoring.\
- **Backup/Recovery:** Automated daily backups of the database and storage. Test restore procedures periodically. Keep changelogs for deployments for quick rollback.\

### 5.4 SEO and Marketing

- **Search Engine Visibility:** Follow Google’s **Search Essentials** guidelines【10†L176-L184】. Key practices:
  - Use descriptive page titles, headings, and meta-descriptions on all content pages (books, lessons, quizzes).
  - Ensure all resources are crawlable (no large JavaScript blocks obscuring content). Provide an XML sitemap and robots.txt.\
  - Use semantic HTML (heading tags, alt text on images).\
  - Generate “helpful, people-first content”【10†L176-L184】 that answers student queries (e.g. “What is standard deviation?”).\
  - No paywalls or hidden content that search engines can’t see.\
- **Social Sharing:** Include Open Graph tags so shared links (on Facebook, Twitter, etc.) show title and description.
- **Analytics:** Integrate Google Analytics (GA4) and Search Console to track traffic, search queries, and SEO issues. Monitor drop-offs and iterate content.
- **Community Outreach:** Encourage use through student forums, Facebook/LinkedIn groups (higher edu), and university channels. Possibly partner with university incubators (e.g. NIC Peshawar).

### 5.5 DevOps, Testing & QA

- **Development Workflow:** Use Git for version control with feature branches. Pull requests must be code-reviewed (even if solo, simulate best practice).\
- **CI/CD:** Automate builds/tests on push (GitHub Actions or similar). Run unit tests (pytest for Python), linting (flake8, mypy), and security scans (Bandit) on each commit. Deploy to a staging environment for manual QA before production.\
- **Testing Strategy:**
  - *Unit Tests:* Cover core logic (e.g. quiz scoring, input validation).
  - *Integration Tests:* Verify API endpoints and database interactions.
  - *End-to-End Tests:* Use a browser test framework (Playwright or Selenium) to simulate user flows (login, take quiz, etc.).
  - *Security Testing:* Use OWASP ZAP for automated scanning, and conduct manual penetration testing on authentication and file upload flows.\
- **Logging & Observability:** Structured logging of all requests (especially errors) with unique request IDs for tracing. Use a log aggregation (e.g. ELK or Papertrail). Set alerts on critical errors or slow queries.\
- **Documentation:** Maintain up-to-date **developer docs** (architecture diagrams, API docs with OpenAPI/Swagger). All code changes should be reflected in **CHANGELOG.md** and relevant spec docs.\

## 6. Data Model & APIs

### 6.1 Domain Model (Database)

Below is a **conceptual data model** (simplified). Exact schema will be designed in migrations.

- `users` (id, name, email, password_hash, role_id, created_at, profile data...)
- `roles` (id, name) – e.g. “student”, “admin”, “support”
- `subjects` (id, name) – e.g. “Statistics”, “Python”
- `topics` (id, subject_id, name) – e.g. “Probability”, “Regression”
- `books` (id, title, author, subject_id, topic_id, license, file_path, approved_flag, uploaded_by, upload_date)
- `learning_hubs` (id, title, description)
- `hub_lessons` (id, hub_id, title, content_path, order_index)
- `questions` (id, subject_id, topic_id, text, difficulty, explanation)
- `options` (id, question_id, text, is_correct)
- `quizzes` (id, user_id, subject_id, topic_id, created_at, score)
- `quiz_attempts` (id, quiz_id, question_id, chosen_option_id, is_correct)
- `badges` (id, name, description, criteria) and `user_badges` (user_id, badge_id, awarded_date)
- `tickets` (id, user_id, subject, description, status, created_at)
- `notifications` (id, user_id, type, message, read_flag)
- (Plus join tables as needed, e.g. for many-to-many user-course, etc.)

Each table includes **timestamps** (created_at, updated_at) and foreign keys. Use database constraints (unique, not null) to enforce data integrity. Database migrations (e.g. Alembic) will manage schema evolution safely.

### 6.2 API Endpoints (REST)

All API endpoints will require authentication (via session or JWT). Version the API (e.g. `/api/v1/...`).

- **User Auth:** `POST /auth/register`, `/auth/login`, `/auth/logout`, `/auth/forgot-password`\
- **User Profile:** `GET /api/v1/users/me`, `PUT /api/v1/users/me`, `DELETE /api/v1/users/me`\
- **Books:** `GET /api/v1/books` (list/search, with query params), `GET /api/v1/books/{id}`, `POST /api/v1/books` (admin), `DELETE /api/v1/books/{id}` (admin)\
- **Learning Hubs:** `GET /api/v1/hubs`, `/hubs/{id}`, `POST /api/v1/hubs` (admin), `PUT/PATCH` (admin)\
- **Quizzes:** `GET /api/v1/subjects`, `/topics`, `/questions/random?subject=X&topic=Y&count=N`, `POST /api/v1/quizzes/attempt` (submit answers, return score/details), `GET /api/v1/users/me/quizzes` (history).\
- **Notifications:** `GET /api/v1/notifications`, `POST /api/v1/notifications/mark-read`.\
- **Admin:** Namespaced or prefixed routes like `/api/v1/admin/users`, `/admin/reports`.\
- **Support Tickets:** `GET /api/v1/tickets`, `POST /api/v1/tickets` (open), `PUT /api/v1/tickets/{id}` (support update status).\

All APIs must validate input (e.g. via JSON schema) and return clear error codes. Use standard HTTP status codes (200, 400, 401, 403, 404, 500). Rate-limit heavy endpoints (e.g. login, ticket creation) to mitigate abuse.

## 7. Roles & Permissions (RBAC Matrix)

| Role          | Permissions                                                                      |
| ------------- | ------------------------------------------------------------------------------- |
| **Student**   | View/consume content (books, lessons, quizzes); take quizzes; view/edit own profile; submit support tickets; comment/discuss (if enabled). |
| **Moderator** | *All Student permissions,* plus flag/remove inappropriate content (books, comments, questions) and moderate user reports. |
| **Support**   | Manage support tickets; update knowledge base; view limited user info for support. |
| **Admin**     | *All above,* plus approve content uploads, manage quizzes, create Learning Hubs, edit site settings, manage users/roles. |
| **SuperAdmin**| *All Admin permissions,* plus system-level controls (view audit logs, manage admins). |

Each action in the UI (e.g. “Approve Book” button) must check the user’s role on the server side. For example, only Admins see content approval screens. Unauthorized access attempts return 403 Forbidden.

*Roman Urdu:* *Har user role ka apna ehsas-e-zimmadari ka daira hai (Content Moderator sirf material ko review karega; Support sirf users ke sawaalat ka jawab dega; Admin sab kuch sambhalega).*

## 8. Non-Functional Requirements (continued)

- **Scalability:** The system is containerized (e.g. Docker) and can scale horizontally. Use managed services when possible (e.g. TiDB cluster on cloud, Cloudflare CDN). Plan for growing from dozens to tens of thousands of monthly active users.\
- **Reliability:** Follow the release checklist: all critical tests must pass; no known severe bugs; backups verified. Have a rollback strategy (e.g. previous DB backup/ code release) before any deployment. Keep **CHANGELOG.md** updated.\
- **Maintainability:** Code adheres to style guides (PEP8 for Python). Write docstrings and inline comments. Keep business logic in Python modules (no SQL in templates). Frontend uses Bootstrap or Tailwind for consistent design (as per design system).\
- **Resource Limits:** Impose reasonable limits to protect service (e.g. max upload 50MB PDF, max pages preview per request).\
- **Observability:** Use monitoring dashboards (Google Analytics for user metrics; a tool like Grafana/Prometheus for server metrics). Log exceptions (e.g. via Sentry).\

## 9. Release Gates & Acceptance Criteria

Before marking any phase as complete, ensure:

- **Functionality:** All core user flows work end-to-end (login → library → view resource; take quiz → see result; admin approve content; etc.).\
- **Security:** No high-severity OWASP issues remain. Automated security scans clean or documented false positives.\
- **Performance:** Meets Core Web Vitals targets【17†L149-L157】 for key pages (Home, Library listing, Quiz page). Page load times are acceptable on 3G.\
- **Accessibility:** All pages pass basic WCAG AA checks (e.g. Lighthouse audits, focus order, contrast).\
- **Compliance:** Ad slots placed per policy (not on quiz answer buttons; not incentivized). Privacy policy published. Terms of Service in place. DMCA takedown procedure documented.\
- **SEO:** Google Search Console shows no indexation errors; organic keywords are ranking. Content pages have unique titles/descriptions.\
- **Content Quality:** Initial content is verified (no dead links, correct facts). Minimal viable question bank (e.g. 100 questions in key topics) is ready.\
- **Testing:** Unit test coverage above target (e.g. 80%). Critical error rate near zero. All staging bugs fixed.\

## 10. Roadmap (2026–2030)

Historical research schedule. Its phase identifiers, dates, redesign status and premium-services idea are superseded by [PHASES.md](PHASES.md) and the ads-only constitution.

Below is a **phased development plan**. Early phases focus on stability and core features; later phases add new capabilities and scale up.

| Phase | Timeline       | Goals and Deliverables |
|:-----:|:--------------:|------------------------|
| **0** | Nov–Dec 2026   | **UI/UX Redesign (Complete)** – Finalize the new site design (public, admin, support) per provided references. Perform usability review. |
| **1** | Dec 2026       | **Stabilization** – Audit current code (security, DB, performance). Fix critical bugs. Ensure all existing features (library, login, quizzes) work with new UI. |
| **2** | Jan 2027       | **Documentation & Testing** – Write comprehensive design docs (architecture, DB schema, API specs). Set up automated tests and CI/CD. Harden auth and file upload flows. |
| **3** | Feb–Mar 2027   | **Synapse Integration** – Merge Synapse quiz engine into DocoDive (Flask blueprint). Build question bank tables and interfaces. Deploy initial subject quizzes. |
| **4** | Apr 2027       | **Learning Hubs Launch** – Implement first complete learning path (e.g. “Introduction to Programming”). Include lessons and linked quizzes. Enable dashboard progress tracking. |
| **5** | May 2027       | **Student Analytics** – Enhance user dashboard with detailed analytics (charts of scores, topic mastery). Implement basic recommendation of weak topics. |
| **6** | Jun 2027       | **Content Creation & SEO** – Publish original educational articles and tutorials. Implement SEO improvements (sitemaps, meta tags). Begin content marketing (university outreach). |
| **7** | Jul–Aug 2027   | **Performance & Monitoring** – Optimize site speed (images, caching). Monitor Core Web Vitals; address bottlenecks. Ensure mobile responsiveness and accessibility compliance. |
| **8** | Sep 2027       | **AdSense & Monetization** – Prepare site for ad serving (privacy policy, ads.txt). Apply for Google AdSense. Integrate ad placements. Monitor initial ad revenue (if approved). |
| **9** | Oct–Dec 2027   | **User Growth** – Target 5,000 monthly active users in KP universities. Ramp up marketing (social media, campus events). Collect user feedback for improvements. |
| **10**| 2028 Q1        | **Courses & Certification** – Develop more learning hubs (e.g. Data Science Basics). Introduce simple course completion certificates or badges. |
| **11**| 2028 Q2        | **Community Features** – Add forums or Q&A sections. Implement user-submitted questions (with moderation). Launch leaderboards. |
| **12**| 2028 Q3        | **CodeLab MVP** – Introduce programming exercises (static examples and solutions). Prepare backend for live code execution (planning sandbox architecture). |
| **13**| 2028 Q4        | **AI Integrations (Phase 1)** – Experiment with AI tools: e.g. use an LLM API to generate solution explanations for practice problems. Continue expanding content and question bank. |
| **14**| 2029 Q1        | **Internationalization (Urdu)** – Translate UI and key content into Urdu. Support RTL layout. Begin outreach to Urdu-medium institutions. |
| **15**| 2029 Q2        | **Mobile App Prep** – Based on web success, consider Progressive Web App (PWA) features or official mobile apps. |
| **16**| 2029 Q3        | **AI Tutor & Recommendations** – Enhance personalization: e.g. recommend next courses using simple ML on usage data. Possibly launch a chatbot FAQ helper. |
| **17**| 2029 Q4        | **Platform Scaling** – Ensure infrastructure scales: add load balancers, more DB replicas. Achieve 99.9% uptime. |
| **18**| 2030 Q1        | **Advanced CodeLab** – Launch secure code execution (e.g. via container sandbox). Offer real-time feedback on coding exercises. |
| **19**| 2030 Q2        | **Enterprise Partnerships** – Explore collaborations with educational institutions or edtech incubators. Potentially offer site customization for partner schools. |
| **20**| 2030 Q3        | **Data-Driven Growth** – Use analytics (and possibly ads income) to reinvest. Develop premium services for organizations (if aligned with mission). |
| **21**| 2030 Q4        | **Global Expansion** – Aim for a global audience. Add more languages and international content. Optimize site for global SEO. |
| **22**| 2031+         | **Continuous Improvement** – Gather user data to refine features (e.g. adapt quizzes, add VR/AR lessons, etc.). Continue A/B testing for best UX. |

Each phase has specific acceptance criteria (functional completeness, testing passed). Phases overlap as needed, but **do not skip security, performance, or core stability** in early phases.\

*Roman Urdu:* *Har phase mein hamara maqsad yehi hai ke naye features stable aur secure taur par release hon. Pehle hum core functionality ko mazboot karenge, phir achi content aur audience banayenge, phir advanced features (AI, coding) add karenge.*

## 11. Project Structure Audit & Migration Plan

Historical inferred structure. Use the verified [source map](PROJECT_STRUCTURE.md) and [architecture](ARCHITECTURE.md) for current work. The draft below grants no reorganization or migration authority.

**Existing Structure (Inferred):** Based on the UI references and technology stack, DocoDive likely has a Flask app with separate sections for the public site, an admin interface, and support interface. The Synapse quiz was initially a static frontend. Without the code, we assume typical Flask layout:

```
DocoDive-Library/
├── app.py (or main.py)            # Flask application entrypoint
├── requirements.txt               # Python dependencies
├── config.py / .env              # Configuration (DB URI, secrets)
├── /static/                      # Static assets (CSS, JS, images)
├── /templates/                   # Jinja2 HTML templates
│   ├── base.html, index.html, ...
│   └── synapse/ (for quiz pages)
├── /static/synapse/              # Synapse-specific JS/CSS
├── /modules/ or /blueprints/      # (Inferred) where Synapse and other modules reside
│   ├── synapse/
│   │   ├── __init__.py, routes.py, models.py, etc.
│   ├── auth/
│   ├── library/
│   ├── admin/
│   └── support/
├── /docs/                        # Documentation (to add)
├── /tests/                       # Automated tests (to add)
└── /data/ (possibly)             # Stored files (or external like R2)
```

**Recommended Target Structure:** We should **avoid drastic rewrites**. Proposed minimal reorganization:

```
DocoDive-Library/
├── app.py (Flask app factory)
├── config.py                     # Config (secrets via env)
├── requirements.txt
├── docs/                         # Design docs, PRD.md, etc.
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   ├── API.md
│   └── ...
├── CHANGELOG.md
├── tests/                        # Pytest tests
│   └── ...
├── static/                       # Public assets
│   ├── css/
│   ├── js/
│   ├── images/
│   └── ...
├── templates/                    # Jinja2 templates
│   ├── layouts/                  # Base templates
│   ├── public/                   # Public site pages
│   ├── synapse/                  # Synapse quiz pages
│   ├── admin/                    # Admin panel templates
│   └── support/                  # Support portal templates
├── modules/                      # Flask blueprints or modules
│   ├── auth/ (login/register)
│   ├── library/ (book pages, search)
│   ├── learning_hubs/
│   ├── synapse/ (quizzes)
│   ├── admin/ (admin routes)
│   └── support/ (support routes)
└── migrations/ (for DB schema changes)
```

- **Moves/Changes:** If currently all templates are in one folder, split them (as above) so public/admin/support UIs are separate. Move Synapse HTML/JS into `/modules/synapse`. Use Flask Blueprints (`modules`) to register routes (`/synapse`, `/admin`, etc.)【12†L4-L12】.\
- **Safety:** Do not delete existing code. Changes should be additive (e.g. adding `modules/` and copying code into new structure). Use Git branches to manage migration.\
- **Rollback:** Maintain version control tags. Before database migrations, back up the TiDB database. Use migration scripts (Alembic) that can downgrade if needed.\
- **URLs:** Preserve all existing public URLs (or 301-redirect any renamed ones). For example, if the homepage was `/`, keep it. If an old book link was `/book?id=123`, either keep or redirect to `/books/123`.\
- **SEO Preservation:** Ensure old SEO metadata (titles, headings) are ported over. Add canonical tags if any URL structure changes.\
- **Data Preservation:** Migrate all user and content data exactly. If new schema fields are added, populate default values.\
- **Integration:** After file structure changes, run full regression tests (existing and new) to verify nothing broke. Focus on critical flows: login, content browse, quiz take.

> *Note:* Above structure is inferred (no file tree was accessible). Some file paths/names may differ in reality. Actual refactoring should be based on the code. The goal is clarity and modularity without touching the core stack (Flask, TiDB, R2 remain).

## 12. Gaps, Unknowns and Open Questions

- **Repository Access:** We did not inspect the actual codebase. The above architecture and structure are *inferred* from UI references and prior descriptions. Verification needed by reviewing the repository.\
- **Technology Versions:** Exact Python, Flask, database versions are unknown. We assume latest stable releases. Update libraries to current versions for security patches.\
- **Third-Party Services:** The project uses Cloudflare R2 and Brevo (for emails, as per context). Confirm current setup and costs. Ensure backup for email configs.\
- **Deployment Environment:** Unclear if using Render.com (as the live site suggests on Render domain) or own servers. Plan for container-based deployment (e.g. Docker on cloud VM/cluster).\
- **Testing Coverage:** Unknown if existing tests exist. Likely initial code has little automated tests. We must create them from scratch.\
- **Question Quantity:** The size and coverage of the quiz bank are unknown. We should audit content quantity: number of questions per subject, completeness.\
- **AdSense Approval:** We assume approval is not yet obtained (not mentioned). Getting AdSense may take time; the ads-based model relies on it but initial development should not assume ad revenue.\
- **Future Features:** Some items (AI tutor, adaptive learning, voice/video labs) are aspirational and depend on feasibility studies and funding. They are outside the MVP scope.

*Roman Urdu:* *Yeh analysis *fiktah* nahin hai – jin cheezon ka hume yaqeen hai woh likhi gayi hai, baqi andaza hai. Jaise ke code structure aur nukta nazar nazil tasavvur ki bunyaad par bataya gaya hai. Phase planning functional poori kernay ke baad hi agay barhaygi.*

## Advanced Engagement, Achievements and Account Lifecycle · 29 November 2026

**Status: Proposed.** The owner authorized specification and roadmap integration. Approval to implement schema, event capture, publication/privacy rules, retention changes or new staff permissions is separate. The existing 43-board scope and local U01/U02/U16 checkpoint remain independent. The historical §10 premium-services suggestion is superseded by the ads-only product rule. Educational access, badges and fair competition stay free. Keep the [canonical phase sequence](PHASES.md#advanced-engagement-dependency-plan) and [current public reference order](PUBLIC_REFERENCE_ROADMAP.md).

### Outcomes and participation

| User | Proposed outcome | Acceptance |
| --- | --- | --- |
| Reader who uses the library or Learning Hubs | Keep private progress, track the next achievable goal and see verified milestones | Supported records have documented units and provenance. Missing or not-yet-tracked history is shown as such. No reward gates reading or lessons. |
| Contributor | See eligible submissions become published contributions, receive recognition once and share an optional portfolio | Publication and rights checks precede credit. Drafts, rejected, removed and private books cannot appear publicly. Staff review delay cannot cost the learner a streak. |
| Reader choosing to compete | Compare like-for-like metrics and see an eligible position or an opt-in entry | Shared rank ties are visible. Participation and each public summary are voluntary. Withdrawal affects public caches as well as fresh requests. |
| Reader leaving DocoDive | Understand consequences, submit securely, check status and restore within the disclosed policy | Deletion feedback is optional in the proposed journey. Protected access ends at request commit. Status access remains possible through distinct restricted verification. |
| Studio reviewer and Support member | Resolve lifecycle and integrity cases using existing separation and accountable decisions | Sensitive work uses approved server-side grants and committed audit records. Support handles existing tickets and escalation only. |

### Account deletion journey and A13

The current `account_lifecycle.py` implements `requested`, `approved`, `restored`, `cancelled` and `deleted`. The server accepts the email challenge and creates the request together, invalidates sessions, and starts the restoration window at **request commit + 15 days**, in UTC. `delete_due` requires Studio approval and a deadline at or before current time. Approval after day 15 makes an eligible request due on the next run. Successful sign-in before the deadline restores a pending account and issues a fresh session. The current receipt is scoped to the browser's server-recognized session receipt. The current implementation requires a 10–2,000-character reason. `deleted` records committed database deletion, after which the deletion archive expires 30 days from `deleted_at`. Restored/cancelled request rows are purged based on the request date. Source shows account-row removal and cleared `documents.uploaded_by`; it gives no proof of corresponding R2, backup or provider erasure.

| Stage | Actor and authorized transition | Data effect and reader feedback |
| --- | --- | --- |
| 1. Settings entry | Reader or authorized self-service owner opens U01. Keep protected staff accounts in the role transfer/revocation route. | Expose the destructive entry with a short description and an accessible Cancel. |
| 2. Consequences | Intended owner reads preflight, with a separate Help route. | Identify removal of profile/avatar, favorites, download-link history, recorded learning, practice, badges, XP, streaks, ranking, preferences and applicable community data. Explain shared or lawfully retained published books, attribution, retention and device-only browser data separately. Export is an owner decision requiring an owned, short-lived and audited delivery channel. |
| 3. Feedback | Reader can skip, choose an optional category or submit bounded free text. | Keep feedback private and purpose-limited, outside public/audit payloads. Harmonize reader routes and service validation before enabling this new policy. |
| 4. Identity proof | Issue the existing deletion-purpose email challenge to the masked registered address. Verification-pending is an expiring challenge, not an account state. | Existing five-minute lifetime, three-attempt limit, 60-second resend spacing, five sends/hour and replacement rules remain. Handle expired, exhausted, issuance failure and lost browser binding with generic feedback and a fresh challenge. |
| 5. Final confirmation | Reader reviews active policy, actual or calculated UTC deadline, applicable archive period and sign-out. Native Cancel remains reversible. | On a valid code, recheck staff protection and commit one request, OTP consumption, revocation and mail enqueue atomically. Duplicate confirmation returns the settled outcome. |
| 6. Receipt | Browser session receipt opens only protected status. Reissue for another device only via a separately approved, purpose-bound challenge to the stored address, consistent public response and limited receipt session. | Show opaque reference, submitted time, state, deadline and next action. Codes and IDs supplied in URLs never serve as authorization. No full email, staff notes or reading history. |
| 7. Pending and approval | A13 authorized Studio admin may approve/cancel expected state under lock with audit. Derived overdue flag at deadline; actual status remains requested until decision. | Reader session invalidated, new activity/reward writes blocked and public ranking/portfolio visibility withdrawn as soon as deletion commits. Status session is read-only and does not restore access. |
| 8. Restore or cancel | Explicitly disclose current restore-by-sign-in contract. A future deliberate restore choice needs approval and fresh identity proof before deadline; a valid Studio cancellation has separate authority. | Eligibility, deadline, protected role and current state rechecked in the same transaction. Rebuild eligible public views only after opted-in preferences are re-evaluated. Older sessions remain revoked; prior valid private progress survives the grace period. |
| 9. SQL deletion, cleanup and archive | Existing approved maintenance acquires request then user lock. Proposed job records SQL completion and independently tracks authorized object/provider/cache tasks. | Detach published attribution and preserve shared, lawful content. Retry cleanup separately with no secrets or unnecessary PII. A pending/failed cleanup has a derived receipt state. Only confirmed components can be described as erased. Show the remaining archive/backup policy independently of erasure progress. |

**Overdue resolution remains blocked on E2.** The November 29 draft proposed a day-7 reminder, day-12 escalation and day-30 auto-cancellation. Preserve that proposal as decision history. A fixed cancellation solely for staff delay would require the reader to resubmit a valid request and is no longer the recommended default. Compare accountable escalation (named owner, reason, due date and private status), continued processing with reviewed constraints, and documented lawful exceptions with notice or review where applicable. The restoration deadline and post-deletion archive have different clocks. Keep the current required reason, approval, race control and legacy terms pending a policy and legal review decision. Never approve irreversible deletion automatically.

A13 proposes status/deadline filters, safe deadline markers, verification outcome, evidence timeline, restoration eligibility, SQL versus object cleanup status and permission-checked retry. No new bulk erasure, manual data export or permanent-deletion control. Use branch and stale-state tests at the exact deadline, concurrent approval vs restoration/cancellation, partial object cleanup, retry and receipt expiry. See [privacy and lifecycle security](../SECURITY.md#advanced-engagement-threat-model) and [layout](LAYOUT.md#advanced-engagement-screen-specifications).

### Verified awards and contribution eligibility

The [complete 60-badge catalogue](ACHIEVEMENT_CATALOG.md) defines per-badge IDs, rules, thresholds, artwork, visibility, correction and acceptance. Proposed tiers are **Bronze/Foundation**, **Silver/Intermediate**, **Gold/Advanced**, **Platinum/Expert**, **Diamond/Elite** and **Legendary/Exceptional**. Qualitative difficulty is separate from rarity measured on actual eligible users. Existing derived badges and explicit featured selection are preserved as legacy recognition. Do not label prior inferred unlock times as award dates.

The nine contribution thresholds are **1, 5, 15, 30, 50, 100, 250, 500 and 1,000** distinct eligible works. A verified actor-attribution relation, documented distribution rights, approved publication and duplicate review are prerequisites. Canonical contribution identity survives resubmission, file replacement, repeat approval, format variants and holding-period changes. A revision or claimed ISBN alone is insufficient proof of uniqueness. Later withdrawal or rights expiry removes the current public count and rank. Routine valid historical awards can remain privately under policy. Invalid, duplicate or fraudulent awards can be reversed by a reviewed append-only correction. A repeat approval of the same eligible identity restores eligibility when supported and never sends another first-credit notice. Admin-created documents without verified reader attribution earn no reader credit. Review quality and moderation capacity before activating 250/500/1,000 milestones. Upload count alone is unsuitable.

### Streaks, XP and levels

Proposed v1 streak records distinct qualifying **UTC** calendar days using server UTC event time and unique user/day. Current streak runs through today or yesterday while today is open. Longest is the maximum verified run. Show total active days, last day, today's state, seven-day summary, next threshold and bounded month/year history. Use locale formatting, including UTC labels on calendar days. This initial UTC policy avoids DST or account settings changing past eligibility. An optional later IANA zone change takes effect only prospectively after cooldown, pins the server-verified day and zone on each event, and tests midnight, missing/repeated hours and attempts to count both zones.

Qualify verified distinct reading opens, completed lessons and eligible exercise completions when their sources are ready. Refresh, sign-in, homepage visits, download starts and browser-only checkboxes do not qualify. Asynchronous approval rewards contributions in its own score; it cannot create or break a v1 streak. If owner later allows contribution activity to qualify, use the original committed submission day with an approved bounded correction window, never reviewer latency. Server retry always preserves original event time. Late verified events can repair mutable summaries within a proposed seven-day reconciliation window, with older corrections reviewed and visible. Device-only/offline activity earns credit after eligible server confirmation. A missed day ends the current run and preserves earned milestones and XP. Account restriction stops new events, restores only actual retained history, and excludes deleted identities. Proposed eight thresholds are **3, 7, 14, 30, 60, 90, 180 and 365** consecutive days. Optional rest day deferred. A possible later design allows one earned rest day per trailing 30 days, one in reserve, none on consecutive days, separate “maintained” state and no XP, active-day count or streak-badge credit on the rest day. Requires owner approval and replay/timezone safeguards. Free only, no urgency or loss messaging.

| Server-qualified activity | Proposed XP | Suggested limit and fairness |
| --- | ---: | --- |
| First eligible authorized open of a distinct approved book | 2 | One per reader and book identity, up to five per UTC day. Copy says open, never book completion. |
| Verified distinct lesson completion | 10 | One per stable lesson identity, up to five per day. |
| Verified distinct eligible practice completion | 15 | One per stable exercise identity, up to five per day. Retakes remain learning-only. |
| Eligible meaningful Community contribution | 5 | One per eligible contribution identity, up to two daily, after moderation qualification. |
| Eligible approved unique book contribution | 100 | One per approved contributor/work identity. Proposed three rewarded approvals per user/day with deterministic overflow queued for review. No incentive to bypass rights or review quality. |

Check skew before rollout. At 50 XP/week a non-contributor takes 32 weeks to reach Level 5 and 162 weeks to reach Level 10; at 100 XP/week those are 16 and 81 weeks. One 100-XP credit reaches Level 2. Track learning and contribution caps separately, keep Knowledge XP private by default, and rank categories by their own units. Owner must approve actual weights and caps. Existing legacy points remain separate with no conversion.

Use integer XP and versioned `100 × (L−1)²` minimum values: L1 0, L2 100, L5 1,600, L10 8,100, L20 36,100, L50 240,100. Use integer arithmetic including safe thresholds and explicit empty/zero states. Titles at L1 Learning Student, L3 Knowledge Explorer (400), L5 Advanced Scholar (1,600), L10 Knowledge Champion (8,100), L20 Knowledge Master (36,100), L35 Elite Scholar (115,600) and L50 DocoDive Legend (240,100). Version future bands and present an opt-in migration decision rather than silently downgrading existing levels. Level UI shows earned XP, goal, rule and last meaningful awards. A confirmed reversal can lower current XP and derived level with an explanation. Previously valid long-term achievement records remain unless correction invalidates their evidence.

### Profile, competition, dashboard and communication

- **U16** order is banner/avatar, display identity, bio, opted-in level/summary, up to three ordered featured earned badges, authorized contribution ranking, **Contributed Books immediately below ranking**, other authorized achievements. Show only enabled signals. Owner can reorder with Move up/down, see selection and remove it. Earned date stays private by default. Contribution cards use real cover/title/author/category/language, ratings, available approved publication facts, authorized attribution and existing Details/Preview. Use a bounded shelf and owner-authorized View All with filters only once justified. Private upload states stay in My Uploads.
- **U06** categories score distinct approved unique books, verified lesson completions, verified correct eligible practice completions and moderated meaningful posts/reviews/replies separately. Offer week (Monday UTC), month, year and all time; credit books at first eligible publication in UTC. Show current and monthly/all-time contribution position when available. Equal scores share competition ranks (1, 2, 2, 4), with opaque stable ordering in each tie. Use snapshot-scoped cursor pagination, freshness timestamp and same-snapshot current user lookup. Unshare on opt-out, protected state or invalidation before delivery. No rank if no eligible data. Movement requires matched comparable prior snapshots. A podium can hold fewer than three qualifying members and must represent ties faithfully.
- **U09** shows available, locked, in progress, earned, featured, retired and unavailable states; actual totals, next milestone, search, category/tier filters, sort and category progress. Detail shows rule version, requirement, current/remaining amount where authorized, earned date if known, eligible action and reason for disabled earning. Reuse the existing legacy badge preference until explicit mapping. Do not show a percentage for unavailable or unknown data.
- **U10** keeps saved books and recorded download-link history; adds verified learning/practice aggregates, XP/level, streak/calendar, earned/next badges, own contribution status and useful recommendations. Return direct learning path links only when authoritative. Range defaults to current month, with year capped to 366 days and a text alternative. Learning tracking start, older browser-only progress and empty periods are distinct.
- **U18–U21** retain the current lessons, question banks and client practice. Future verified completion uses a stable lesson or exercise revision and server acceptance, including topic/path completion over a versioned required set. Current browser score or visit cannot grant credit. Recommendations may use entitled verified summaries and catalogue links. Synapse, CodeLab and AI remain separately gated.
- **U14/U15** reuse private inbox and existing outbox/consent for committed badge, level, streak, learning-path and contribution milestones. Reuse existing approval notice and combine same-source awards where practical. Optional weekly progress is a distinct opt-in, quiet-by-default channel. Bound notification volume, honor disable/unsubscribe and preserve endpoint ownership/cache protections. No repeated polling, guilt prompts or compulsory ranking.
- **Admin Studio** proposes scoped definition/version review, award evidence and invalidation, contribution-integrity review, ranking snapshot health, streak/XP correction, failed-processing retry and privacy-preserving aggregates (awards by tier, eligible contributors, completions, valid XP, participation and milestones). Corrections use a reason and committed history. Owner approval is needed for each new grant. Support stays within standard escalation without live ledger or private analytics access.

### Required owner decisions

Approve or revise the lifecycle deadlines, optional feedback, archive and cleanup wording, status re-verification and treatment of old requests. Approve public defaults, historic credit and correction policy, contributor provenance/quality rules, cap and rarity policy, event retention, consent and any distinct Studio privileges. Approve separate implementation, migrations, staging and eventual release under [PHASES](PHASES.md#advanced-engagement-dependency-plan). Current reference work retains its own verification gates.

## 13. Key Takeaways (Roman Urdu)

- **Daayra aur Infrastructure:** DocoDive ek Flask-based web app hai, jisme library (books) aur quiz modules hain. Hum system ko modular banayenge – public site, admin panel, aur support workspace alag sections honge. (Stack: Python/Flask, TiDB/MySQL, Cloudflare R2, Bootstrap/JS for frontend.)\
- **Maqsad (Mission):** Free aur ad-supported platform jahan students poora syllabus parh saken, practice kar saken, aur apni kamzori dekhen. Ads se hi running cost aayegi; isliye Google AdSense policies puri karni hongi【10†L176-L184】.\
- **User Experience:** Design modern aur responsive hogi (mobile-friendly per WCAG guidelines【17†L149-L157】). Har feature – library search, course modules, quiz taking, dashboard – seamlessly integrate hongi.\
- **Safety:** Bahut sakhti se OWASP security standards follow hongay【12†L4-L12】. File upload aur quiz inputs validate honge【4†L220-L228】. RBAC har operation par lagu hoga (sirf admin hi content approve karega).\
- **Content & Community:** Start me English me content. Future me Urdu support add kareinge. User engagement ke liye forums/leaderboards/add content (with moderation) consider karenge.\
- **SLOs & Growth:** Load times optimize karnay par zor deyenge (LCP 2.5s target【17†L149-L157】). Pehle KP ke colleges target hain (first 5k users), phir Pakistan, phir global. Har phase me tests pass honi chahiye.\

**Overall:** DocoDive ek scalable, secure educational ecosystem banega – jisme app development, data analysis, UI/UX sab aik saath honge. Ye PRD roadmap aur specs provide karta hai taake team ek dam begin se end tak systematically kaam kar sake.
