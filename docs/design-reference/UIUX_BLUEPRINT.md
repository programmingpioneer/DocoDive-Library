# DocoDive UI/UX Ka Naya Naksha (Blueprint)

**Notes:** Yeh blueprint DocoDive ke sab pages aur components ke liye step-by-step layout, design tokens, responsive behavior, aur accessibility rules define karta hai. Har cheez modern minimalism + editorial design + limited bento grid ke style mein hai. Hum existing approved redesign aur technology stack ko preserve karte huay isay apply karenge. Khuli links aur citations authority sources se liye gaye hain jahan zaroori hua.

## 1. Public/Student Website — Structure aur Navigation

1. **Global Navigation:** Har page par top bar mein **ProgrammingPioneer** logo (left) aur right side par login/register aur user menu (profile, logout) honi chahiye. Below navigation, ek second-level nav rakho: **Learning Hubs**, **Categories**, **All Books**, **Reader Reviews**, **Community (Leaderboard, Suggestions)**. Ye links har page consistent rahenge (WCAG 2.2 compliant aria labels ke saath【15†L193-L200】). Mobile par hamburger menu use karo jisme ye items reorder hon.

2. **Footer:** Har page bottom mein footer mein **About DocoDive**, **Support/Contact**, **Privacy/Cookie Policy**, **Copyright Policy**, **Terms of Service**, **Accessibility Statement** jaise links ho. Yahan minimal style mein light background aur subtle top border ho.

> **Accessibility:** Keyboard se saare nav items reachable hone chahiye. Focus ring visible hona chahiye. Contrast ratios WCAG 2.2 AA standard (4.5:1 text pe) maintain karein【15†L193-L200】.

### 1.1 Homepage (Landing Page)

- **Hero Section:** Page top par ek full-width hero section jahan pe tagline ho. Example:

  > **Discover Knowledge. Build Your Future.**\
  > "Free books, learning paths and intelligent assessments."\

  Hero ke niche search bar center align karo (icon + placeholder text: “Search by title or author…”【9†L39-L47】). Search box mein category filter dropdown (“All Subjects / Python / ...”) add kar sakte ho, jaisa Carbon design search scope filter recommend karta hai【17†L125-L133】.

- **Featured Content:** Hero ke baad do-column ya carousel layout—left mein **Book of the Day** ya **Featured Hub**, right mein **Quick Links** (e.g. top categories, latest news). Book of the Day ek bada card ho jisme cover, title, category tag aur “View Details” button ho.

- **Browse by Category:** Phir ek section jisme categories grid ho (jaise **Browse by Book Types** in existing site【9†L51-L59】). Har category card mein icon/illustration + subject name + item count. Cards ko consistent border-radius (12px) aur subtle shadow do.

- **New Arrivals / Editor’s Picks:** Ek grid ya carousel section with newest books. Har card me **book cover**, **category label**, **title** (H4), **author**, **rating (stars)**, **Free** tag aur **View Details** button hona chahiye. Yeh cards Modern Minimalist style me hon (seedhi lines, readable text, H4 semibold, metadata smaller【13†L57-L64】). Hover par card slightly lift ya shadow highlight ho, touch-friendly for mobile.

- **Learning Hubs Preview:** Homepage par ek choti section me kuch popular hubs dikhayen, jaise Python, Web Dev etc (in references first page, “Choose your next learning path”【9†L6-L15】). Har hub ko card ya tile jese dikhayen, with icon and short title.

- **Footer Call-to-Action:** Homepage ke end par “Join the Community” ya “Start Learning Now” jese CTAs, minimal styling (outline buttons) rakhein.

