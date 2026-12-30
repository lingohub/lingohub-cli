# Changelog

All notable changes to the LingoHub CLI. Versions follow [semantic versioning](https://semver.org).

## 0.5.0 - 2026-12-31

- The bundled API V2 contract matches the deployed API again (257 operations). API V2 is in
  beta and this sync changes requests:
  - A push must say what it pushes: `pushToGit` and every `push<Provider>Integration` need
    either `is_all_resources=true` or `resource_ids`. The API refuses a push with neither or
    both, from every CLI version. Scripts that push without a body need
    `--field is_all_resources=true`
  - Project settings no longer have `comment_languages`. `source_description_mode`,
    `source_labels_and_limits_mode`, `source_status_mode` and `target_status_mode` say what a
    project does with each part of the comments in its files
  - Glossary term forms no longer have `inherited_by`: each language has its own text, or
    none. The API refuses a request that still sends the field
  - File names write their placeholders without a percent sign: `{language}` instead of
    `%{locale}`. Requests still accept the old spelling for now
  - Azure DevOps authentications have their own request with an optional `organization`. With
    it, Azure checks the token before it is stored
- New operations, all through `api call`:
  - `applyStackAutomations` applies label automations to the existing texts of a stack, and
    `getAutomationRun` shows how far that is
  - `setLinaEngineMode` sets who chooses a LINA's engines and settings
  - `updateProjectCrispHelpdeskIntegration` changes the Crisp Helpdesk integration
- `is_publish_on_push` says whether a push also publishes the translations (Contentful, Crisp,
  HubSpot, Storyblok and Zendesk), and `is_publish` overrides it for one push. In Crisp and
  Zendesk it only decides about new article translations: a translation that is already live
  changes right away, also with `false`
- LINAs have `reviewer_linguistic_engine_id`, and LINA's quality rules a `links` and a `numbers`
  rule
- Audit logs name the stack (`stack_id`, `stack_name`, also as filters) and record changes of
  automations and translation workflows
- New error codes: `workspace_locked` and `webhook_limit_reached`
- Fixed: `lingohub logout` keeps the stored key when the workspace is locked. It removed the
  key and said that the workspace manages it, although the key works again once the workspace
  is unlocked

## 0.4.0 - 2026-12-15

- The MCP server is gone: `lingohub api mcp-serve` no longer exists. AI agents that can run
  commands use the CLI directly (`api operations`, `api mcp-tools --operation`, `api call`).
  `api mcp-tools` stays and still prints operation input schemas offline
- The bundled API V2 contract matches the deployed API again (253 operations). API V2 is in
  beta and this sync removes fields:
  - `translateLina` keeps the texts and their translations for 30 days as a Quick Translation in
    the workspace's history (it stored nothing before), takes up to 50 texts instead of 10 and
    needs the workspace-level Quick Translation write permission instead of AI translation
    management
  - Quick Translations of files: `listQuickTranslations`, `getQuickTranslation` and
    `getQuickTranslationFormats` work with `api call`. The CLI cannot start one of files yet:
    `createQuickTranslation` and `estimateQuickTranslation` take several `file` parts, and
    `api upload` sends one. Nor can it download a translated file:
    `getQuickTranslationOutputContent` answers with a redirect, which the CLI does not follow
  - Not translatable is a text status only: segments no longer have `is_not_translatable` and
    `not_translatable_reason`, and `updateSegment` and `updateSegmentsBulk` no longer accept
    `is_not_translatable`. The texts of a segment that is not translatable have the status
    `NOT_TRANSLATABLE`
  - Automations can check a text's status (`STATUS`, `SOURCE_STATUS` and `PREVIOUS_STATUS`
    conditions with `status`), react to the `TEXT_STATUS_CHANGED` trigger and use the `IS_URL`
    and `IS_ONLY_PLACEHOLDERS` match modes
  - LINA's quality rules have a `script` rule (a translation without a letter of its language's
    script), and a style guide's language rules a `script` setting for languages written in more
    than one script
  - Audit logs name the AI app a change was made through (`ai_app`) and record MCP connections
    and security changes (target `SECURITY`)

## 0.3.1 - 2026-11-24

