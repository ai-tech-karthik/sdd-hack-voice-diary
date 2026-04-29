# Process Notes

## /scope

**How the idea evolved:** Karthik arrived with the core concept already formed (voice diary + persona intelligence). The conversation sharpened what "persona" actually means: not just mood tracking, but named-people relationship tracking (wife, kids, friends) with role-awareness (father, husband, friend) and domain-level happiness tracking (work, family, friends). The spiritual closing ritual (prayer time + flute music) emerged as a deeply personal and non-negotiable part of the experience. Tomorrow planning was added mid-conversation as a natural loop-closer.

**What pushback the learner received:**
- Pushed on scope: "You've got a lot — reminders, personalized prayer, closing note, relationship tracking, monthly summary. What's the heart?" → He answered immediately: "persona building." Clean, decisive.
- Pushed on what to cut → He cut reminders, personalized closing note, and AI-generated prayer without hesitation. Replaced prayer with "prayer time + flute music" — a better design decision, not a compromise.

**What references resonated:**
- Rosebud (personalization over time), Reflection.app (voice-to-diary synthesis), Stoic app (ritual feel) — he said "a combination of these" is the target.
- ElevenLabs Conversational AI Agent API — he surfaced this himself mid-conversation as the voice layer anchor. Strong ownership signal.

**Deepening rounds:** One round of deepening (two questions): (1) What does day 30 feel like? → surfaced the monthly happiness summary across domains, which added meaningful depth to the persona model scope. (2) Platform? → confirmed responsive web app V1, mobile app V2.

**Active shaping:** Karthik drove most of the key decisions himself. He named the tech (ElevenLabs), made the cuts (reminders, prayer, closing note), defined the platform strategy (web V1 → mobile V2), and articulated the persona model's monthly summary layer unprompted. The agent's role was mostly drawing out and sharpening, not proposing. High ownership throughout.

## /prd

**What the learner added vs. the scope doc:**
- Onboarding flow fully fleshed out: agent names itself via user choice in first conversation, PIN setup via voice — none of this was in scope.md
- Prayer screen visual defined: night sky + stars + flowing energy aesthetic
- Agent naming (pet name / friend name) surfaced as a core UX element — the name doubles as the wake word to stop prayer music early
- Stop-prayer-early mechanism: "[agent name], stop" — elegant voice-native solution
- Admin UI scoped to exactly two pages (diary entries table + persona graph), both PIN-gated
- Diary entries page: table with sequence number + date/timestamp, click-to-read full entry
- Persona graph: read-only knowledge graph visualization (nodes: user center, people, events, sentiments; edges: relationships + sentiment scores)
- On-demand summaries: week or month, retrieved from a pre-stored backend table, read aloud by the agent
- Data redundancy stated as a hard non-negotiable requirement — surfaced explicitly by the learner

**What "what if" questions surprised them:**
- "How does the app know your name on day 1?" — caught the gap between the scope's "Hey Karthik" and the reality that the app has no name yet on first run
- "What happens when a new person is mentioned?" — learner hadn't spelled out the ask-and-store flow; answered decisively: agent asks mid-conversation, stores the relationship
- "How does the user configure durations?" — clarified the voice-only configuration principle; no settings screen anywhere in the app

**What they pushed back on or felt strongly about:**
- Voice-only as the primary interface is a firm principle — the learner emphasized it throughout. Every configuration, every interaction is voice-first.
- Data redundancy is non-negotiable — stated proactively and firmly ("never lost, redundant copy")
- The agent name / pet name idea came from the learner unprompted — strong ownership signal on the personal relationship with the agent

**Scope guard conversations:**
- No scope creep issues surfaced during PRD. The learner had already made the hard cuts in /scope. The PRD expanded depth, not breadth.
- Interactive persona graph (tap-to-explore nodes) surfaced and was deferred to "What We'd Add With More Time" without pushback

**Deepening rounds:**
- One informal deepening round: after offering the choice, the learner provided one dense message covering prayer screen visuals, error handling, agent naming, and early-stop mechanism simultaneously. No formal second round needed — the learner was already thinking at that depth.

**Active shaping:**
- Karthik drove nearly every decision. The agent name idea, the voice-only configuration principle, the data redundancy requirement, and the prayer screen aesthetic all came from him without prompting. The PRD conversation confirmed and sharpened the scope doc rather than revealing gaps in thinking. High ownership throughout.