> **Design Tips:** Minimalist hero section se user focus search pe rahega【13†L57-L64】. Content hierarchy clear honi chahiye: headings me Montserrat/Inter bold, body text regular Inter 16px【15†L129-L134】. Buttons primary color (#2563EB) fill with white text, secondary buttons white/bg-blue border. Icons (Lucide) 24px stroke-2 consistency【21†L78-L85】. Backgrounds off-white (#F8FAFC) aur white surfaces (#FFFFFF) use karo.

### 1.2 Digital Library / Book Discovery

- **Layout:** Library page (All Books) me do panes: left sidebar filters, right main content. Sidebar me **Subject filters** (list of categories with counts), **Difficulty Level**, **Language**, **Publisher** etc. (initially sirf Subject filter zaruri). Filter labels bold / semibold, checkboxes or dropdowns with clear labels. Ensure labels for inputs for accessibility【15†L193-L200】.

- **Search Bar:** Above results, second search input (scope = library) with placeholder. Urlda or path `/books` me search box.

- **Book Results:** Grid of book cards (sided uniform). 3-4 cards per row on desktop, 2 per row tablet, 1 per row mobile (responsive breakpoints). Each card same as homepage new arrival cards: cover (4:3 ratio), category tag (e.g. “Python”), title (H4), author, rating (stars or numeric) and **View Details** button. Also **Add to Favorites** icon button overlay on cover corner. Ensure button text / icons have hover, focus, disabled states defined.

- **Sorting/Pagination:** Top of results, show total count and sort-by dropdown (e.g. “Sort by: Latest, Popular, Title”). Below results, pagination controls or infinite scroll with “Load more”. Pagination: page numbers with current highlighted (accessibility via aria-labels), Next/Prev buttons.

- **Empty/Loading States:** If no results, show friendly message & suggestions (like “No books found. Try different keywords!”). While fetching, show skeleton cards or spinner (WCAG-friendly text “Loading…”).

> **UX:** Search field should not have separate label (icon+placeholder enough) as Carbon advises【17†L125-L133】. Filters should collapse on mobile. Use consistent spacing (8px grid)【15†L129-L134】. Keep UI uncluttered: har section title H3, spacing between cards consistent.
  - *Citation:* Carbon guideline “Don’t include label for search fields” suggests relying on placeholder【17†L125-L133】, so use icon+placeholder approach.

### 1.3 Book Detail Page

- **Breadcrumbs:** Top: “Home > [Category] > [Book Title]” for context.

- **Layout:** Two columns on desktop: Left (35%) book cover image, Right (65%) book info. On mobile, single column cover then details.

- **Cover & Info:** Left side: cover image (full). Under image, buttons: **Download PDF** (primary), **Add to Library** (secondary), **Favorite** (icon). Right side: Title (H1, 32px), Subtitle (if any), Author, Category tags. Then **rating & reviews summary** (e.g. ★★★★★ 4.8 from 120 reviews). Use fill or outline stars (accessible alt text).

- **Description & Details:** Under title, “About this Book” section with body text (Inter 16px). Then metadata list: Publisher, Year, Pages, Language, etc. Each field in two-column table or flex list for readability.

- **Actions & Learning:** If book part of a Learning Hub, show link “Go to [Course Name] Learning Path”. Otherwise hide.

- **Related Books:** At bottom, carousel or grid of “Related books” (based on category). Cards similar to library.

- **Accessibility:** Ensure text alternative for cover image. Contrast: text on white bg meets 4.5:1.

> *Design Rationale:* Editorial layout (clear hierarchy for reading)【13†L57-L64】. Use serif or sans-serif (Inter) consistently. Primary CTA (“Download”) prominent blue. Secondary ghost button (transparent) for others. All interactions (hover, focus) should give feedback (e.g. slight elevation on card hover).

### 1.4 PDF Reader

- **Layout:** Full-screen reader. Hide main nav; show a minimal top bar with back arrow (“← Library”), title, and close. Bottom/top toolbar with essential controls (zoom, scroll, page number). Main content: PDF pages in a scroll view or horizontal with paginated control.

- **Reading Mode:** Focus on content. Use simple gray background for page margin. Show current page number with total. Provide **download** icon and **open in browser** icon.

- **Dark Mode:** Allow theme; background dark, page off-white, text black (#101828 on white gives good contrast【15†L193-L200】). Ensure no UI elements violate contrast in dark mode (white icons on dark).

- **Accessibility:** Screen reader not applicable to PDF content, but controls have aria-labels. Keyboard shortcuts (arrow keys for page).

### 1.5 Learning Hubs (Courses)

- **Hubs List:** Page `/hubs` listing all learning paths (e.g. Python, Web Dev). Grid of cards: each card with background image/icon, title, short description, “Begin Course” button. Use editorial headings (H2) and body text.

- **Hub Detail:** Example `/hubs/python-zero-hero`: left sidebar (sticky) with list of chapters/topics (collapsible menus). Right main: active lesson content. Each lesson page: title, media (video/image), text content, examples, etc.

- **Content Layout:** Editorial — wide readable text, larger headings, code snippets in monospace block (JetBrains Mono). Tips/notes callouts in colored boxes (e.g. pale yellow). Practice questions embedded via Synapse (see below).

- **Progress:** Show user progress bar (e.g. “65% completed”) at top or sidebar. Use a progress bar component (blue fill on gray track, 4px high).

### 1.6 Synapse Quizzes / Assessments

- **Entry:** When user clicks quiz (e.g. “Start Quiz”), show interstitial “Instructions” page, then questions.

- **Quiz Layout:** Distraction-free: one question per screen or all question on one page if short. Question text (H3 or H4), answer options as radio buttons or checkboxes styled as large selectable cards. Use minimal color: white background, black text, blue highlight for selection. “Submit” button disabled until answer chosen.

- **Timer:** If timed exam, place timer clearly at top (small red text).

- **Feedback:** After submission, immediate feedback: show correct answers highlight (green), explanations under each. User’s answer highlight color-coded (green/red). Possibly show a summary page with score.

- **Accessibility:** Use proper form markup (fieldset/legend for MCQs). Ensure focus trap within quiz until end or navigation.

> *Grid Layout for Dashboard:* Student’s **Performance Dashboard** (example: `/dashboard`) can use Bento Grid: Several cards of varying sizes. For instance, a wide card for “Quiz History” chart, two smaller cards “Books Saved” and “Learning Streak”, etc【15†L129-L134】. But avoid complex shapes; keep to simple grid. Cards with metrics (e.g. "Total Points", "Quizzes Completed").

### 1.7 Student Profile & Dashboard

- **Overview:** After login, user lands on Dashboard. Show greeting (“Hello, [Name]!”), key stats (e.g. points, badges). Use card widgets (modern SaaS style) for stats.

- **My Library:** Accessible from nav. List of user’s saved books with covers and progress. Modeled like Apple Books library.

- **Achievements:** Show list of badges/earned certifications as icons.

- **Settings:** Profile settings page under user menu. Simple form (Modern minimal style). Fields: Name, Email (read-only), Password (change), Preferences (theme, language). Submit buttons consistent.

### 1.8 Community Pages

- **Leaderboard:** List top contributors/users by points or uploads. Table or list with avatar, name, points. Use alternating row colors for readability (light gray and white).

- **Suggestions/Help:** Form for submitting ideas. Title + description + attachments. Minimal form style.

- **Notifications:** Bell icon in nav opens dropdown or page `/notifications`. List of recent activity: “Your comment was liked.” Each item as clickable row.

- **Layout:** Keep same clean card/list style.

## 2. Admin Studio (CMS/Moderation Area)

> **Note:** Admin Studio uses Modern SaaS style (Linear-inspired). Sidebar navigation with sections: *Dashboard, Books, Users, Content, Moderation Logs, Settings*. Each section header is an icon + text in sidebar. Sidebar collapsed on mobile to hamburger.

- **Admin Dashboard:** Show charts (book uploads per day, active users, etc). Use simple bar/line charts (Canvas/ChartJS with accessible labels). Stats cards summarizing key numbers (Total Books, Pending Approvals, Reports, etc).

- **Books Management:** Table of books: columns (Title, Author, Category, Status, Actions). Actions: Approve/Reject, Edit, Delete. Use icon buttons (Lucide, 20px). Rows hover highlight. Filtering and search for books in admin.

- **Upload Approval:** Separate tab listing user-submitted uploads awaiting review. Each entry card/list with cover thumbnail, title, uploader, actions (Approve, Request Changes, Delete).

- **User Management:** Table of users: Name, Email, Role, Joined date, Status. Actions (Promote, Demote, Ban). Role selection dropdown. Bulk actions.

- **Moderation Logs:** List of admin actions (who did what, when). Simple table with filter by date/user.

- **Settings:** Possibly multi-tab: site settings, content policies, ad config. Use forms and toggles. Ensure only super-admin sees sensitive.

- **Admin UI Components:** All forms, tables, buttons use same design system tokens. For tables, use clear header row (bold) and zebra stripes for rows, alternating light backgrounds for readability.

> *Authorization:* Show/hide controls by role, but also verify on server. Admin pages protect with MFA requirement note. Audit logs must record all critical changes.

## 3. Official Support Workspace

- **Support Dashboard:** Overview of tickets open, response time metrics. Clean card widgets (e.g. “Open Tickets: 12”, “Average Resolve Time: 3h”).

- **Community Inbox:** List of user messages, suggestions. Items show user, date, excerpt. Pagination.

- **Ticket View:** When agent opens a ticket, layout like email: conversation thread on left, ticket details on right (user info, attachments). Use chat bubble style for messages.

- **Official Replies:** A knowledge-base editor page. Use Markdown-like editor (WYSIWYG toolbar minimal). Preview pane on side.

- **Reports:** Generate reports (CSV) on issues. UI with date range pickers and “Download” button.

- **Design:** Similar to Admin: sidebar nav (Tickets, Inbox, Knowledge Base, Reports). Use light color palette, minimal distractions.

## 4. Design System (Components & Tokens)

### Colors
- **Primary:** Blue (#2563EB) – buttons, links.
- **Secondary/Accent:** Indigo/Violet (for Synapse section).
- **Background:** Light Gray/Off-white (#F8FAFC), white surfaces (#FFFFFF).
- **Text:** Dark Gray (#101828) for body, black for headings.
- **Error:** Red (#DC2626), **Success:** Green (#16A34A), **Warning:** Orange (#D97706).
- **Disabled:** Gray (#A1A1AA).
- **Contrast:** All text vs background at least 4.5:1【15†L193-L200】.

### Typography
- **Font Family:** Inter (sans-serif) for all UI text; JetBrains Mono for code blocks.
- **Scale:** H1 48px Bold, H2 32px Semibold, H3 24px Semibold, H4 18px Semibold, Body 16px Regular, Captions 14px.
- **Line-height:** ~1.5x for body.
- **Color:** #101828 for primary text, #667085 for secondary text.
- **Consistency:** Use only 2–3 font sizes per page【15†L129-L134】.

### Icons
- **Library:** Lucide (or similar consistent pack). Set base icon size 24px, stroke width 2 (Lucide default)【21†L78-L85】.
- **Usage:** Standard icons for home, user, settings, logout, notifications, search (magnifier), filter, download, etc.
- **Color:** Use `currentColor` so they adapt (dark in light mode, light in dark mode).
- **Accessibility:** Every icon with an aria-label or aria-hidden if purely decorative.

### Buttons
- **Primary Button:** Filled blue (#2563EB) with white text, 8px border-radius, height ~44px. Hover: slightly darker blue, Focus: outline ring.
- **Secondary Button:** Outline blue with transparent background.
- **Destructive Button:** Filled red (#DC2626) for delete actions.
- **Ghost Button:** Transparent with blue text for tertiary actions (e.g. “View All”).
- **Disabled:** Gray background (#E4E7EC), no pointer events.
- **States:** Each has hover, active, focus (e.g. 150ms subtle transitions, focus ring #2563EB)【17†L119-L129】.
- **Icon Buttons:** Square 40px with centered icon. Provide aria-label. Use consistent spacing around.

### Form Inputs & Controls
- **Inputs (text, email, etc):** 100% width, 8px radius, light border (#E4E7EC), focus: blue border glow.
- **Checkbox/Radio:** Custom style (blue check on white box). Label next to it.
- **Select/Dropdown:** Styled with arrow icon. Use Lucide arrow down icon.
- **Search Field:** No external label (as per Carbon【17†L125-L133】), placeholder used.
- **Filters Panel:** Collapsible sections with headings; checkboxes or tags.

### Cards
- **Book Card:** As above, 12px radius, subtle shadow (0 1px 3px rgba(0,0,0,0.1)). White background, consistent size in grid.
- **Category Card:** 8px radius, border or slight background, icon or image at top.
- **Dashboard Cards:** Larger radius (16px) for emphasis. Use in Dashboard.

### Spacing
- **Grid:** Base spacing 4px. Use multiples of 8px for layout grid (8px,16px,24px,…).
- **Gutters:** Between elements maintain consistent margins (e.g. 16px between cards).
- **Whitespace:** Lean design means generous padding on content, avoid clutter【13†L57-L64】.

### Themes (Light/Dark/System)
- Provide both. Light theme as above. Dark theme: invert neutrals (dark bg #101010, light text #F9FAFB), blue stays vibrant. Respect user’s OS setting by default.
- Test WCAG contrast separately for dark mode.

### Animations
- Use subtle transitions (150–200ms fade or slide) for interactions (menus, dialogs) only for feedback【15†L129-L134】.
- Respect `prefers-reduced-motion` setting; reduce or disable non-essential animations.

## 5. Accessibility & Compliance

- **WCAG 2.2 AA:** Ensure semantic HTML, ARIA where needed. Contrast ≥4.5:1 for text【15†L193-L200】, focus indicators, alt text for images, logical tab order.
- **Keyboard:** All functions (nav, buttons, forms) operable via keyboard.
- **ARIA:** Label form fields and dynamic regions (e.g. modals have `aria-modal`).
- **Error Handling:** Form validation messages and empty states verbally descriptive (e.g. “Error: Title is required”).
- **Language:** Default lang="en". Provide translations later (initially English/Urdu optional).
- **Responsiveness:** Mobile-first design. Ensure readable text on small screens (min tap target 44px).
- **Privacy:** If EU/UK, prepare cookie consent (for analytics/ads). No tracking until consent. AdSense requires CMP in EU【15†L88-L90】.
- **COPPA:** If minors use it, avoid targeted ads to kids, get parental consent if needed.

## 6. Advertisements

- **Ad Placements:** Only on **public content pages** (library lists, articles, categories) where user’s focus is on content, not tasks. Avoid ads on quizzes, admin, support.
- **Placement Examples:** In long scrolls, embed ad banners between content blocks (e.g. between categories or after book list section).
- **Ad Boundaries:** Clearly label as “Ad” if possible; keep distance from navigation/buttons【23†L61-L69】. For example, do not place ads near “Download” or “Submit” buttons.
- **Policies:** Follow Google guidelines: do not trick users to click, avoid misleading headings【23†L61-L69】.
- **Compliance:** In EEA/UK show a GDPR consent banner for ads (if enabled).
- **User Experience:** Ads should not degrade performance; lazy-load them. Provide “Remove Ads” in future premium idea (not now).

## 7. Performance & SEO

- **Core Web Vitals:** Aim LCP<2.5s, INP<200ms【11†L0-L3】, CLS<0.1.
  - Optimize images (WebP, responsive), code-splitting, caching.
  - Libraries minimal (avoid heavy frameworks).
- **SEO:** Unique page titles/meta per page. Semantic tags (h1, h2). Structured data for books (schema.org Book) on book detail pages【11†L0-L3】. Sitemap.xml covering hubs, categories.
- **URLs:**
  - / (homepage)
  - /books (library)
  - /books/{slug} (detail)
  - /hubs, /hubs/{slug}/{lesson}
  - /quiz/{id}, /profile, /dashboard, /community/leaderboard, /admin/*, /support/*.
  - Use hyphenated slugs. Set canonical links.
- **Redirects:** If redesign changed any paths, use 301 to preserve SEO.

## 8. Implementation Plan (High-Level Phases)

1. **UI Redesign Completion:** Finish existing 43-reference UI faithfully. Mobile breakpoints testing.
2. **Post-Redesign Audit:** Verify all pages (above) against references & functionality. Document missing parts (like some Learning Hubs pages or filters).
3. **Backend Stabilization:** Fix any regressions from redesign. Ensure search, uploads, database functionality intact.
4. **Accessibility Audit:** Screen reader & keyboard walkthroughs. Address contrast issues, labels, alt-text.
5. **Content & Copyright:** Audit existing library content licenses. Mark restricted (remove if needed)【15†L195-L200】. Add metadata for each book (author, license, source).
6. **Documentation:** Create/ update DESIGN_SYSTEM.md, ARCHITECTURE.md, etc with above guidelines.
7. **Synapse Integration:** Use approved design to integrate quiz screens (one question view). Reuse existing quiz logic but restyle UI.
8. **Question Bank & Hubs:** Build database tables for subjects, topics, questions as per product design. Develop UI for adding/editing questions (Admin section).
9. **Student Analytics:** Implement data collection for quiz results and display in Student Dashboard. Ensure charts accessible (ARIA descriptions).
10. **Monetization Setup:** Only after everything above: integrate AdSense tags per policy (await approval).
11. **Testing & QA:** Write automated tests (PyTest, Playwright) for critical paths. Manual test all pages.
12. **Deployment:** Merge to production, verify backups, rollback plan.
13. **Monitor:** Check logs, CI, Core Web Vitals.

Har phase ke liye Memory/PHASES.md mein detailed plan aur acceptance criteria mention karenge. Kisi step ke baad hi agla shuru hoga (approval-gated).

## 9. UI Acceptance Criteria

- **Design Compliance:** Har page redesign matched reference style. (For example, homepage hero layout matches approved Figma design; categories grid matches reference structure.)
- **Responsiveness:** All major pages verify on mobile, tablet, desktop. Key elements do not overlap or become too small. (Test at widths 320px, 768px, 1024px, 1440px.)
- **Functionality:** Existing features (search, login, upload, download, etc.) kaam kar rahe hain. Non-functional UI elements (buttons, links) disabled hain or hidden (no unimplemented “hidden” features visible).
- **Accessibility:** Automated audit tools (axe-core) no show-stopper, plus manual keyboard navigation. Focus order logical.
- **Performance:** Core Web Vitals within targets on Lighthouse (simulate 3G for mobile).
- **SEO:** Page titles/meta are meaningful and unique. No broken links, correct status codes.

## 10. Next Steps & Codex Prompt

**Next Task:** Read-only audit of current site & code to map pages to references and find gaps (without changing anything).

**Codex Prompt (for audit & planning)**:

```text
:::writing
Perform a comprehensive read-only post-redesign audit of the DocoDive application.
Analyze the current public site, Admin Studio, and Support workspace against the approved UI references and our design blueprint.
- Verify each route/page matches the design system (typography, colors, components, layout) without changing functionality.
- For each page (homepage, library, book detail, learning hubs, quizzes, user dashboard, community, login, admin dashboards, support), document the current layout vs the reference. Identify missing elements, misaligned components, placeholder data, or broken links.
- Check navigation structure on desktop/mobile: sidebar vs top nav usage, responsive behavior.
- Validate search and filters (presence of search bar, category filters as per carbon design【17†L125-L133】).
- Inspect forms, tables, buttons for correct style and disabled/hover states.
- Identify hard-coded mock data (stats, user counts) and note to replace with real data or remove.
- Review PDF reader flow and ensure minimal UI as planned.
- Verify role-based pages (Admin, Support) show/hide as expected (no leakage of UI).
- Check accessibility elements (labels, alt text, focus).
- Generate a list of mismatches (file/route, issue severity).
- For each issue, propose minimal remediation (layout fix, CSS tweak, content update).
- Outline any new files/components needed for incomplete pages (e.g. missing Learning Hub lessons page).
- Provide recommended initial tasks: UI patches, content updates, followed by back-end or feature work.
- Do not implement changes yet—stop at findings and plan.
:::
```

Ye audit prompt step Codex ko guide karega ke current state dekh kar fix plan banaye, bina koi code turant likhe.

**Yeh tha final detailed UI/UX blueprint.** Isko apna permanent design guideline samjho. Har file change, new component ya page isi document ke hisaab se karke test karao. Har naya module (Synapse, Analytics, etc.) is design ke framework me hi implement karo. Documentation me bhi is blueprint ki headings add karo (e.g. **DESIGN_SYSTEM.md** me colors, typography, etc. update karo).

**Important:** Sabse pehle redesign complete karo, phir audit & stabilization karo. Redesigned UI approved references ko follow karna non-negotiable hai. Har phase me founder approval aur testing zaroori hai.

**Conclusion:** Is blueprint ke mutabiq kaam karne se DocoDive ki user experience, accessibility, security, performance aur international readiness ensure hogi. Focus raho pedagogy, not just fancy visuals【13†L57-L64】【15†L129-L134】. Edu-tech best practices par amal karo aur har step par proof aur testing ke saath age badho.