# DocoDive ka role-based access system

DocoDive mein har teammate apne verified account se sign in karta hai. Us account ki permissions tay karti hain ke woh **Admin Studio**, **Official Support**, ya dono mein kaam kar sakta hai. Community mein Official reply **DocoDive Official** ke naam se dikhti hai. Private audit mein asal teammate ka record hota hai.

## 1. Kis ko kya access milta hai?

| Kaam | Reader | Support teammate | Studio admin | Verified owner |
| --- | --- | --- | --- | --- |
| Public library aur community use karna | Haan | Apne account se | Apne account se | Public pages dekh sakta hai |
| Official Support ka Inbox, Tickets aur Reports | — | Haan | Agar alag Support permission bhi ho | Haan |
| Reader questions, reviews aur suggestions ko Official reply dena | — | Haan | Alag Support permission se Inbox access. Studio ko kuch Official reply controls bhi milte hain | Haan |
| FAQ draft banana aur review ke liye bhejna | — | Haan | Agar alag Support permission bhi ho | Official Support se |
| FAQ revision approve aur publish karna | — | — | Haan | Admin Studio se |
| Books upload, approve, reject aur delete karna | Sirf apna PDF submit kar sakta hai | Reader ke taur par apna PDF submit kar sakta hai | Admin Studio se | Admin Studio se |
| Apni Official reply edit ya delete karna | — | Public page ya **My Official replies** se | Public page ya **Moderation audit → My Official replies** se | Apni reply ke liye |
| Reader ka review, suggestion ya discussion remove karna | — | **Request removal** se approval ticket bhej sakta hai | Reason ke saath approve kar sakta hai | Reason ke saath approve kar sakta hai |
| Support invitation bhejna, cancel karna ya access revoke karna | — | — | — | **Sirf owner, Admin Studio se** |

**Studio aur Support alag permissions hain.** Ek hi account ke paas dono ho sakti hain. Owner ko dono ki permission milti hai. Kisi Support invitation ko accept karne se sirf Official Support activate hota hai.

## 2. Naya Support teammate kaise add hoga?

```mermaid
flowchart TD
    A["Owner: Admin Studio mein sign in"] --> B["Support Team Management → Invite a teammate"]
    B --> C["Teammate ko invitation email milti hai"]
    C --> D["Wohi verified email, apna password aur email code"]
    D --> E["Accept team access"]
    E --> F["Official Support access active"]
```

1. Owner `/admin-studio/login` se sign in kare. **Support Team Management** khole aur teammate ka personal email dale. Is screen ka path `/admin-studio/support-team` hai.
2. Teammate email ka link khole. Woh **usi verified DocoDive email** aur apne password se sign in kare, phir email par aaya verification code enter kare.
3. Teammate **Accept team access** dabaye. Usay welcome email milti hai aur browser `/admin-studio/support-team/login` kholta hai. **Continue to Official Support** se uska dashboard `/official-support/` par khulta hai. Nayi session mein Support sign-in verified email, password aur OTP maangta hai.
4. Invitation **48 ghante** tak valid rehti hai. Owner pending link cancel kar sakta hai. Usi email par nayi invitation bhejne se purani pending invitation cancel ho jati hai.

**Access band karna.** Owner isi Studio page par **Revoke support** dabata hai. Agli protected request par Support access deny ho jata hai. Us ka normal reader account aur us ki koi alag Studio permission apni jagah rehti hai. Wapas access dene ke liye owner nayi Support invitation bhej sakta hai.

> Current Studio screen se nayi **Support** permission di ja sakti hai. Is screen par Studio admin banane ka control available nahi hai. Pehle se configured Studio access apni alag permission se check hota hai.

## 3. Roz ka kaam kaise chalega?

| Agar yeh kaam ho | Yahan jayen | Aage kya hoga |
| --- | --- | --- |
| Reader ne book review, suggestion ya question diya | **Official Support → Community Inbox** | Teammate thread khol kar **Publish Official reply** use karta hai. Reader ko DocoDive Official ka naam dikhta hai. |
| PDF nahi khul rahi ya download link kharab hai | **Official Support → Support tickets** | Teammate ticket bana kar apne naam assign kar sakta hai, internal note likh sakta hai aur routine issue resolve kar sakta hai. |
| Masla Admin ko dena hai | **Escalate to Studio** ya Inbox se **Refer to Studio** | Inbox referral ticket form kholta hai. Teammate ticket save karke reason ke saath escalate karta hai. Escalated issue Studio mein resolve hota hai. |
| Reader ka review, suggestion ya discussion remove karna hai | **Support Inbox → Request removal → Admin Studio → Escalated issues** | Support reason ke saath ticket banata hai. Admin content aur reason dekh kar approve ya decline karta hai. Approval ke baad hi content remove hota hai aur reader ko notification milti hai. Email available ho to send hoti hai. |
| Nayi book publish karni hai | **Admin Studio → Approvals** | Admin pending PDF aur details review karke **Approve & publish** ya **Reject submission** use karta hai. |

**Internal notes** workspace ke andar rehti hain. Linked Inbox thread ki Official reply public hoti hai. Agar ticket kisi thread se linked hai, us thread ki replies ticket mein bhi dikh sakti hain.

Website par apni Official reply manage karne ke liye usi personal DocoDive account se sign in karein jiske paas Support ya Studio access hai. **My Official replies** ki list latest 20 entries dikhati hai. Edit/Delete ke liye 90 din ke audit record mein reply ka asal responder confirm hona chahiye.

## 4. FAQ public hone tak kya hota hai?

```mermaid
flowchart LR
    Draft["Support: Draft"] --> Queue["Submit for review: Pending"]
    Queue --> Approved["Studio: Approve revision"]
    Approved --> Publish["Studio: Publish revision"]
    Publish --> Public["Public Help Center: /help"]
    Queue --> Changes["Studio: Request changes ya Reject"]
    Changes --> Draft
```

1. Support teammate **Help content → New draft** mein FAQ banata hai aur **Submit for review** karta hai.
2. Studio admin **Content Approvals** mein wahi revision kholta hai. Woh **Request changes**, **Reject**, ya **Approve revision** kar sakta hai. Pehli do actions ke liye feedback dena hota hai.
3. Approve ke baad **Publish revision** ek alag action hai. Server current revision number check karta hai. Usi approved revision ka text `/help` par live hota hai.
4. Misal ke taur par, agar revision 1 live hai aur Support naya draft revision 2 banata hai, readers ko revision 1 dikhti rahegi. Revision 2 apni approval aur publication ke baad live hoti hai.

## 5. System access ka faisla kahan karta hai?

```text
Protected page ya action
    ↓
Server valid sign-in aur verified account check karta hai
    ↓
Server Studio, Support ya Owner permission check karta hai
    ├─ Permission hai   → action aage chalta hai
    └─ Permission nahi  → access band ya sign-in screen
```

- Menu aur badges aapko role samjhate hain. Server har protected page aur action ka apna permission check karta hai. Seedha URL kholne par bhi woh check lagta hai.
- Workspace session 30 minute inactivity ya zyada se zyada 8 ghante baad expire ho sakti hai. Expired session par dobara sign in karna hota hai.
- Owner **Support Team Management** mein active permissions, pending invitations, sessions aur access audit dekh sakta hai. Workspace ka active time tab ke visible, focused aur active hone par based estimate hai.

**Purane guide se farq.** Current invitation aur revoke screen `/admin-studio/support-team` hai. Purana `/official-support/team` link ab isi Studio page par redirect karta hai. Owner permission phir bhi check hoti hai.
