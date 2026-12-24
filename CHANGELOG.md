# Changelog

## [3.1.0](https://github.com/OutlastTrialsStats/totstats-monitor/compare/v3.0.0...v3.1.0) (2026-12-24)


### Features

* **i18n:** add Turkish translation ([dc9cb97](https://github.com/OutlastTrialsStats/totstats-monitor/commit/dc9cb970efc9bc6b1a1b893b1fa76a379a6ec319))
* **i18n:** add Turkish translation ([0f4c325](https://github.com/OutlastTrialsStats/totstats-monitor/commit/0f4c3251fb617e086dc6aeb695ea36162e9cf81c)), refs [#32](https://github.com/OutlastTrialsStats/totstats-monitor/issues/32)
* **i18n:** translate program and difficulty names ([19bda59](https://github.com/OutlastTrialsStats/totstats-monitor/commit/19bda5959d35284d31a6a2818a0fc48636b50fcb))
* **i18n:** translate program and difficulty names ([b9faab4](https://github.com/OutlastTrialsStats/totstats-monitor/commit/b9faab471d0954ca4ce10f886b62fa46e3de0661))
* single instance, main window with settings and a dark installer ([#45](https://github.com/OutlastTrialsStats/totstats-monitor/issues/45)) ([c997156](https://github.com/OutlastTrialsStats/totstats-monitor/commit/c997156c7b2b502df1a533f71d3a3acceb41cd15))
* **ui:** redesign the Discord status window ([1724eb0](https://github.com/OutlastTrialsStats/totstats-monitor/commit/1724eb06dd0934baa5ee2b8efa51e22e07acd769))
* **ui:** redesign the Discord status window ([b04cc24](https://github.com/OutlastTrialsStats/totstats-monitor/commit/b04cc2498f1a45b0e23a7118b957bc84c9f125f8))


### Bug Fixes

* **ui:** follow-ups from the review of the status window redesign ([5927b27](https://github.com/OutlastTrialsStats/totstats-monitor/commit/5927b27f95e9ce85f3d985429c70b117cdac279a))
* **ui:** follow-ups from the review of the status window redesign ([d1f3d82](https://github.com/OutlastTrialsStats/totstats-monitor/commit/d1f3d82437384445f60744a49376078681d2ce34))


### Dependencies

* bump ruff from 0.17.5 to 0.17.6 ([6684a81](https://github.com/OutlastTrialsStats/totstats-monitor/commit/6684a81f1ca20268e3d727ecca69863ad13a7b7a))
* bump ruff from 0.17.6 to 0.17.7 ([#44](https://github.com/OutlastTrialsStats/totstats-monitor/issues/44)) ([e546812](https://github.com/OutlastTrialsStats/totstats-monitor/commit/e546812ceeeda049914ca8c22984ed1c4c420422))
* bump ruff from 0.17.7 to 0.17.8 ([#46](https://github.com/OutlastTrialsStats/totstats-monitor/issues/46)) ([b713a3e](https://github.com/OutlastTrialsStats/totstats-monitor/commit/b713a3e5e4ad22951a4f45004bd925f8f5ddd776))

## [3.0.0](https://github.com/OutlastTrialsStats/totstats-monitor/compare/v2.1.1...v3.0.0) (2026-11-24)


### ⚠ BREAKING CHANGES

* the Windows download is now the installer TOTStatsMonitor-Setup.exe instead of TOTStatsMonitor.exe.

### Features

* add languages, customizable Discord status and new logo ([da1ec6b](https://github.com/OutlastTrialsStats/totstats-monitor/commit/da1ec6bd716a319fd18b7e3af7b4272356c4bf85))
* ship a Windows installer and a Linux build ([4297b0f](https://github.com/OutlastTrialsStats/totstats-monitor/commit/4297b0f9d7e049698adf45d847b799928d990847))


### Dependencies

* bump pillow from 12.3.0 to 13.0.0 ([28f38da](https://github.com/OutlastTrialsStats/totstats-monitor/commit/28f38dae037c1397b15631e99025254bca4d9b85))
* bump pyinstaller from 6.21.0 to 6.22.3 ([cd52fc7](https://github.com/OutlastTrialsStats/totstats-monitor/commit/cd52fc7046a534d00ce9d1a6f7e6c220dec477bd))
* bump pytest from 9.1.1 to 9.2.0 ([0c27c59](https://github.com/OutlastTrialsStats/totstats-monitor/commit/0c27c5900cf3ebf55178cd62b8083bd3e2e7b0ad))
* bump ruff from 0.16.1 to 0.17.5 ([2d3c745](https://github.com/OutlastTrialsStats/totstats-monitor/commit/2d3c7453bdfe802da02f327f0b28d21bd65dfbf0))

## [2.1.1](https://github.com/OutlastTrialsStats/totstats-monitor/compare/v2.1.0...v2.1.1) (2026-11-01)


### Bug Fixes

* **presence:** stop a leftover trial from keeping its banner outside a trial ([4a56fb6](https://github.com/OutlastTrialsStats/totstats-monitor/commit/4a56fb6fa0c846e0755d5f77ef0b2a7a1000d56a))

## [2.1.0](https://github.com/OutlastTrialsStats/totstats-monitor/compare/v2.0.1...v2.1.0) (2026-10-24)


### Features

* **presence:** load the trial catalog from the website trials.json ([6e5bdef](https://github.com/OutlastTrialsStats/totstats-monitor/commit/6e5bdef1844f88e2b98022b9cbba80bf69efd692))
* **presence:** read the own presence from the TOTStats live endpoint ([426d205](https://github.com/OutlastTrialsStats/totstats-monitor/commit/426d2054fd6b102fb17a8333b10c85a6185e14f0))


### Code Refactoring

* **presence:** drop the catalog ETag cache and the token-bucket rate limiter ([2cfe1a0](https://github.com/OutlastTrialsStats/totstats-monitor/commit/2cfe1a03bd0784bfdd175e3adfed54208100379c))
* simplify the monitor now that the live endpoint is the only presence source ([1643f1b](https://github.com/OutlastTrialsStats/totstats-monitor/commit/1643f1b124a499e42381f24c907a1ab1fb08801a))

## [2.0.1](https://github.com/OutlastTrialsStats/totstats-monitor/compare/v2.0.0...v2.0.1) (2026-08-05)


### Miscellaneous Chores

* Update Discord integration assets and README visuals ([e1c7c03](https://github.com/OutlastTrialsStats/totstats-monitor/commit/e1c7c0328581547dcd62cd5c7f872331983260ba))

## [2.0.0](https://github.com/OutlastTrialsStats/totstats-monitor/compare/v1.2.1...v2.0.0) (2026-08-05)


### ⚠ BREAKING CHANGES

* Introduce trial catalog and Discord Rich Presence integration

### Features

* Add changelog sections and commit convention documentation ([ef4adf6](https://github.com/OutlastTrialsStats/totstats-monitor/commit/ef4adf64ec40d411a3bb387c557ad318349c6e1a))
* Add changelog sections and commit convention documentation ([7f3b55a](https://github.com/OutlastTrialsStats/totstats-monitor/commit/7f3b55a7872bd930ed865d9aa6d1c4cacba23648))
* Add release automation workflow using release-please and update build process ([187b6b0](https://github.com/OutlastTrialsStats/totstats-monitor/commit/187b6b0890aaaea8c159093149e2e4d1480c11d9))
* Add release automation workflow using release-please and update… ([6be4a94](https://github.com/OutlastTrialsStats/totstats-monitor/commit/6be4a94757efec5f0da597aa4421ed78d4bee3ae))
* Introduce trial catalog and Discord Rich Presence integration ([a9634de](https://github.com/OutlastTrialsStats/totstats-monitor/commit/a9634de153979d9faf78cbff30dcd671d9925445))
* Track session start time for Discord presence integration ([564c542](https://github.com/OutlastTrialsStats/totstats-monitor/commit/564c542fe853c5ed948df536298070e05360d891))


### Code Refactoring

* Remove extensive comments and improve log enrichments for Discord presence ([5ba0949](https://github.com/OutlastTrialsStats/totstats-monitor/commit/5ba0949b68e397f8c7606c616ef81b0ed952097c))


### Dependencies

* bump googleapis/release-please-action from 4 to 5 ([6d2be37](https://github.com/OutlastTrialsStats/totstats-monitor/commit/6d2be37312bb7aa92bb8a82510d13ee7091eb1e5))

## [1.2.1](https://github.com/OutlastTrialsStats/contribute-data/compare/v1.2.0...v1.2.1) (2026-04-02)

### Continuous Integration

* Reworked build workflow: permissions, Python version, pip cache; release action bumped to v2
* Added Dependabot configuration for GitHub Actions and pip

### Dependencies

* Bump actions/checkout from 4 to 6
* Bump actions/setup-python from 5 to 6
* Bump actions/upload-artifact from 4 to 7

> Note: `__version__` was not bumped for this release — the shipped executable reports 1.2.0
> internally. Fixed as part of the release automation setup.

## [1.2.0](https://github.com/OutlastTrialsStats/contribute-data/compare/v1.1.0...v1.2.0) (2026-04-02)

### Features

* System tray support with Status, Console and Uninstall menu entries
* Self-installation to `%LOCALAPPDATA%\TOTStatsMonitor\` including autostart management
* `build.py` as local/CI build script generating the Windows VERSIONINFO resource

### Bug Fixes

* Reworked logging and autostart handling, added UI queue for main thread tasks
* Force UTF-8 encoding when reading the version from the source file

## [1.1.0](https://github.com/OutlastTrialsStats/contribute-data/releases/tag/v1.1.0) (2025-12-24)

### Features

* First published version: log monitor reporting player IDs to the contribute API
* PyInstaller build pipeline producing `TOTStatsMonitor.exe`

### Bug Fixes

* Handle HTTP 208 responses from the contribute API correctly