## /onboard

**Technical experience:** Strong backend developer — Java/Spring Boot and Python for APIs, Docker Desktop for local testing, AWS for deployment. No frontend experience; wants agent to pick a pre-built frontend in a separate container. Limited AI/ML API experience; intended to use consumer STT apps as APIs (flagged — will resolve correct API in /scope).

**Learning goals:** Understand how SDD applies to rewriting existing production systems into a new language/framework — a full revamp scenario. This is the primary takeaway beyond the project itself.

**Creative sensibility:** No strong aesthetic signals. Defaults to clean, minimal, functional. Good fit for a productivity/diary tool.

**Prior SDD experience:** Has used GenAI chat to generate PRDs. Familiar with the concept of planning docs but hasn't run a full multi-doc SDD chain. Partial exposure — calibrate /reflect quiz accordingly.

**Energy & engagement:** Direct and goal-oriented. Came in with a clear idea (voice diary + persona intelligence). Efficient communicator — short answers, asks for follow-ups proactively. Moved through onboarding quickly.

## /spec

**Technical decisions made:**
- ElevenLabs Conversational AI confirmed (Karthik's own choice from scope — no deliberation needed)
- FastAPI confirmed for backend; clarified that Python is script-level, not framework-level — spec written to be explicit about FastAPI patterns
- Custom SQLite schema chosen over hypergraph libraries (HyperNetX, Hypabase) — session_entities join table IS the hypergraph; simpler and fully understandable
- react-force-graph for persona graph visualization; node colors by type locked in (gold/indigo/emerald/amber/slate/rose/purple)
- SHA-256 + salt for PIN storage — unrecoverable but verifiable
- Browser-close during active session accepted as data loss in V1 — no recovery
- Local only for hackathon build — no AWS scaffolding in spec

**What the learner was confident about vs uncertain:**
- Confident: ElevenLabs, Python/FastAPI, local Docker setup, the overall system shape
- Required clarification: Python skill level (revealed as script-level, not framework-level — important correction that shaped how explicitly the spec is written)
- Confident on error handling: clear, decisive answers on all 3 failure modes

**Stack choices and why:**
- Frontend: React + Vite + Tailwind + shadcn/ui — agent recommendation accepted; Karthik deferred frontend choice
- Backend: FastAPI (Python script-level, Java/Spring Boot primary) — right choice given constraints; spec compensates for framework unfamiliarity with explicit patterns
- Voice: ElevenLabs — Karthik's own strong preference
- LLM: Claude API (claude-sonnet-4-6) — Anthropic native
- Storage: SQLite + JSON backup — zero-config, sufficient for V1

**Deepening rounds:** Three rounds completed.
- Round 1 (error handling): Surfaced 3 clear fallback strategies — WebRTC failure, Claude job retry logic (with ElevenLabs transcript retrieval fallback), context call blocks session entirely. Also: /admin navigation blocked during active session, browser-close = accepted loss, PIN hashed.
- Round 2 (system prompt + first-run + graph): ElevenLabs agent system prompt structure defined in full; adaptive tone instruction added by learner ("personal dialogue, tone/speed/language adapts to user's voice" — strong ownership); first-run detection dual-check (backend + localStorage, backend wins); persona graph node/edge schema and color system locked in; dynamic graph growth noted (re-fetch on load); demo strategy: seed_data.py + screenshots + recording.
- Round 3 (Claude prompts + docker-compose + summaries + seed data): Claude extraction prompt schema finalized with retry-from-diary_text logic; docker-compose YAML structure confirmed; summary generation query logic with -0.3 domain threshold — but gentle flagging ONLY on user-requested summaries (not proactive); seed_data.py with real names, 5 sessions, configurable constants.

**Active shaping:**
- Karthik made every major technical decision quickly and with confidence (ElevenLabs, FastAPI, error strategies, PIN hashing, session loss acceptance).
- One notable correction: Python skill level — scope.md described him as "Python strong" but he clarified script-level. This was caught here and the spec is better for it.
- Adaptive tone for the ElevenLabs agent came entirely from Karthik, unprompted — strong UX instinct for the personal feel of the product.
- On-demand-only for the gentle domain flag was a clear, deliberate choice — keeps the daily experience positive.
- Three rounds of deepening chosen: high investment in specification quality. The spec surface area is broad (voice, LLM, graph, Docker, demo strategy) and each round added concrete spec detail that /build would have had to guess at otherwise.

## /checklist

**Sequencing decisions and rationale:**
- Backend-first confirmed by Karthik immediately — he understood the dependency graph (frontend can't test without working API endpoints, ElevenLabs session requires signed URL from backend).
- Within the backend: Docker Compose scaffold + data model first. His exact answer — no deliberation. Solid instinct: scaffold first gives a working environment; data model is the contract everything reads and writes.
- Sequence locks in: scaffold → data model → FastAPI skeleton → session endpoints + ElevenLabs service (critical path) → Claude services + background tasks + remaining routers → frontend scaffold + NightSkyBackground → ConversationWidget + ElevenLabs wiring → prayer screen → admin UI (PinGate + diary + persona graph) → seed data → GitHub push → stretch deployment → Devpost.

**Build preferences chosen:**
- Build mode: Autonomous — Karthik chose this without hesitation. Appropriate for his experience level.
- Verification: None (straight through). He's willing to accept the risk; confident in the spec quality from three deepening rounds.
- Git cadence: Commit after each item. Agreed without modification.
- Comprehension checks: N/A (autonomous mode).
- Check-in cadence: N/A (autonomous mode).

**Checklist stats:**
- 13 items total (12 build items + 1 stretch deployment)
- Estimated total build time: 4.5–6 hours in autonomous mode
- Item 12 marked explicitly as stretch — Vercel + Railway deployment only if time permits

**Devpost planning:**
- Core story: "Your voice, your journey, your growth" — Karthik's own framing, minimal shaping needed.
- Wow moment: Persona graph visualization — clear and immediate. Force-directed graph with colored nodes is visually distinctive and communicates the product in one image.
- GitHub: New repo to be created during step 11. Karthik will provide PAT at /build time; agent creates repo and handles initial push.
- Deployment: Vercel (frontend) + Railway (backend) as a stretch goal — added as item 12. No live URL required for core submission.

**Deepening rounds:** Zero formal deepening rounds. The sequencing conversation was efficient — Karthik answered the first question (backend first) cleanly, confirmed the sub-sequence (scaffold + data model first) immediately, and accepted the proposed 13-item list without modifications. He invested heavily in spec deepening (three rounds) so the checklist conversation was translation, not deliberation.

**Active shaping:** Karthik engaged with sequencing logic directly — he wasn't just agreeing, he was reasoning about dependencies. The backend-first and scaffold-first answers came with implicit justification (he understands that the frontend blocks on the backend). Accepted the full 13-item list as proposed without resequencing or consolidation. High confidence in the plan going in.

## /build

**Total items completed:** 11 of 13 (step 12 stretch deployment skipped; step 13 Devpost is manual)

**Build mode:** Autonomous — each item dispatched to a subagent sequentially; no verification checkpoints (learner opted out).

**Checklist revised mid-build:** No. The 13-item plan held as written. No items needed splitting or resequencing.

**Notable adaptation:** `@11labs/react@0.0.5` callback signatures differed from spec assumptions — `onMessage` delivers `{ message, source }` (not `{ message, role }`), `onError` receives a string (not an Error object). Fixed in step 7 by the subagent after reading the package's type definitions directly.

**What went smoothly:** Backend (steps 1–5) went in cleanly — the three spec deepening rounds meant the data model, background task pipeline, PIN hashing, and Claude prompts were fully specified before a line was written. No ambiguity, no rework. Frontend scaffold (step 6) and NightSkyBackground canvas animation (step 6) built without issues. Seed data (step 10) was rich enough to produce a demo-ready persona graph.

**GitHub:** Repo created at https://github.com/ai-tech-karthik/sdd-hack-voice-diary and all 11 steps' code pushed.

**What remains before the app runs:**
- `.env` file with ELEVENLABS_API_KEY, ELEVENLABS_AGENT_ID, ANTHROPIC_API_KEY
- `frontend/public/flute.mp3` (royalty-free, ~5 min)
- `docker-compose up` to start containers
- `docker-compose exec backend python seed_data.py` to populate demo data
