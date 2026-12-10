# Graph Report - helpers-pwr  (2026-12-10)

## Corpus Check
- 61 files · ~78,025 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: .woff2 9, (none) 4, .css 4)

## Summary
- 1340 nodes · 3423 edges · 72 communities (60 shown, 12 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 24 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `480c0f71`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- admin.py
- routes/game.py
- app/__init__.py
- cert.js
- test_iter4.py
- graj.js
- admin.js
- new_session
- h
- with
- test_v3.py
- test_iter7.py
- test_iter3.py
- $
- partners.py
- wolontariusz.js
- config.py
- routes/legal.py
- test_api.py
- app/game.py
- main.py
- login.js
- now_iso
- test_lecture.py
- stoisko.js
- app
- environment
- login.py
- setMessage
- volunteer.py
- now
- admin_test.py
- Dokumentacja techniczna
- Polityka prywatności
- infopack.js
- Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”
- connect
- infopack.py
- app/legal.py
- seed
- lokalnie.sh script
- conftest.py
- db.py
- auth.py
- security_headers
- Throttle
- stats.py
- today
- get_dictionary
- BaseModel
- Connection
- submit_token
- post
- any_staff
- warsaw_date
- qrtoken.py
- _admin_tag
- secret_key
- day_bounds
- create_volunteer
- FastAPI
- render
- booth_by_screen_token

## God Nodes (most connected - your core abstractions)
1. `$` - 124 edges
2. `h()` - 61 edges
3. `api()` - 60 edges
4. `connect()` - 58 edges
5. `new_session()` - 54 edges
6. `tx()` - 46 edges
7. `volunteer()` - 39 edges
8. `now_iso()` - 33 edges
9. `setMessage()` - 32 edges
10. `vote()` - 29 edges

## Surprising Connections (you probably didn't know these)
- `test_force_win()` --calls--> `connect()`  [EXTRACTED]
  tests/test_admin_test.py → app/db.py
- `test_migration_on_fresh_db_and_seed_never_overwrites_edits()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter7.py → app/db.py
- `test_admin_ignores_time_limits()` --calls--> `now()`  [EXTRACTED]
  tests/test_accounts.py → app/config.py
- `test_settings_and_facebook_in_config()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter4.py → app/db.py
- `conn()` --calls--> `connect()`  [EXTRACTED]
  tests/conftest.py → app/db.py

## Import Cycles
- 2-file cycle: `app/db.py -> app/legal.py -> app/db.py`

## Communities (72 total, 12 thin omitted)

### Community 0 - "admin.py"
Cohesion: 0.15
Nodes (15): days(), get_booth_hours(), get_booth_screen(), get_dictionary(), get_play_link(), get_students(), HoursIn, list_booths() (+7 more)

### Community 1 - "routes/game.py"
Cohesion: 0.16
Nodes (13): attempts_left(), booth_pool(), create_session(), enter(), EnterIn, game_state(), _LimitReached, me() (+5 more)

### Community 2 - "app/__init__.py"
Cohesion: 0.10
Nodes (19): change_password(), ChangePasswordIn, _default_hash(), default_password_state(), DefaultPasswordIn, EmailsIn, _matches(), parse_emails() (+11 more)

### Community 3 - "cert.js"
Cohesion: 0.09
Nodes (39): C, canvasBlob(), DATE_LONG, dateLong(), drawCampaignWordmark(), drawCard(), drawFrame(), drawGenotypeRow() (+31 more)

### Community 4 - "test_iter4.py"
Cohesion: 0.08
Nodes (33): add_points(), always_win(), eng(), exhaust(), put_students(), roll(), test_cup_day_filter_uses_warsaw_day(), test_engagement_day_filter() (+25 more)

### Community 5 - "graj.js"
Cohesion: 0.07
Nodes (66): boothText(), formatWarsawLong(), getConfig(), SHAPE_ICONS, SHAPE_NAMES, sleep(), storageGet(), storageRemove() (+58 more)

### Community 6 - "admin.js"
Cohesion: 0.11
Nodes (48): allWins, booths, checkLine(), deadlineText(), faculties, fillDeadline(), guard(), initAdmin() (+40 more)

### Community 7 - "new_session"
Cohesion: 0.10
Nodes (15): test_arm_not_consumed_when_limit_reached(), test_arm_win_wins_even_after_has_won(), test_force_win(), test_reset_my_game(), test_test_tools_off_without_env(), test_volunteer_and_anonymous_forbidden(), new_session(), test_admin_summary_game_by_day() (+7 more)

### Community 8 - "h"
Cohesion: 0.17
Nodes (24): genotypeCell(), graphicButton(), graphicMsg(), renderWins(), makeGraphic(), showDownload(), h(), renderPips() (+16 more)

### Community 9 - "with"
Cohesion: 0.06
Nodes (35): jobs, obraz, testy, name, needs, runs-on, steps, on (+27 more)

### Community 10 - "test_v3.py"
Cohesion: 0.10
Nodes (35): claim(), cup_token(), test_admin_add_vote(), test_cup_qr_closed_outside_booth_dates(), test_volunteer_permissions(), test_vote_flow(), test_vote_invalid_dictionary(), volunteer() (+27 more)

### Community 11 - "test_iter7.py"
Cohesion: 0.08
Nodes (15): always_win(), build_old_db(), cup_token_now(), real_win(), roll(), set_clock(), test_cup_closes_at_deadline_boundary(), test_migration_on_fresh_db_and_seed_never_overwrites_edits() (+7 more)

### Community 12 - "test_iter3.py"
Cohesion: 0.09
Nodes (25): enter(), test_admin_delete_vote(), test_dictionary_put(), vote(), force_matches(), roll(), test_actual_vote_gives_twenty(), test_best_today() (+17 more)

### Community 13 - "$"
Cohesion: 0.14
Nodes (25): fillBoothSelects(), showCredentials(), updateTestLinks(), $, barState, CATEGORIES, categorySplit(), countUp() (+17 more)

### Community 14 - "partners.py"
Cohesion: 0.14
Nodes (11): add_partner(), delete_partner(), list_partners(), order_partners(), OrderIn, partner_file(), PartnerIn, partners_dir() (+3 more)

### Community 15 - "wolontariusz.js"
Cohesion: 0.17
Nodes (28): qrUrl(), applyClosed(), CATS, checkClose(), clearSelection(), closeStep(), closeUrl(), ctx (+20 more)

### Community 16 - "config.py"
Cohesion: 0.05
Nodes (39): contest_deadline(), cup_closed(), cup_closed_message(), cup_deadline(), _db_setting(), _deadline(), env_deadline(), format_pl() (+31 more)

### Community 17 - "routes/legal.py"
Cohesion: 0.15
Nodes (19): format_updated(), admin_create(), admin_delete(), admin_get(), admin_list(), admin_preview(), admin_update(), admin_version() (+11 more)

### Community 18 - "test_api.py"
Cohesion: 0.09
Nodes (17): _first_vote(), seed_regs(), test_admin_list_votes(), test_admin_patch_vote(), test_admin_patch_vote_404_and_roles(), test_admin_patch_vote_invalid(), test_admin_summary_day_vs_all(), test_admin_summary_new_counts() (+9 more)

### Community 19 - "app/game.py"
Cohesion: 0.16
Nodes (12): is_win(), make_match(), new_genotype(), pick_matches(), random_genotype(), roll(), count_matches(), test_make_match_exact_positions() (+4 more)

### Community 20 - "main.py"
Cohesion: 0.14
Nodes (7): ekran(), favicon(), old_cup(), old_panels(), _screen_booth(), stoisko(), zajecia()

### Community 21 - "login.js"
Cohesion: 0.20
Nodes (17): confirmBooth(), COORDINATOR_SECTIONS, enter(), init(), loadBoothChoices(), lsGet(), lsSet(), maybeRedirect() (+9 more)

### Community 22 - "now_iso"
Cohesion: 0.14
Nodes (14): now_iso(), _apply(), approve_closure(), close_day(), close_day_status(), CountIn, delete_closure(), _get() (+6 more)

### Community 23 - "test_lecture.py"
Cohesion: 0.14
Nodes (8): screen_token(), test_booth_screen_rotation_invalidates_old_link(), test_lecture_booth_ignores_booth_dates(), test_lecture_code_is_memorable_on_rotation(), test_lecture_code_opens_screen_without_login(), test_lecture_rotation_keeps_old_code_working(), test_screen_with_bad_token_is_404_and_hides_play_path(), test_screen_with_good_token_works_without_login()

### Community 24 - "stoisko.js"
Cohesion: 0.26
Nodes (9): renderGenotype(), shapeEl(), lastPart, poll(), segments, showBadScreenLink(), showScreenNotice(), showState() (+1 more)

### Community 25 - "app"
Cohesion: 0.12
Nodes (15): container_name, env_file, environment, image, logging, ports, restart, volumes (+7 more)

### Community 26 - "environment"
Cohesion: 0.12
Nodes (15): build, command, environment, image, ports, volumes, ADMIN_SECRET, COOKIE_SECURE (+7 more)

### Community 27 - "login.py"
Cohesion: 0.23
Nodes (8): set_staff_cookie(), _booth_view(), BoothIn, choose_booth(), login(), LoginIn, logout(), me()

### Community 28 - "setMessage"
Cohesion: 0.19
Nodes (18): openLegalEditor(), setMessage(), buildFaculties(), buildYears(), choose(), form, ICONS, init() (+10 more)

### Community 29 - "volunteer.py"
Cohesion: 0.15
Nodes (6): resolve_booth(), code_status(), cup_qr(), cup_qr_status(), CupQrIn, me()

### Community 30 - "now"
Cohesion: 0.22
Nodes (13): now(), current(), set_clock(), test_booth_state_play_path_only_for_staff(), test_expired_pass_gives_403_even_when_exhausted(), test_expired_qr_token_rejected_at_enter(), test_pass_is_per_booth_and_expires(), test_qr_token_validity_window() (+5 more)

### Community 31 - "admin_test.py"
Cohesion: 0.14
Nodes (14): arm_win(), fake_registrations(), FakeIn, force_win(), ForceWinIn, reset_my_game(), status(), wipe() (+6 more)

### Community 32 - "Dokumentacja techniczna"
Cohesion: 0.07
Nodes (25): Aktualizacja, Dokumentacja techniczna, Dokumenty prawne, Jak powstaje obraz, Jednorazowa konfiguracja GHCR, Konkurs i Token Losu, Limit prób, Migracja z obecnego wdrożenia (+17 more)

### Community 33 - "Polityka prywatności"
Cohesion: 0.18
Nodes (10): 1. Informacje ogólne, 2. Administratorzy danych, 3. Jakie dane przetwarza Serwis, 4. Pliki cookies i pamięć przeglądarki, 5. Dostawcy usług i przekazywanie danych, 6. Konkurs „HLA Match Maker” (Facebook), 7. Prawa osób, których dane dotyczą, 8. Zautomatyzowane decyzje (+2 more)

### Community 34 - "infopack.js"
Cohesion: 0.36
Nodes (11): formatWarsaw(), storageSet(), guard(), initInfopack(), insertAtCursor(), loadAdmin(), loadViewer(), readBase64() (+3 more)

### Community 35 - "Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”"
Cohesion: 0.20
Nodes (9): § 1. Postanowienia ogólne, § 2. Cele, § 3. Zasady korzystania z Symulatora, § 4. Konkurs – uczestnicy i zadanie, § 5. Komisja i ocena, § 6. Nagrody i prawa autorskie, § 7. Dane osobowe, § 8. Reklamacje i postanowienia końcowe (+1 more)

### Community 36 - "connect"
Cohesion: 0.17
Nodes (20): db_path(), bootstrap_booths(), connect(), get_db(), init_db(), test_migration_drops_major(), test_bootstrap_booths(), test_migration_allows_coordinator_role() (+12 more)

### Community 37 - "infopack.py"
Cohesion: 0.13
Nodes (14): data_dir(), get_setting(), admin_get_infopack(), admin_preview_infopack(), admin_put_infopack(), admin_upload_image(), get_infopack(), ImageIn (+6 more)

### Community 38 - "app/legal.py"
Cohesion: 0.13
Nodes (5): consent_updated_at(), published(), _update_untouched(), _asset_version(), test_seed_update_leaves_manually_edited_document()

### Community 40 - "seed"
Cohesion: 0.21
Nodes (8): set_setting(), seed(), split_title(), upgrade_seed_version(), test_ensure_lecture_booth_copies_old_settings_token(), test_previous_seed_hashes_are_not_the_current_text(), test_seed_update_replaces_untouched_v1_only_once(), test_retired_cup_regulations()

### Community 44 - "conftest.py"
Cohesion: 0.16
Nodes (6): admin(), booth(), client(), conn(), other_clients(), _ensure_infopack_router()

### Community 45 - "db.py"
Cohesion: 0.13
Nodes (15): _add_column(), _backfill_wins(), create_booth(), _drop_column(), ensure_lecture_booth(), fresh_genotype(), genotype_taken(), get_booth_hours() (+7 more)

### Community 48 - "auth.py"
Cohesion: 0.13
Nodes (9): clear_staff_cookie(), ensure_game_session(), _game_signer(), new_game_token(), read_game_token(), require_coordinator(), require_volunteer(), set_game_cookie() (+1 more)

### Community 49 - "security_headers"
Cohesion: 0.25
Nodes (3): dev_no_cache(), security_headers(), validation_error()

### Community 54 - "stats.py"
Cohesion: 0.23
Nodes (5): admin_stats(), engagement(), _faculty_rows(), live(), _wz()

### Community 56 - "today"
Cohesion: 0.22
Nodes (5): today(), booth_open(), booth_state(), _booth_state(), screen_state()

### Community 57 - "get_dictionary"
Cohesion: 0.24
Nodes (7): get_dictionary(), get_students(), _seed(), set_dictionary(), with_other_last(), put_dictionary(), put_students()

### Community 58 - "BaseModel"
Cohesion: 0.15
Nodes (12): BoothIn, BoothPatch, _check_range(), create_booth(), DictionaryIn, Faculty, _iso_date(), patch_booth() (+4 more)

### Community 59 - "Connection"
Cohesion: 0.18
Nodes (10): _deadline_view(), delete_booth(), delete_volunteer(), delete_vote(), get_settings(), _local_minute(), _normalize_deadline(), _only_volunteers() (+2 more)

### Community 60 - "submit_token"
Cohesion: 0.24
Nodes (5): check_token(), normalize_token(), submit_token(), unsubmit_token(), _win()

### Community 61 - "post"
Cohesion: 0.18
Nodes (9): tx(), add_vote(), PasswordIn, reset_all_stats(), reset_genotype(), reset_stats(), reset_volunteer_password(), rotate_booth_screen() (+1 more)

### Community 62 - "any_staff"
Cohesion: 0.31
Nodes (4): any_staff(), current_staff(), optional_game_session(), optional_staff()

### Community 63 - "warsaw_date"
Cohesion: 0.22
Nodes (5): warsaw_date(), _csv(), export_csv(), summary(), donor_filter()

### Community 64 - "qrtoken.py"
Cohesion: 0.36
Nodes (4): _minute(), seconds_to_change(), _token(), valid()

### Community 65 - "_admin_tag"
Cohesion: 0.29
Nodes (5): _admin_tag(), check_admin_secret(), hash_tag(), verify_login(), admin_secret()

### Community 66 - "secret_key"
Cohesion: 0.29
Nodes (3): _staff_serializer(), secret_key(), test_old_pin_cookie_session_no_longer_valid()

### Community 67 - "day_bounds"
Cohesion: 0.29
Nodes (4): day_bounds(), category_counts(), test_fake_registrations(), test_new_session_from_vote_has_coarse_created_at()

### Community 68 - "create_volunteer"
Cohesion: 0.29
Nodes (6): _check_role(), create_volunteer(), _password(), RoleIn, set_volunteer_role(), VolunteerIn

### Community 69 - "FastAPI"
Cohesion: 0.40
Nodes (3): legal_contact(), render_markdown(), lifespan()

### Community 70 - "render"
Cohesion: 0.40
Nodes (3): _page(), handler(), render()

## Knowledge Gaps
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `$` connect `$` to `infopack.js`, `cert.js`, `graj.js`, `admin.js`, `h`, `wolontariusz.js`, `login.js`, `stoisko.js`, `setMessage`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `admin.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1471861471861472 - nodes in this community are weakly interconnected._
- **Why does `tx()` connect `post` to `routes/game.py`, `app/__init__.py`, `connect`, `create_volunteer`, `app/legal.py`, `infopack.py`, `seed`, `db.py`, `partners.py`, `config.py`, `routes/legal.py`, `now_iso`, `get_dictionary`, `BaseModel`, `Connection`, `submit_token`, `volunteer.py`, `admin_test.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `app/__init__.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10158730158730159 - nodes in this community are weakly interconnected._
- **Why does `new_session()` connect `new_session` to `test_iter4.py`, `test_v3.py`, `test_iter7.py`, `test_iter3.py`, `test_api.py`, `test_lecture.py`, `now`, `admin_test.py`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Should `cert.js` be split into smaller, more focused modules?**
  _Cohesion score 0.09291521486643438 - nodes in this community are weakly interconnected._
- **Should `test_iter4.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08115942028985507 - nodes in this community are weakly interconnected._