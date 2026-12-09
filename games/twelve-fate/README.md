# Twelve Fate — evaluation only

Upstream: https://github.com/windy341524-glitch/twelve-fate-cocos at
`f97bb71aa326e52d347151bb1c683c623e9b18ad` (project declares MIT). This is an
unapproved candidate, not a published game. Check asset provenance and all
third-party rights before any commercial release.

The owner requested an Android test APK to see the original game first. The
experimental workflow `.github/workflows/twelve-fate-test.yml` fetches that exact
source and attempts a debug APK using Cocos Creator 3.8.8 on a Windows runner.
It does not publish a GitHub Release or upload to a store. An Actions artifact,
if successfully built, normally requires GitHub access to download and expires;
verify access before promising a phone download. Game text is primarily Chinese.
The workflow is unverified until its run completes and the APK is tested.
