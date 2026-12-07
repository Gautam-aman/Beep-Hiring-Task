1. Experience ranges used the last number, excluding eligible 0–2 and 1–3 year posts; now they use the minimum.
2. City aliases were case-sensitive; normalization now trims and case-folds before lookup.
3. Duplicate keys were case-sensitive; company/title/canonical-city keys now ignore case and surrounding spaces.
4. Added search(jobs, city=None, role_contains=None, fresher_only=True), returning normalized jobs newest first.
5. Added GET /jobs with city/q/fresher_only filters, JSON errors, and GET /health using Python's standard library.
6. Preserved all existing function names, the original tests, and all 325 source records; added search/API tests.
7. Threw away no source data or features; duplicate results retain the first post, as in the starter.
8. Reproduced 3 original failures; verified 30 passing tests with existing pytest 7.4.3 after package-index installation failed.
9. Added a non-root Docker setup (build unverified); GitHub push and deployment are left to the user as requested.
10. Limits: trusted schema/ISO dates, startup-only data loading, no pagination/authentication or production load testing.