- The bundled API V2 contract matches the deployed API again. No operation, field or request
  shape changed:
  - `PATCH` and `PUT` operations document the `413` answer to a body over 25 MiB, as `POST`
    operations already did
  - Corrected descriptions: the `If-Match`, `Idempotency-Key` and rate-limit headers, the
    language-specific style guide settings (which languages accept them) and a stack's `lina_id`,
    which needs the stack's languages management permission

## 0.3.0 - 2026-11-17

- The bundled API V2 contract matches the current API (OpenAPI 3.1, 247 operations). API V2 is
  in beta and this sync removes and renames operations:
  - Texts are part of their segment: `getSegment` and `listSegments` return them, `updateSegment`
    changes them through a `texts` map and `transitionSegment` changes a text's status. The
    `getText`, `listTexts`, `updateText` and `transitionText` operations are gone
  - Batches are atomic and return the created keys or changed segments as a list:
    `createKeysBulk`, `updateSegmentsBulk` and `transitionSegmentsBulk` (previously
    `updateTextsBulk` and `transitionTextsBulk`). The per-item `BULK_RESULT` and its
    `bulk_incomplete` error no longer exist; a rejected batch is an ordinary API error
  - Project settings are one document: `getProjectSettings` and `updateProjectSettings` replace
    the format, key, placeholder, import and export settings operations
  - An integration is changed with `updateProject<Provider>Integration`, which replaces the Git
    connection, sync, push and selection settings operations and the content selection settings;
    `sync<Provider>Integration` replaces `create<Provider>Sync`
  - `updateKey` renames a key (`renameKey` is gone); `listImportChanges` replaces the import
    resource and text change lists; LINA quality checks use `getLinaQualityCheckSettings` and
    `updateLinaQualityCheckSettings`; an audit log entry and a webhook delivery carry their
    changes and request inline
  - `translateLina` takes plain texts and returns the results in the order of the input
  - No longer part of API V2: creating, revoking and rotating workspace API keys and their
    permissions, CDN keys, deleting distributions and releases, activating a release, release
    and LINA run logs, cancelling imports and LINA runs, import inspection, CSV rows and
    workspace-wide capabilities (`getProjectCapabilities` remains)
- `lingohub api download-distribution-release` reads the download link from the release itself
  and refuses a release that has not succeeded
- `lingohub api wait getLinaExecution` takes `--path linaExecutionId=...` (was `executionId`)
- `deleteProjectLanguage` keeps the stack language unless
  `--query delete_unused_stack_language=true` is passed; it used to delete an unused one by default
- The interactive `lingohub stack create` asks for the name and source language; stacks no longer
  take a type on creation
- `lingohub api mcp-tools` and `api mcp-serve` describe nullable inputs as the API does and
  expose 245 JSON operations

## 0.2.3 - 2026-11-10

- The bundled API V2 contract matches the current API: segments and new keys no longer have an
  `ai_context` field (LINA reads a segment's `description` instead), and GPT 6 Luna, GPT 6.1
  Terra, GPT 6.1 Sol, Gemini 3.8 Flash, Claude Haiku 5.5, Claude Sonnet 5.5 and Claude Opus 5.5
  are known linguistic engine models

## 0.2.2 - 2026-11-07

- The bundled API V2 contract matches the current API: the Tasks operations are gone, and
  Mistral Large 4 is a known linguistic engine model

## 0.2.1 - 2026-11-05

- `lingohub tui` keeps working when the API stops sending a workspace's last activity and a
  project's open-source flag; the dashboard no longer shows either value

## 0.2.0 - 2026-11-05

- `lingohub login` signs in through the browser: after you confirm the login in the LingoHub app,
  it stores a new personal API key in `~/.lingohub`, so keys no longer need to be copied by hand
- `lingohub logout` revokes the stored API key and removes it from `~/.lingohub`
- `lingohub api call deleteApiKey` revokes the personal API key that makes the request

## 0.1.0 - 2026-11-04

First public release.

- `lingohub` command for the LingoHub API V2 (public beta): workspace, stack, project and
  style guide commands, generic operation calls, uploads, downloads and job polling
- `lingohub tui` terminal dashboard and `lingohub api mcp-serve` MCP server
- Installers for macOS, Linux and Windows, a Homebrew formula and static Linux binaries
- `lingohub upgrade` and a daily update notice in interactive terminals
