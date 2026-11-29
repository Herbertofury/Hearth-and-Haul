# Hearth and Haul project instructions

## Reviewed portfolio pillars

Use Athena’s [Portfolio Pillars](https://github.com/Herbertofury/Athena/blob/main/guidance/PORTFOLIO_PILLARS.md) to route the current task. The [common invariants](https://github.com/Herbertofury/Athena/blob/main/guidance/PRODUCT_INVARIANTS.md), all five independent experience checks (Usability, Usefulness, Interactability, Helpfulness, Instant Access), and relevant domain rules apply; keep this repo’s existing policies and pinned snapshots. Read only affected standards at task start and verify the real affected path at closeout, not on every command.

**Local proof:** Minecraft adventure: prove working equipment, progression, saves and discovery in the supported game rather than screenshots alone.

## Start here
- Read `docs/STATUS.md`, `docs/ROADMAP.md`, `docs/SOURCE-RECOVERY.md`, current issues and relevant local to-dos before substantive work. Keep this check quick and reuse the resulting context.
- Keep the current user request first; tackle related authorized to-dos when useful without duplicating another worker or expanding unrelated scope. Mark items complete only after their acceptance checks pass. Canonical rule: https://github.com/Herbertofury/Agent-Foundry/blob/main/PRODUCT_INVARIANTS.md#19-project-to-do-awareness-without-task-drift
- Keep instructions lean and load only relevant references. Chat-facing skills are not independent agents or permission grants.

## Recovery and compatibility
- Official project name: **Hearth and Haul**. The recovered Backpacks 2.0.2.4 lineage uses `sqst_bkpk`; preserve registry/save identity unless an explicit tested migration is required.
- Preserve original Scai Quest attribution and the exact recovered licensing notices. Do not add a blanket asset license.
- Reconcile exact artifact hashes and dependency versions before claiming compatibility. Historical Sophisticated/Curios audits are not fresh tests of a changed candidate.
- Dimensional homes and expanded variants remain roadmap items until implemented and verified. Do not overwrite established content with a smaller prototype.

## Repository integrity and verification
- Make additive, scoped changes based on the current tree. Never replace the full Git tree with only the files being added; retain README, docs, credits and unrelated files.
- Review the complete diff for unintended deletions before publishing. Verify the resulting remote tree and live Wiki after publication.
- Build/static checks do not establish gameplay, item persistence, ownership, inventory nesting safety, multiplayer behavior or dimensional entry/exit correctness. Record passed, failed and not-run checks separately.
- Keep the hub/internal to-dos and Wiki honest about partial work, blockers and exact next actions.

## Pinned shared engineering core

Read `.agents/foundry/AGENTS-adapter.md` for the shared mindset and independent-module requirements. The versioned snapshots are managed by Agent-Foundry; all recovery, compatibility, setup and acceptance details above remain owned by Hearth and Haul. Do not copy those local details into the shared core.

## Mandatory pre-release optimization gate

Before finalizing every release, follow the owner-mandated [Athena zero-loss pre-release optimization standard](https://github.com/Herbertofury/Athena/blob/main/guidance/PRE_RELEASE_OPTIMIZATION.md). Evaluate the assessments named in that canonical standard where each applies using reviewed pinned tools in isolated worktrees; run applicable passes, compare equivalent complete workloads, keep only independently verified improvements, restore rejected changes, and record per-tool evidence or explicit inapplicability/blockers. Never weaken tests, delete required content, force a Rust rewrite or regress functionality, quality, portability, compatibility, security or protected performance metrics. Data/documentation-only releases and existing native Rust paths require honest applicability decisions, not artificial ports. Existing local and pinned governance requirements remain intact.

## Mandatory CLI-first / non-interruptive execution

For every task, follow the owner-mandated [Athena CLI-first execution standard](https://github.com/Herbertofury/Athena/blob/main/guidance/CLI_FIRST_EXECUTION.md). Prefer fast official CLI/headless commands, supported APIs/SDKs/connectors and tested local automation. If a required application has no usable structured interface, discover or build a reviewed [CLI-Anything](https://github.com/HKUDS/CLI-Anything) harness over the real supported backend (or a native command surface for first-party code). Use isolated browser/renderer/test sessions for necessary UI proof. Never take over the user's active desktop, mouse, keyboard, focus or browser profile without explicit authorization for unavoidable foreground interaction. Preserve real runtime acceptance, data, permissions, feature parity and portable mode. Record reusable command coverage and unresolved gaps; no fake CLI parity or unnecessary release delay.

<!-- BEGIN OWNER STORAGE GOVERNANCE v1 -->
## Mandatory development storage governance and task closeout (owner policy v1)

Applies to every repository, task, agent, sub-agent, local/remote worker and CI job. Keep existing project-specific and release rules; this policy governs development storage, not application runtime data or authorized deployment. Canonical policy: https://github.com/Herbertofury/Athena/blob/main/AGENTS.md#mandatory-development-storage-governance-and-task-closeout-owner-policy-v1

### Two-root rule — prevent waste before creating it
- Use exactly ONE configured canonical local development root per project and, when recovery storage is necessary, ONE configured local backup root (e.g. Project-Dev and Project-Backup). Reuse the existing owner-approved paths and equivalent remote workspace; never assume a drive letter or relocate an existing project. Before creating anything, discover and reuse the existing location and resources.
- Keep project source, necessary registered Git worktrees, build outputs and bounded task scratch in organized, approved locations within the development root. Normal source subdirectories are fine; prohibit additional development/backup roots, nested full repository copies, timestamped backup trees, recursive backups, duplicate environments and scattered temporary/build directories. Explicitly configured shared caches, installation/deployment targets and independent off-device disaster recovery are separate resources, not extra development roots.
- Use Git commits, branches, tags and shared-object worktrees instead of full clones or manual source copies. Register task/agent ownership and leases; coordinate workers and preserve uncommitted changes, stashes, unpublished commits, unique assets and active builds. Never force-remove dirty/active worktrees or rewrite published history without explicit authorization.
- Centralize compatible bounded package/compiler caches and immutable assets; isolate mutable outputs when concurrency requires it. Use lockfiles, pinned toolchains, reproducible builds, accurate ignore/exclusion rules and cache/artifact retention. Do not back up regenerable junk unless necessary for reliable reconstruction; prove regeneration before removing the last usable copy.

### Verified recovery and efficient tooling
- Maintain one logical local encrypted, incremental, deduplicated, lossless recovery repository per project when needed. Preserve unique data and independent off-device recovery for irreplaceable data. Verify integrity, metadata fidelity and actual restoration before deleting anything that depends on a backup. Use bounded, configurable retention; no backups of backups or redundant competing local archives. Do not prune the last usable recovery point.
- Use Rustic as the owner-selected default recovery backend. Test the actual current CLI and backup/check/restore workflow; diagnose and repair encountered defects instead of rejecting it solely for an experimental label. Keep Restic as an explicit optional comparator/fallback; benchmark Kopia and ZPAQFranz when relevant. Never switch backends or migrate a repository silently. Use adaptive compression; maximum compression for cold data only when worthwhile. Compare ratio, speed, RAM, scratch space and lossless restoration. Use configured CLI adapters for Worktrunk, Agentdisk/Kondo audit, Czkawka/Dust, Git-Sizer and compatible Cargo/sccache/pnpm/uv caches. Agentdisk/Kondo classifications do not authorize deletion. Verify current interfaces, licensing and actual results; do not claim a tool is faster without measurements. See https://github.com/Herbertofury/Athena/tree/main/crates/storageguard for the implementation and tested command coverage.
- Shared production storage tooling is Rust-first, CLI-first, portable, responsive and event-driven; use StorageGuard (Athena shared engine, Project Constellation orchestration) when available, not ad hoc Python/PowerShell deletion scripts. If unavailable, prioritize read-only audit and a minimal safe Rust implementation; do not delay the primary development task. Enforce with editable local machine-readable policy, budgets, retention, lifecycle hooks and CI checks where supported; never claim these controls exist or passed without verification.

### Configurable protection and cleanup
- Never hardcode drive letters, protected installations or personal paths into the engine. Support editable GUI/CLI exclusions, managed roots, protected paths and deployment targets, with operation-specific permissions. Cleanup protection does not block otherwise authorized development, updates, deployment or testing. Removing an exclusion does not authorize deletion. Store machine-specific paths locally, not in shared source.
- Automatically clean only verified disposable task-owned resources no longer in use, when execution permissions allow. For existing or uncertain data, audit first; present ONE consolidated exact selectable cleanup manifest (paths, ownership, reasons, allocated/reclaimable bytes, recovery evidence) and obtain genuine user approval for the selected batch. Revalidate filesystem identities, policy, changes and active leases immediately before deletion. Skip anything changed, locked, active, ambiguous or protected. Do not traverse symlinks, junctions, mount points or reparse points during deletion; account for hardlinks and do not overstate reclaimed bytes. Never bypass platform permissions. If local deletion is restricted, provide the user a portable Rust executable and manifest for direct review and operation. No redundant per-file application confirmations after valid batch approval.

### Mandatory task start and closeout gate
- At task start: resolve canonical roots, verify protections and active workers, reuse existing environments, and check storage budgets. Do not create new roots or redundant artifacts. Delegate substantial auditing independently when available without interrupting the original task.
- Before completion: preserve and verify the intended work; run applicable tests and existing release/publish gates; commit/publish when authorized and applicable; clean verified task-owned scratch and integrated worktrees; audit retained builds, caches and backups; verify recoverability where relevant. Confirm protected resources and authorized deployment targets remain intact except for intended changes. Report before/after allocated usage and actual reclaimed space when measured, retained items and reasons, skipped items, recovery/test evidence and unresolved blockers. Never claim cleanup, restore, CI, deployment or publication succeeded without evidence. Unapproved destructive cleanup remains pending, not a reason to discard completed development.
- Every agent and sub-agent must inherit these rules. Maintain this owner policy across existing and future repositories, preserve unrelated instructions, and do not weaken or silently omit it. Use https://github.com/Herbertofury/Athena and https://github.com/Herbertofury/Project-Constellation for shared implementation rather than duplicate incompatible engines.
<!-- END OWNER STORAGE GOVERNANCE v1 -->
