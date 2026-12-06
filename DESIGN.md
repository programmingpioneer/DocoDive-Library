# DocoDive public design system

U08 defines the desktop homepage and U12 defines the mobile homepage. The owner approved the overall public direction and desktop structure on 17 November 2026. The remaining public, Admin Studio and Official Support references are tracked in `docs/DOCODIVE_VISUAL_COVERAGE.md`.

## Tokens

`static/css/library-shell.css` defines the public brand palette, frame, borders and card shadows. `static/css/tokens.css` supplies the established semantic colors for focus, warning, success, errors and surfaces. Both sets have dark-mode values.

| Role | Light | Dark |
| --- | --- | --- |
| Primary action | `#2453E7` | `#3D63D7` |
| Links and highlighted text | `#123CCF` | `#B5C8FF` |
| Heading and wordmark | `#101841` | `#EEF2FF` |
| Quiet blue surface | `#EDF2FF` | `#202B46` |
| Hero canvas | `#EAF1FD` | `#171F36` |
| Border | `#D8E2F3` | `#394766` |
| Violet accent | `#6743D5` | `#B7A5FF` |
| Gold accent | `#FFBD28` | `#F6C35F` |

Most public pages use a centered frame up to 1,260 px wide with responsive 12–32 px gutters. At 1,024 px and wider, the homepage frame is capped at 1,240 px with wider gutters and a 56 px header, based on the supplied desktop reference. Poppins remains local. The homepage hero uses a fluid 36–50 px desktop heading and a 21–32 px heading on phones. Main surface radii are 12 px. Compact cards use 9–10 px corners and a subtle shadow.

## Components and behavior

- `library-shell.css` owns the navigation frame, logo, footer columns and shared newsletter form. `library-home.css` owns the homepage grid and responsive variants. Legacy default form styles skip the new search and newsletter forms.
- The homepage uses the same Preview dialog and Details route as the catalog. Desktop book shelves place the cover at the leading edge. Phone cards retain the real cover, title, rating and Preview action. The cover and title open Details. Shelves use native swipe scrolling, labeled arrows and position buttons that track reachable scroll stops.
- The homepage and recommendations hero use `static/images/docodive-hero-books-alpha.webp`, an 840×560 original ImageGen illustration with an alpha channel and four local icon tiles on the homepage. The CSS supplies separate light and dark background treatments. Cover slots are transparent around real stored images and preserve the source aspect ratio. The preview server labels its own disposable covers as samples.
- Search suggestions support keyboard navigation and Escape. The search form submits without JavaScript. The newsletter submits to its existing endpoint with the CSRF field. The native About disclosure starts closed and retains the founder and the seven values. The footer’s About link can open it directly.
- Homepage metrics show published PDFs, recorded downloads, registered readers and categories. Community Voices displays a stored review when available and links to the full reviews page.
- The phone footer uses native disclosure groups with every desktop link still present. The mobile dock reserves page space based on its measured height and brings focused controls above its top edge. With JavaScript absent, the footer starts open and the dock uses its CSS reserve.
- Search uses colored result-type badges, a separate tools rail at desktop widths and a compact disclosure for book category and sorting options on phones. Only records returned by the supported search sources contribute to counts. Catalog bookmarks use the existing reader favorites workflow.
- Notification details use the existing message kind to style the icon and label the destination when it is a book. Ownership and read state follow the existing route rules.
- The reader profile uses a compact mobile identity and metrics layout. Its editor keeps the supported profile fields in native disclosures and expands a closed section when it contains an invalid field. The profile horizon is the original ImageGen asset `static/images/docodive-profile-horizon.webp`, encoded at 1,350×450. The profile’s status badges, profile photo and activity totals come from existing records.
- The recommendations course cards and learning-path rail share the same Python progress renderer. Progress is stored in the current browser. Resource tiles open the existing Python practice bank and beginner project guides.

The visual acceptance checkpoint and outstanding workflows are recorded in `docs/DOCODIVE_VISUAL_COVERAGE.md`.
