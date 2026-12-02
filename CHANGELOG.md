# Changelog

All notable changes to this project are documented in this file.

## 0.9.4

- Translate Home Assistant actions and notifications into English and Italian.
  Notifications use the instance language and fall back to English. Technical
  diagnostics use English.
- Use consistent preview and synchronization button names for one area and all
  areas.
- Verify that the optional Alexa group prefix can be left blank or cleared.

## 0.9.3

- Make the group name prefix, excluded areas and synchronization switches optional
  in the options form, retaining their defaults and existing switch settings.
- Allow an existing prefix, area exclusion list, extra headers or manual endpoint
  mappings to be cleared without restoring their previous values.
- Make authentication account selectors optional while validating the selected
  authentication method; replace stale account defaults with available accounts.
- Cover omitted, blank and populated optional fields in new configurations and
  reconfiguration, plus options clearing and write-gate defaults, with real Home
  Assistant smoke tests.

## 0.9.2

- Load only the selected authentication provider during entry setup. A failed
  Alexa Media Player installation no longer blocks Alexa Devices or cookie-based
  configurations, or access to the reconfiguration flow.
- Keep normal startup retries when the selected provider is unavailable, with an
  error explaining how to choose another authentication method.
- Cover independent provider startup and failure handling in the real Home
  Assistant smoke test.

## 0.9.1

- Initialize the area selector's options before Home Assistant registers its
  capabilities, fixing an AttributeError that prevented the selector from being
  created on startup.
- Cover capability reads before entity startup and option-cache refresh in the
  real Home Assistant smoke test.

## 0.9.0

- Add preview-gated area and whole-house synchronization, persistent area selection,
  last-result sensor, Activity reporting and redacted diagnostics.
- Add HA entity aliases, account-scoped Echo serial matching, and live Alexa Devices
  authentication alongside Alexa Media Player and captured cookies.
- Add optional floor groups, area exclusions, group prefixes, climate/child-lock
  filters and debounced/hourly automatic sync.
- Add opt-in HA Cloud exposure matching and rate-limited missing-device resend.
- Persist area/floor group ownership; follow renames and guard retirement with a
  15-minute delay, bulk-removal limits and preservation of manual members.
- Preserve MatterHub matching, Italian legacy-room migration and guarded stale
  endpoint cleanup. Save partial writes and block duplicate group creation retries.
- Synchronization writes now default to disabled, including on upgrade; enable
  them explicitly in Configure. Stale-endpoint cleanup retains its separate consent.
- Include upstream attribution in NOTICE and expand safety/compatibility tests.

## 0.8.3

- Restricted automatic synchronization to configured endpoint models, Echo
  devices, Amazon-manufactured devices, and explicit manual mappings.
- Hardened stale-endpoint deletion so only unambiguous Home Assistant
  `entity_id` sources can be classified as obsolete.
- Preferred an entity ID extracted from the Home Assistant endpoint description
  over an opaque Alexa serial number.
- Fixed HACS validation checkout and pinned GitHub Actions to exact revisions.
- Added runtime and API regression coverage for endpoint filtering and cleanup.

## 0.8.2

- Echo endpoints with one exact, unique Home Assistant entity/area match now
  participate in normal room synchronization.
- Alexa clients without a safe HA match remain untouched and are reported in
  the device-room inventory.

## 0.8.1

- Added a full room-membership inventory for Amazon/Echo devices, including
  expected HA area, recognized Alexa room groups, and unrelated groups.
- Reports Amazon/Echo devices that are missing from their expected room or
  belong to multiple recognized rooms.
- Applies additions before removals so a failed Alexa request cannot leave an
  endpoint temporarily without its intended room.

## 0.8.0

- Added Alexa room-name auditing to every synchronization preview.
- Reports Echo/Alexa devices that belong to a room whose name differs from the
  corresponding Home Assistant area.
- Safely recognizes legacy Italian room names that differ only by articles or
  prepositions, such as `Camera da letto` and `Camera Letto`.
- Synchronization now removes mapped endpoints from these high-confidence
  legacy room aliases while leaving unrelated Alexa groups untouched.

## 0.7.0

- Added buttons to preview and delete stale Home Assistant Alexa endpoints.
- Added a two-step, 10-minute cleanup guard: deletion is limited to the exact
  candidates returned by the latest preview and every endpoint is revalidated.
- Added detailed cleanup preview and completion notifications.

## 0.6.0

- Added richer Alexa endpoint discovery, including Home Assistant skill origin,
  source entity IDs, descriptions, and legacy appliance identifiers.
- Added a read-only cleanup preview for Alexa endpoints whose HA entity no
  longer exists.
- Added guarded, explicit deletion of selected stale Home Assistant endpoints.

## 0.5.1

- Clarified that unmatched items are Alexa-side endpoints.
- Added Alexa endpoint ID, category, model, source serial/entity ID, and the
  reason a safe Home Assistant match could not be made to verification output.

## 0.5.0

- Added `button.alexa_room_sync_verify` to run a read-only verification.
- Added `button.alexa_room_sync_sync` to run the synchronization.
- Added persistent Home Assistant notifications for verification differences,
  synchronization results, and Alexa API errors.

## 0.4.0

- Added Alexa Media Player shared authentication.
- Added local Home Assistant brand icon and logo assets.
- Added HACS metadata and GitHub validation workflows.
- Expanded public installation, security, and usage documentation.

## 0.3.0

- Added stable MatterHub `entity_id` matching through Alexa serial numbers.
- Added automatic Alexa room creation.
- Expanded endpoint discovery beyond a single model filter.

## 0.1.0

- Initial preview and apply services using a captured Alexa HAR session.
