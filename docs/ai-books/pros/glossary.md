# Glossary

**Access token.** A short-lived credential an app presents with each request to prove it may act for a person. Obtained through OAuth and renewed with a refresh token.

**Agent (AI agent).** An AI system that takes actions toward a goal (reading files, running commands, calling tools) instead of only answering questions.

**Aggregator.** A service that offers many AI models from different developers through one account and API.

**Allowlist.** A list of hosts, actions or users that are permitted; everything else is refused.

**API (application programming interface).** A defined way for one program to ask another to do something, usually over HTTPS with JSON.

**API key.** A secret string that identifies and authorizes the caller of an API.

**Append-only ledger.** A record to which entries are only ever added, never edited or deleted, so history can always be reconstructed.

**Approve-first.** A workflow in which agents prepare work but a person must approve it before it is published, sent or paid for.

**Aspect ratio.** The shape of a picture or video, such as 9:16 (tall) or 16:9 (wide).

**Backoff.** Waiting progressively longer between retries after a refusal or error.

**Bleed.** Extra image area beyond the trim edge of a printed page or cover, so color reaches the edge after cutting.

**Branch.** A separate line of development in a code repository, merged into the main line when ready.

**Brand vault.** A store of saved reference images, voices and descriptions for recurring characters and products.

**C2PA (content credentials).** An open standard for embedding signed information about how a media file was produced, including whether AI was used.

**Cache version.** A number in a site's offline or caching script that is increased so devices fetch new files.

**Cast check.** An automatic check that the right characters, and only they, appear in each shot of a production.

**CLAUDE.md / AGENTS.md.** Conventional names for project rules files that coding agents read automatically at the start of a session.

**Concurrency limit.** The number of jobs a service lets you run at the same time.

**Connector.** A component that lets an AI assistant reach an external service as a tool; often an MCP server.

**Contact sheet (stills sheet).** A grid of frames sampled from a video for quick visual review.

**Context window.** The amount of text a language model can consider at once.

**COPPA.** The U.S. Children's Online Privacy Protection Act, which restricts collecting personal information from children under thirteen.

**Credits.** A prepaid unit customers spend on AI actions instead of paying per action in currency.

**Daily cap.** A maximum amount that an account, connection or agent may spend in one day.

**Deepfake.** Realistic synthetic media that depicts a real person saying or doing something they did not.

**Deploy.** Copying changed software to a live system so users receive it.

**Deterministic.** Producing the same output for the same input every time. Scripts are deterministic; generative models usually are not.

**Diff.** A view of exactly what changed between two versions of files.

**Dynamic client registration.** An OAuth feature that lets apps register themselves with an authorization server and receive a client identifier.

**End card.** The final frame of a video, typically showing a call to action and web address.

**Endpoint.** A specific address in an API that performs one operation.

**Environment variable.** A setting supplied to a program by its environment instead of written in its code, often used for credentials.

**Escalation.** An agent stopping and handing a decision to a person.

**Fake service.** A stand-in for a real service (payments, email) used in testing so nothing real happens.

**Fast-forward.** Moving a branch forward to include new commits without creating a merge or rewriting history.

**Force-push.** Overwriting a remote branch's history. Dangerous on shared branches because it can erase other people's work.

**Hash.** A fixed-length fingerprint computed from data, used to store tokens safely and to detect changed files.

**Hook.** A script that runs automatically at a defined moment, such as before a tool call or at session start.

**Idempotency.** The property that performing an action twice has the same effect as performing it once.

**Credential injection.** Adding a secret to outbound requests at the network layer so the program or agent never holds it.

**Known-mistakes file.** A living list of defects seen in AI output, read by an automatic checker on every run.

**Least privilege.** Giving each credential, account or agent only the access its job requires.

**Likeness.** A person's recognizable face, voice or other identifying traits, often protected by right-of-publicity laws.

**Lip sync.** The alignment between visible mouth movement and spoken sound.

**Lock (mutex).** A mechanism that lets only one process perform a critical step at a time.

**LUFS.** Loudness units relative to full scale, a standard measure of perceived audio loudness.

**Master document.** A short, current record of every project, where it lives, all standing rules and open tasks.

**MCP (Model Context Protocol).** An open standard for connecting AI applications to external tools, data and prompts.

**Model registry.** A single file or table listing every model a product uses, with route, price, status and limits.

**Network allowlist.** The set of hosts an agent environment is allowed to reach.

**OAuth.** A standard by which a person authorizes an app to act for them in another service without sharing their password.

**Open-weight model.** A model whose trained parameters are published so others can run it themselves.

**Permission mode.** An agent tool setting that decides which actions need approval.

**PKCE (Proof Key for Code Exchange).** An OAuth extension that ties an authorization code to the app that requested it.

**Playbook.** A long, chronological history of what was built, why and what went wrong.

**Plugin.** A package for an agent tool that can bundle connectors, commands, skills, hooks and agents.

**Problem desk.** A queue where customer reports and automatic checks on AI output are handled under fixed rules.

**Prompt.** The instructions or input given to an AI model.

**Quota.** A larger usage budget, often daily, that an API grants a project.

**Race condition.** A bug in which two operations running at once interfere, for example when both pass a limit check before either updates the total.

**Rate limit.** The maximum number of requests allowed in a period.

**Refresh token.** A longer-lived credential used to obtain new access tokens.

**Repository.** A version-controlled store of code and documents.

**Right of publicity.** A legal right, recognized in many U.S. states, to control commercial use of one's name, image, likeness and sometimes voice.

**Rollback.** Restoring a previous version of software or data after a bad change.

**Rules file.** A project document of standing rules that agents read at the start of every session.

**Runbook.** Step-by-step instructions for a recurring task, written so an agent or person can follow them exactly.

**Sandbox.** An isolated environment where an agent's actions cannot affect live systems.

**Scheduled task.** An agent session or script started automatically on a timer.

**Secret scanning.** Automated detection of credentials accidentally committed to a repository.

**Silent mouth.** A defect in which a character's mouth moves while no voice is heard.

**Skill.** A packaged set of instructions (and sometimes scripts) that teaches an assistant how to do a particular job well.

**Spending ceiling.** A required parameter stating the most a person agreed to spend on one action.

**Spine width.** The thickness of a printed book's spine, set by page count and paper.

**Standing approval.** A pre-approved spending or action limit inside which an agent may work without asking each time.

**Synthetic media.** Pictures, video or audio generated or substantially altered by AI.

**Take.** One generated version of a shot, line or song.

**Three-way merge.** Combining two changed versions of a file using their common ancestor, keeping both sets of changes and flagging conflicts.

**Token (language model).** A small unit of text that models read and generate, used to measure context and cost.

**Tool (MCP tool).** A named action with an input schema that an AI model can call.

**Trademark.** A protected name, logo or slogan that identifies the source of goods or services.

**Trim size.** The final cut dimensions of a printed book page.

**Vision model.** A model that can interpret images, used in checkers to judge what a frame shows.

**Webhook.** A request a service sends to your address when an event happens.

**Word timing.** Timestamps for each spoken word, produced by speech recognition, used for captions, trimming and checks.

**Worktree.** An additional working folder linked to the same repository, so parallel agents can work on separate branches without colliding.
