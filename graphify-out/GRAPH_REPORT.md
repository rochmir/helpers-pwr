# Graph Report - helpers-pwr  (2026-12-03)

## Corpus Check
- 56 files · ~70,205 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: .woff2 9, (none) 4, .css 3)

## Summary
- 1232 nodes · 3112 edges · 65 communities (53 shown, 12 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 18 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e602cd97`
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
- vote
- main.py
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
- volunteer.py
- login.js
- cup.py
- day_bounds
- reels.js
- app
- environment
- login.py
- potwierdz.js
- misc.py
- Connection
- admin_test.py
- helpersi-pwr
- Polityka prywatności
- test_lecture.py
- Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”
- connect
- infopack.py
- app/legal.py
- test_infopack.py
- now_iso
- lokalnie.sh script
- qrtoken.py
- conftest.py
- db.py
- render
- app/__init__.py
- auth.py
- security_headers
- any_staff
- _migrate
- _admin_tag
- Throttle
- secret_key
- set_staff_cookie
- today

## God Nodes (most connected - your core abstractions)
1. `$` - 114 edges
2. `new_session()` - 53 edges
3. `connect()` - 53 edges
4. `api()` - 50 edges
5. `h()` - 46 edges
6. `tx()` - 40 edges
7. `volunteer()` - 34 edges
8. `claim()` - 28 edges
9. `now_iso()` - 28 edges
10. `vote()` - 26 edges

## Surprising Connections (you probably didn't know these)
- `test_admin_ignores_time_limits()` --calls--> `now()`  [EXTRACTED]
  tests/test_accounts.py → app/config.py
- `test_force_win()` --calls--> `connect()`  [EXTRACTED]
  tests/test_admin_test.py → app/db.py
- `test_password_hash_not_plaintext()` --calls--> `connect()`  [EXTRACTED]
  tests/test_iter3.py → app/db.py
- `test_migration_on_fresh_db_and_seed_never_overwrites_edits()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter7.py → app/db.py
- `test_settings_and_facebook_in_config()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter4.py → app/db.py

## Import Cycles
- 2-file cycle: `app/db.py -> app/legal.py -> app/db.py`

## Communities (65 total, 12 thin omitted)

### Community 0 - "admin.py"
Cohesion: 0.05
Nodes (56): warsaw_date(), tx(), BoothIn, BoothPatch, _check_range(), _check_role(), check_token(), create_booth() (+48 more)

### Community 1 - "routes/game.py"
Cohesion: 0.13
Nodes (16): now_iso(), booth_pool(), booth_state(), _booth_state(), create_session(), enter(), EnterIn, game_state() (+8 more)

### Community 2 - "app/__init__.py"
Cohesion: 0.10
Nodes (19): change_password(), ChangePasswordIn, _default_hash(), default_password_state(), DefaultPasswordIn, EmailsIn, _matches(), parse_emails() (+11 more)

### Community 3 - "cert.js"
Cohesion: 0.09
Nodes (40): C, canvasBlob(), DATE_LONG, dateLong(), drawCampaignWordmark(), drawCard(), drawFrame(), drawGenotypeRow() (+32 more)

### Community 4 - "test_iter4.py"
Cohesion: 0.08
Nodes (36): new_session(), add_points(), always_win(), eng(), exhaust(), put_students(), roll(), test_cup_day_filter_uses_warsaw_day() (+28 more)

### Community 5 - "graj.js"
Cohesion: 0.09
Nodes (47): showCredentials(), boothText(), formatWarsawLong(), getConfig(), storageRemove(), boothId, consentOk(), endDlg (+39 more)

### Community 6 - "admin.js"
Cohesion: 0.11
Nodes (51): allWins, booths, checkLine(), deadlineText(), faculties, fillBoothSelects(), fillDeadline(), genotypeCell() (+43 more)

### Community 7 - "vote"
Cohesion: 0.09
Nodes (18): is_armed(), test_arm_not_consumed_when_limit_reached(), test_arm_win_wins_even_after_has_won(), test_force_win(), test_reset_my_game(), test_test_tools_off_without_env(), test_volunteer_and_anonymous_forbidden(), test_wipe() (+10 more)

### Community 8 - "main.py"
Cohesion: 0.11
Nodes (9): booth_by_screen_token(), ekran(), favicon(), old_cup(), old_panels(), _screen_booth(), stoisko(), zajecia() (+1 more)

### Community 9 - "with"
Cohesion: 0.06
Nodes (35): jobs, obraz, testy, name, needs, runs-on, steps, on (+27 more)

### Community 10 - "test_v3.py"
Cohesion: 0.09
Nodes (38): claim(), cup_token(), test_cup_qr_closed_outside_booth_dates(), test_volunteer_permissions(), test_vote_invalid_dictionary(), volunteer(), voter(), test_bonus_accumulates_across_vote_and_post() (+30 more)

### Community 11 - "test_iter7.py"
Cohesion: 0.08
Nodes (13): always_win(), build_old_db(), cup_token_now(), real_win(), roll(), test_bonus_mechanics_present(), test_cup_closes_at_deadline_boundary(), test_migration_on_fresh_db_and_seed_never_overwrites_edits() (+5 more)

### Community 12 - "test_iter3.py"
Cohesion: 0.11
Nodes (27): now(), current(), enter(), force_matches(), roll(), set_clock(), test_best_today(), test_best_today_win_is_ten_and_resets_next_day() (+19 more)

### Community 13 - "$"
Cohesion: 0.11
Nodes (37): $, barState, CATEGORIES, categorySplit(), countUp(), facultyLabel(), formatDateRange(), labelTable() (+29 more)

### Community 14 - "partners.py"
Cohesion: 0.13
Nodes (11): add_partner(), delete_partner(), list_partners(), order_partners(), OrderIn, partner_file(), PartnerIn, partners_dir() (+3 more)

### Community 15 - "wolontariusz.js"
Cohesion: 0.23
Nodes (21): applyClosed(), CATS, clearSelection(), ctx, FINAL, hideQr(), initVolunteer(), meUrl() (+13 more)

### Community 16 - "config.py"
Cohesion: 0.14
Nodes (16): contest_deadline(), cup_closed(), cup_deadline(), _db_setting(), _deadline(), env_deadline(), format_pl(), iso() (+8 more)

### Community 17 - "routes/legal.py"
Cohesion: 0.13
Nodes (20): format_updated(), published(), admin_create(), admin_delete(), admin_get(), admin_list(), admin_preview(), admin_update() (+12 more)

### Community 18 - "test_api.py"
Cohesion: 0.07
Nodes (19): seed_regs(), test_admin_list_votes(), test_admin_summary_day_vs_all(), test_admin_summary_game_by_day(), test_booth_admin_crud(), test_booth_reset_stats(), test_bootstrap_booths(), test_csv_export() (+11 more)

### Community 19 - "app/game.py"
Cohesion: 0.19
Nodes (12): is_win(), make_match(), new_genotype(), pick_matches(), random_genotype(), roll(), count_matches(), test_make_match_exact_positions() (+4 more)

### Community 20 - "volunteer.py"
Cohesion: 0.15
Nodes (6): resolve_booth(), code_status(), cup_qr(), cup_qr_status(), CupQrIn, me()

### Community 21 - "login.js"
Cohesion: 0.22
Nodes (16): confirmBooth(), enter(), init(), loadBoothChoices(), lsGet(), lsSet(), maybeRedirect(), msg (+8 more)

### Community 22 - "cup.py"
Cohesion: 0.18
Nodes (10): cup_closed_message(), _by_admin(), claim(), _claim_by_admin(), ClaimIn, cup_me(), faculties(), _play_path() (+2 more)

### Community 23 - "day_bounds"
Cohesion: 0.29
Nodes (4): day_bounds(), category_counts(), test_fake_registrations(), test_new_session_from_vote_has_coarse_created_at()

### Community 24 - "reels.js"
Cohesion: 0.21
Nodes (21): qrUrl(), sleep(), buildReels(), cell(), confetti(), fadeIn(), fill(), landMotion() (+13 more)

### Community 25 - "app"
Cohesion: 0.12
Nodes (15): container_name, env_file, environment, image, logging, ports, restart, volumes (+7 more)

### Community 26 - "environment"
Cohesion: 0.12
Nodes (15): build, command, environment, image, ports, volumes, ADMIN_SECRET, COOKIE_SECURE (+7 more)

### Community 27 - "login.py"
Cohesion: 0.27
Nodes (7): _booth_view(), BoothIn, choose_booth(), login(), LoginIn, logout(), me()

### Community 28 - "potwierdz.js"
Cohesion: 0.21
Nodes (17): setMessage(), buildFaculties(), buildYears(), choose(), form, ICONS, init(), LABELS (+9 more)

### Community 29 - "misc.py"
Cohesion: 0.26
Nodes (4): booth_list(), booths_public(), healthz(), qr_svg()

### Community 30 - "Connection"
Cohesion: 0.16
Nodes (9): _backfill_wins(), create_booth(), ensure_lecture_booth(), fresh_genotype(), genotype_taken(), get_booth_hours(), _insert_win(), new_lecture_screen_code() (+1 more)

### Community 31 - "admin_test.py"
Cohesion: 0.15
Nodes (13): arm_win(), fake_registrations(), FakeIn, force_win(), ForceWinIn, reset_my_game(), status(), wipe() (+5 more)

### Community 32 - "helpersi-pwr"
Cohesion: 0.12
Nodes (15): Aktualizacja, Dokumenty prawne, helpersi-pwr, Jak powstaje obraz, Jednorazowa konfiguracja GHCR, Konkurs i Token Losu, Limit prób, Migracja z obecnego wdrożenia (+7 more)

### Community 33 - "Polityka prywatności"
Cohesion: 0.18
Nodes (10): 1. Informacje ogólne, 2. Administratorzy danych, 3. Jakie dane przetwarza Serwis, 4. Pliki cookies i pamięć przeglądarki, 5. Dostawcy usług i przekazywanie danych, 6. Konkurs „HLA Match Maker” (Facebook), 7. Prawa osób, których dane dotyczą, 8. Zautomatyzowane decyzje (+2 more)

### Community 34 - "test_lecture.py"
Cohesion: 0.13
Nodes (9): screen_token(), test_booth_screen_rotation_invalidates_old_link(), test_lecture_booth_ignores_booth_dates(), test_lecture_code_is_memorable_on_rotation(), test_lecture_code_opens_screen_without_login(), test_lecture_rotation_keeps_old_code_working(), test_pass_is_lecture_flag(), test_screen_with_bad_token_is_404_and_hides_play_path() (+1 more)

### Community 35 - "Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”"
Cohesion: 0.20
Nodes (9): § 1. Postanowienia ogólne, § 2. Cele, § 3. Zasady korzystania z Symulatora, § 4. Konkurs – uczestnicy i zadanie, § 5. Komisja i ocena, § 6. Nagrody i prawa autorskie, § 7. Dane osobowe, § 8. Reklamacje i postanowienia końcowe (+1 more)

### Community 36 - "connect"
Cohesion: 0.22
Nodes (16): data_dir(), db_path(), bootstrap_booths(), connect(), init_db(), test_migration_drops_major(), test_migration_adds_iteration3b_columns(), test_migration_from_iteration_2() (+8 more)

### Community 37 - "infopack.py"
Cohesion: 0.19
Nodes (10): admin_get_infopack(), admin_preview_infopack(), admin_put_infopack(), admin_upload_image(), get_infopack(), ImageIn, infopack_dir(), infopack_image() (+2 more)

### Community 38 - "app/legal.py"
Cohesion: 0.13
Nodes (4): legal_contact(), render_markdown(), lifespan(), _asset_version()

### Community 39 - "test_infopack.py"
Cohesion: 0.47
Nodes (3): _b64(), test_image_upload_validation_and_fetch(), test_permissions_anonymous_and_volunteer()

### Community 40 - "now_iso"
Cohesion: 0.14
Nodes (13): get_setting(), set_setting(), consent_updated_at(), seed(), split_title(), _update_untouched(), upgrade_seed_version(), test_ensure_lecture_booth_copies_old_settings_token() (+5 more)

### Community 43 - "qrtoken.py"
Cohesion: 0.36
Nodes (4): _minute(), seconds_to_change(), _token(), valid()

### Community 44 - "conftest.py"
Cohesion: 0.16
Nodes (6): admin(), booth(), client(), conn(), other_clients(), _ensure_infopack_router()

### Community 45 - "db.py"
Cohesion: 0.19
Nodes (8): get_db(), get_dictionary(), get_students(), _seed(), set_dictionary(), with_other_last(), put_dictionary(), put_students()

### Community 46 - "render"
Cohesion: 0.40
Nodes (3): _page(), handler(), render()

### Community 47 - "app/__init__.py"
Cohesion: 0.20
Nodes (4): engagement(), _faculty_rows(), live(), _wz()

### Community 48 - "auth.py"
Cohesion: 0.20
Nodes (4): _game_signer(), new_game_token(), read_game_token(), require_volunteer()

### Community 49 - "security_headers"
Cohesion: 0.25
Nodes (3): dev_no_cache(), security_headers(), validation_error()

### Community 50 - "any_staff"
Cohesion: 0.27
Nodes (5): any_staff(), current_staff(), ensure_game_session(), optional_game_session(), optional_staff()

### Community 51 - "_migrate"
Cohesion: 0.25
Nodes (6): _add_column(), _drop_column(), _migrate(), _migrate_cup_contest(), _migrate_v3(), _migrate_v3b()

### Community 52 - "_admin_tag"
Cohesion: 0.29
Nodes (5): _admin_tag(), check_admin_secret(), hash_tag(), verify_login(), admin_secret()

### Community 55 - "secret_key"
Cohesion: 0.29
Nodes (3): _staff_serializer(), secret_key(), test_old_pin_cookie_session_no_longer_valid()

### Community 56 - "set_staff_cookie"
Cohesion: 0.40
Nodes (4): clear_staff_cookie(), set_game_cookie(), set_staff_cookie(), cookie_secure()

## Knowledge Gaps
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `$` connect `$` to `cert.js`, `graj.js`, `admin.js`, `wolontariusz.js`, `login.js`, `reels.js`, `potwierdz.js`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Should `admin.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0545308740978348 - nodes in this community are weakly interconnected._
- **Why does `tx()` connect `admin.py` to `routes/game.py`, `app/__init__.py`, `connect`, `infopack.py`, `now_iso`, `db.py`, `partners.py`, `routes/legal.py`, `_migrate`, `volunteer.py`, `cup.py`, `Connection`, `admin_test.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `routes/game.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13118279569892474 - nodes in this community are weakly interconnected._
- **Why does `connect()` connect `connect` to `test_iter4.py`, `vote`, `main.py`, `now_iso`, `test_v3.py`, `conftest.py`, `db.py`, `test_iter3.py`, `app/__init__.py`, `test_api.py`, `day_bounds`, `Connection`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `app/__init__.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10158730158730159 - nodes in this community are weakly interconnected._
- **Should `cert.js` be split into smaller, more focused modules?**
  _Cohesion score 0.09080841638981174 - nodes in this community are weakly interconnected._