# Graph Report - helpers-pwr  (2026-12-10)

## Corpus Check
- 75 files · ~82,169 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 20 file(s) not represented in the graph (top: .woff2 9, .css 6, (none) 4)

## Summary
- 1507 nodes · 3650 edges · 138 communities (53 shown, 85 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 29 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `64c77d9d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- game.py
- cert.js
- test_iter4.py
- graj.js
- admin.js
- vote
- h
- with
- test_v3.py
- test_iter7.py
- test_iter3.py
- main.py
- partners.py
- wolontariusz.js
- config.py
- test_api.py
- logic.py
- app/db.py
- login.js
- statystyki.js
- test_lecture.py
- gra-admin.js
- app
- environment
- setMessage
- dayclose.py
- qrtoken.py
- test_iter3.py
- Dokumentacja techniczna
- Polityka prywatności
- gra/routes/admin.py
- Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”
- booths_public
- routes/legal.py
- now_iso
- lokalnie.sh script
- test_accounts.py
- get_setting
- claim
- auth.py
- security_headers
- Throttle
- any_staff
- accounts.py
- akcja/routes/admin.py
- db_path
- infopack.py
- admin_settings.py
- akcja/db.py
- login.py
- cup_qr
- pages.py
- record_win
- fake_registrations
- me
- ensure_game_session
- secret_key
- panel-link.js

## God Nodes (most connected - your core abstractions)
1. `$` - 125 edges
2. `h()` - 67 edges
3. `api()` - 64 edges
4. `new_session()` - 58 edges
5. `volunteer()` - 39 edges
6. `connect()` - 35 edges
7. `setMessage()` - 35 edges
8. `now_iso()` - 34 edges
9. `vote()` - 31 edges
10. `claim()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `test_settings_and_facebook_in_config()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter4.py → app/db.py
- `test_admin_ignores_time_limits()` --calls--> `now()`  [EXTRACTED]
  tests/test_accounts.py → app/config.py
- `conn()` --calls--> `connect()`  [EXTRACTED]
  tests/conftest.py → app/db.py
- `cup_token()` --calls--> `connect()`  [EXTRACTED]
  tests/test_api.py → app/db.py
- `test_vote_flow()` --calls--> `connect()`  [EXTRACTED]
  tests/test_api.py → app/db.py

## Import Cycles
- 2-file cycle: `app/db.py -> app/legal.py -> app/db.py`

## Communities (138 total, 85 thin omitted)

### Community 1 - "game.py"
Cohesion: 0.07
Nodes (28): attempts_left(), booth_open(), booth_pool(), booth_state(), _booth_state(), create_session(), enter(), EnterIn (+20 more)

### Community 3 - "cert.js"
Cohesion: 0.09
Nodes (41): C, canvasBlob(), DATE_LONG, dateLong(), drawCampaignWordmark(), drawCard(), drawFrame(), drawGenotypeRow() (+33 more)

### Community 4 - "test_iter4.py"
Cohesion: 0.07
Nodes (35): add_points(), always_win(), eng(), exhaust(), put_students(), roll(), test_cup_day_filter_uses_warsaw_day(), test_engagement_day_filter() (+27 more)

### Community 5 - "graj.js"
Cohesion: 0.06
Nodes (74): boothText(), formatWarsawLong(), sleep(), storageGet(), storageRemove(), SHAPE_ICONS, SHAPE_NAMES, boothId (+66 more)

### Community 6 - "admin.js"
Cohesion: 0.11
Nodes (48): booths, deadlineText(), faculties, fillBoothSelects(), fillDeadline(), guard(), initAdmin(), legalForm (+40 more)

### Community 7 - "vote"
Cohesion: 0.08
Nodes (25): is_armed(), test_arm_not_consumed_when_limit_reached(), test_arm_win_wins_even_after_has_won(), test_reset_my_game(), test_test_tools_off_without_env(), test_volunteer_and_anonymous_forbidden(), test_wipe(), test_dictionary_put() (+17 more)

### Community 8 - "h"
Cohesion: 0.17
Nodes (19): graphicButton(), graphicMsg(), makeGraphic(), CATS, columns(), drawChips(), hbar(), initStats() (+11 more)

### Community 9 - "with"
Cohesion: 0.06
Nodes (35): jobs, obraz, testy, name, needs, runs-on, steps, on (+27 more)

### Community 10 - "test_v3.py"
Cohesion: 0.11
Nodes (28): claim(), cup_token(), test_vote_invalid_dictionary(), voter(), test_bonus_accumulates_across_vote_and_post(), test_closed_cup_410_gives_no_bonus(), test_cup_vote_without_session_creates_one(), test_rejected_votes_give_no_bonus() (+20 more)

### Community 11 - "test_iter7.py"
Cohesion: 0.07
Nodes (17): always_win(), build_old_db(), cup_token_now(), real_win(), roll(), set_clock(), test_cup_closes_at_deadline_boundary(), test_legal_admin_endpoints_need_admin() (+9 more)

### Community 12 - "test_iter3.py"
Cohesion: 0.12
Nodes (28): now(), current(), enter(), new_session(), test_admin_summary_game_by_day(), test_roll_limit_then_daily_reset(), test_roll_requires_session_and_booth(), test_session_and_roll() (+20 more)

### Community 13 - "main.py"
Cohesion: 0.11
Nodes (9): booth_by_screen_token(), ekran(), favicon(), old_cup(), old_panels(), _screen_booth(), stoisko(), zajecia() (+1 more)

### Community 14 - "partners.py"
Cohesion: 0.13
Nodes (11): add_partner(), delete_partner(), list_partners(), order_partners(), OrderIn, partner_file(), PartnerIn, partners_dir() (+3 more)

### Community 15 - "wolontariusz.js"
Cohesion: 0.16
Nodes (30): qrUrl(), applyClosed(), applyPostBonus(), CATS, checkClose(), clearSelection(), closeStep(), closeUrl() (+22 more)

### Community 16 - "config.py"
Cohesion: 0.18
Nodes (9): get_config(), contest_deadline(), _db_setting(), _deadline(), format_pl(), iso(), noon_iso(), parse_deadline() (+1 more)

### Community 18 - "test_api.py"
Cohesion: 0.07
Nodes (28): connect(), _first_vote(), seed_regs(), test_admin_add_vote(), test_admin_delete_vote(), test_admin_list_votes(), test_admin_patch_vote(), test_admin_patch_vote_404_and_roles() (+20 more)

### Community 19 - "logic.py"
Cohesion: 0.16
Nodes (12): is_win(), make_match(), new_genotype(), pick_matches(), random_genotype(), roll(), count_matches(), test_make_match_exact_positions() (+4 more)

### Community 21 - "login.js"
Cohesion: 0.14
Nodes (33): openLegalEditor(), $, formatWarsaw(), labelTable(), MONTHS_GEN, storageSet(), watchTables(), guard() (+25 more)

### Community 22 - "statystyki.js"
Cohesion: 0.16
Nodes (19): barState, CATEGORIES, categorySplit(), countUp(), pollLive(), setCount(), updateBars(), facultyLabel() (+11 more)

### Community 23 - "test_lecture.py"
Cohesion: 0.12
Nodes (8): screen_token(), test_booth_screen_rotation_invalidates_old_link(), test_lecture_booth_ignores_booth_dates(), test_lecture_code_is_memorable_on_rotation(), test_lecture_code_opens_screen_without_login(), test_lecture_rotation_keeps_old_code_working(), test_screen_with_bad_token_is_404_and_hides_play_path(), test_screen_with_good_token_works_without_login()

### Community 24 - "gra-admin.js"
Cohesion: 0.12
Nodes (30): allWins, applyGameSettings(), BONUS, boothGameAction(), buildOddsForm(), checkLine(), clearOddsErrors(), deadlineOf() (+22 more)

### Community 25 - "app"
Cohesion: 0.12
Nodes (15): container_name, env_file, environment, image, logging, ports, restart, volumes (+7 more)

### Community 26 - "environment"
Cohesion: 0.12
Nodes (15): build, command, environment, image, ports, volumes, ADMIN_SECRET, COOKIE_SECURE (+7 more)

### Community 28 - "setMessage"
Cohesion: 0.16
Nodes (22): showCredentials(), fillGame(), getConfig(), proby(), setMessage(), buildFaculties(), buildYears(), choose() (+14 more)

### Community 29 - "dayclose.py"
Cohesion: 0.12
Nodes (16): _apply(), approve_closure(), close_day(), close_day_status(), CountIn, delete_closure(), _get(), _key() (+8 more)

### Community 30 - "qrtoken.py"
Cohesion: 0.36
Nodes (4): _minute(), seconds_to_change(), _token(), valid()

### Community 31 - "test_iter3.py"
Cohesion: 0.14
Nodes (11): volunteer(), force_matches(), test_best_today(), test_booth_state_play_path_only_for_staff(), test_delete_volunteer_invalidates_session(), test_new_session_from_vote_has_coarse_created_at(), test_reset_password_invalidates_session(), test_stats_three_categories() (+3 more)

### Community 32 - "Dokumentacja techniczna"
Cohesion: 0.07
Nodes (25): Aktualizacja, Dokumentacja techniczna, Dokumenty prawne, Jak powstaje obraz, Jednorazowa konfiguracja GHCR, Konkurs i Token Losu, Limit prób, Migracja z obecnego wdrożenia (+17 more)

### Community 33 - "Polityka prywatności"
Cohesion: 0.18
Nodes (10): 1. Informacje ogólne, 2. Administratorzy danych, 3. Jakie dane przetwarza Serwis, 4. Pliki cookies i pamięć przeglądarki, 5. Dostawcy usług i przekazywanie danych, 6. Konkurs „HLA Match Maker” (Facebook), 7. Prawa osób, których dane dotyczą, 8. Zautomatyzowane decyzje (+2 more)

### Community 34 - "gra/routes/admin.py"
Cohesion: 0.10
Nodes (21): _check_int(), check_token(), _game_settings_view(), GameSettingsIn, get_booth_screen(), get_game_settings(), get_play_link(), list_wins() (+13 more)

### Community 35 - "Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”"
Cohesion: 0.20
Nodes (9): § 1. Postanowienia ogólne, § 2. Cele, § 3. Zasady korzystania z Symulatora, § 4. Konkurs – uczestnicy i zadanie, § 5. Komisja i ocena, § 6. Nagrody i prawa autorskie, § 7. Dane osobowe, § 8. Reklamacje i postanowienia końcowe (+1 more)

### Community 36 - "booths_public"
Cohesion: 0.33
Nodes (3): booth_list(), booths_public(), healthz()

### Community 38 - "routes/legal.py"
Cohesion: 0.15
Nodes (19): admin_create(), admin_delete(), admin_get(), admin_list(), admin_preview(), admin_update(), admin_version(), _body() (+11 more)

### Community 40 - "now_iso"
Cohesion: 0.15
Nodes (10): now_iso(), consent_updated_at(), published(), seed(), split_title(), _update_untouched(), upgrade_seed_version(), test_previous_seed_hashes_are_not_the_current_text() (+2 more)

### Community 44 - "test_accounts.py"
Cohesion: 0.11
Nodes (10): admin(), booth(), client(), conn(), other_clients(), _b64(), _ensure_infopack_router(), test_image_upload_validation_and_fetch() (+2 more)

### Community 45 - "get_setting"
Cohesion: 0.10
Nodes (19): _add_column(), _backfill_wins(), bootstrap_booths(), create_booth(), _drop_column(), ensure_lecture_booth(), fresh_genotype(), genotype_taken() (+11 more)

### Community 46 - "claim"
Cohesion: 0.16
Nodes (9): _by_admin(), claim(), _claim_by_admin(), ClaimIn, cup_me(), faculties(), _play_path(), vote() (+1 more)

### Community 48 - "auth.py"
Cohesion: 0.13
Nodes (7): _game_signer(), new_game_token(), optional_game_session(), read_game_token(), require_coordinator(), require_volunteer(), get_db()

### Community 49 - "security_headers"
Cohesion: 0.25
Nodes (3): dev_no_cache(), security_headers(), validation_error()

### Community 58 - "any_staff"
Cohesion: 0.19
Nodes (8): _admin_tag(), any_staff(), check_admin_secret(), current_staff(), hash_tag(), optional_staff(), verify_login(), admin_secret()

### Community 62 - "accounts.py"
Cohesion: 0.10
Nodes (19): change_password(), ChangePasswordIn, _default_hash(), default_password_state(), DefaultPasswordIn, EmailsIn, _matches(), parse_emails() (+11 more)

### Community 63 - "akcja/routes/admin.py"
Cohesion: 0.05
Nodes (52): get_dictionary(), add_vote(), BoothIn, BoothPatch, _check_range(), _check_role(), create_booth(), create_volunteer() (+44 more)

### Community 64 - "db_path"
Cohesion: 0.17
Nodes (13): data_dir(), db_path(), add(), count(), test_closure_publishes_only_after_approval(), test_coordinator_role(), test_migration_allows_coordinator_role(), test_missing_closure_and_permissions() (+5 more)

### Community 65 - "infopack.py"
Cohesion: 0.13
Nodes (14): admin_get_infopack(), admin_preview_infopack(), admin_put_infopack(), admin_upload_image(), get_infopack(), ImageIn, infopack_dir(), infopack_image() (+6 more)

### Community 66 - "admin_settings.py"
Cohesion: 0.21
Nodes (8): contest_deadline_view(), deadline_view(), local_minute(), normalize_deadline(), normalize_facebook_url(), put_settings(), _settings_view(), env_deadline()

### Community 67 - "akcja/db.py"
Cohesion: 0.20
Nodes (6): category_counts(), get_booth_hours(), get_students(), set_dictionary(), defaults(), save()

### Community 68 - "login.py"
Cohesion: 0.25
Nodes (8): _booth_view(), BoothIn, choose_booth(), login(), LoginIn, logout(), me(), clear_staff_cookie()

### Community 69 - "cup_qr"
Cohesion: 0.25
Nodes (8): _cup_info(), cup_qr(), CupQrIn, cup_closed(), cup_closed_message(), cup_deadline(), test_deadline_env_override_and_surfaces(), test_default_deadlines_and_message()

### Community 70 - "pages.py"
Cohesion: 0.18
Nodes (4): _page(), handler(), _asset_version(), render()

### Community 72 - "record_win"
Cohesion: 0.29
Nodes (3): _insert_win(), game_summary(), record_win()

### Community 75 - "me"
Cohesion: 0.29
Nodes (3): code_status(), cup_qr_status(), me()

### Community 135 - "ensure_game_session"
Cohesion: 0.38
Nodes (4): ensure_game_session(), set_game_cookie(), set_staff_cookie(), cookie_secure()

### Community 136 - "secret_key"
Cohesion: 0.29
Nodes (3): _staff_serializer(), secret_key(), test_old_pin_cookie_session_no_longer_valid()

## Knowledge Gaps
- **85 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `now_iso()` connect `now_iso` to `infopack.py`, `gra/routes/admin.py`, `game.py`, `login.py`, `cup_qr`, `routes/legal.py`, `record_win`, `fake_registrations`, `test_v3.py`, `test_iter3.py`, `get_setting`, `claim`, `config.py`, `dayclose.py`, `accounts.py`, `akcja/routes/admin.py`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Should `game.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06641604010025062 - nodes in this community are weakly interconnected._
- **Why does `$` connect `login.js` to `cert.js`, `graj.js`, `admin.js`, `h`, `wolontariusz.js`, `statystyki.js`, `gra-admin.js`, `setMessage`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Should `cert.js` be split into smaller, more focused modules?**
  _Cohesion score 0.08985200845665962 - nodes in this community are weakly interconnected._
- **Why does `volunteer()` connect `test_iter3.py` to `db_path`, `test_iter4.py`, `cup_qr`, `vote`, `test_v3.py`, `test_iter7.py`, `main.py`, `test_api.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `test_iter4.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07397959183673469 - nodes in this community are weakly interconnected._
- **Should `graj.js` be split into smaller, more focused modules?**
  _Cohesion score 0.05860805860805861 - nodes in this community are weakly interconnected._