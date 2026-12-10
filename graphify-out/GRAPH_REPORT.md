# Graph Report - helpers-pwr  (2026-12-10)

## Corpus Check
- 71 files · ~78,712 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 20 file(s) not represented in the graph (top: .woff2 9, .css 6, (none) 4)

## Summary
- 1443 nodes · 3464 edges · 136 communities (52 shown, 84 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 27 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `dfa523da`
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
- $
- partners.py
- wolontariusz.js
- config.py
- test_api.py
- new_session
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
- api
- Dokumentacja techniczna
- Polityka prywatności
- gra/routes/admin.py
- Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”
- misc.py
- routes/legal.py
- now_iso
- lokalnie.sh script
- test_accounts.py
- db.py
- auth.py
- security_headers
- Throttle
- create_booth
- accounts.py
- akcja/routes/admin.py
- volunteer
- infopack.py
- Connection
- get_dictionary
- login.py
- get_setting
- init_db
- export_csv
- _only_volunteers
- fake_registrations
- app/legal.py
- record_win

## God Nodes (most connected - your core abstractions)
1. `$` - 118 edges
2. `h()` - 64 edges
3. `api()` - 63 edges
4. `new_session()` - 54 edges
5. `volunteer()` - 39 edges
6. `connect()` - 35 edges
7. `setMessage()` - 34 edges
8. `now_iso()` - 33 edges
9. `vote()` - 29 edges
10. `claim()` - 28 edges

## Surprising Connections (you probably didn't know these)
- `test_partner_file_route_blocks_traversal_and_foreign_names()` --calls--> `partners_dir()`  [EXTRACTED]
  tests/test_iter4.py → app/akcja/routes/partners.py
- `test_admin_ignores_time_limits()` --calls--> `now()`  [EXTRACTED]
  tests/test_accounts.py → app/config.py
- `test_settings_and_facebook_in_config()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter4.py → app/db.py
- `conn()` --calls--> `connect()`  [EXTRACTED]
  tests/conftest.py → app/db.py
- `cup_token()` --calls--> `connect()`  [EXTRACTED]
  tests/test_api.py → app/db.py

## Import Cycles
- 2-file cycle: `app/db.py -> app/legal.py -> app/db.py`

## Communities (136 total, 84 thin omitted)

### Community 1 - "game.py"
Cohesion: 0.05
Nodes (39): is_win(), make_match(), new_genotype(), pick_matches(), random_genotype(), roll(), attempts_left(), booth_open() (+31 more)

### Community 3 - "cert.js"
Cohesion: 0.09
Nodes (39): C, canvasBlob(), DATE_LONG, dateLong(), drawCampaignWordmark(), drawCard(), drawFrame(), drawGenotypeRow() (+31 more)

### Community 4 - "test_iter4.py"
Cohesion: 0.10
Nodes (21): add_points(), eng(), put_students(), test_cup_day_filter_uses_warsaw_day(), test_engagement_day_filter(), test_engagement_order_and_no_threshold(), test_engagement_seed_covers_all_faculties_except_other(), test_engagement_ties_by_ld_only() (+13 more)

### Community 5 - "graj.js"
Cohesion: 0.07
Nodes (58): sleep(), renderGenotype(), SHAPE_ICONS, SHAPE_NAMES, shapeEl(), boothId, dots, endDlg (+50 more)

### Community 6 - "admin.js"
Cohesion: 0.13
Nodes (32): booths, deadlineText(), faculties, fillBoothSelects(), fillDeadline(), guard(), initAdmin(), legalForm (+24 more)

### Community 7 - "vote"
Cohesion: 0.09
Nodes (16): is_armed(), test_arm_not_consumed_when_limit_reached(), test_arm_win_wins_even_after_has_won(), test_reset_my_game(), test_test_tools_off_without_env(), test_volunteer_and_anonymous_forbidden(), test_wipe(), test_admin_delete_vote() (+8 more)

### Community 8 - "h"
Cohesion: 0.18
Nodes (23): graphicButton(), graphicMsg(), makeGraphic(), showDownload(), h(), wireGamePreviews(), renderPips(), CATS (+15 more)

### Community 9 - "with"
Cohesion: 0.06
Nodes (35): jobs, obraz, testy, name, needs, runs-on, steps, on (+27 more)

### Community 10 - "test_v3.py"
Cohesion: 0.12
Nodes (26): claim(), cup_token(), test_vote_flow(), test_vote_invalid_dictionary(), voter(), test_bonus_accumulates_across_vote_and_post(), test_closed_cup_410_gives_no_bonus(), test_cup_vote_without_session_creates_one() (+18 more)

### Community 11 - "test_iter7.py"
Cohesion: 0.06
Nodes (19): always_win(), build_old_db(), cup_token_now(), real_win(), roll(), set_clock(), test_bonus_mechanics_present(), test_cup_closes_at_deadline_boundary() (+11 more)

### Community 12 - "test_iter3.py"
Cohesion: 0.11
Nodes (23): now(), enter(), force_matches(), roll(), set_clock(), test_best_today(), test_best_today_win_is_ten_and_resets_next_day(), test_bonus_is_spent_before_the_daily_pool_then_429() (+15 more)

### Community 13 - "$"
Cohesion: 0.22
Nodes (21): openLegalEditor(), $, formatWarsaw(), formatWarsawLong(), labelTable(), MONTHS_GEN, storageGet(), storageSet() (+13 more)

### Community 14 - "partners.py"
Cohesion: 0.15
Nodes (10): add_partner(), delete_partner(), list_partners(), order_partners(), OrderIn, partner_file(), PartnerIn, partners_dir() (+2 more)

### Community 15 - "wolontariusz.js"
Cohesion: 0.18
Nodes (25): applyClosed(), CATS, checkClose(), clearSelection(), closeStep(), closeUrl(), ctx, FINAL (+17 more)

### Community 16 - "config.py"
Cohesion: 0.15
Nodes (11): get_config(), contest_deadline(), data_dir(), _db_setting(), _deadline(), env_deadline(), format_pl(), iso() (+3 more)

### Community 18 - "test_api.py"
Cohesion: 0.06
Nodes (31): db_path(), connect(), get_db(), _first_vote(), seed_regs(), test_admin_add_vote(), test_admin_list_votes(), test_admin_patch_vote() (+23 more)

### Community 19 - "new_session"
Cohesion: 0.13
Nodes (21): new_session(), test_admin_summary_game_by_day(), test_header_token_ignored(), test_roll_limit_then_daily_reset(), test_roll_requires_session_and_booth(), test_session_and_roll(), test_session_reused_without_captcha(), always_win() (+13 more)

### Community 21 - "login.js"
Cohesion: 0.18
Nodes (19): confirmBooth(), COORDINATOR_SECTIONS, enter(), init(), loadBoothChoices(), lsGet(), lsSet(), maybeRedirect() (+11 more)

### Community 22 - "statystyki.js"
Cohesion: 0.17
Nodes (18): barState, CATEGORIES, categorySplit(), countUp(), pollLive(), setCount(), updateBars(), formatDateRange() (+10 more)

### Community 23 - "test_lecture.py"
Cohesion: 0.07
Nodes (16): booth_by_screen_token(), ekran(), favicon(), old_cup(), old_panels(), _screen_booth(), zajecia(), screen_token() (+8 more)

### Community 24 - "gra-admin.js"
Cohesion: 0.18
Nodes (19): qrUrl(), allWins, boothGameAction(), checkLine(), genotypeCell(), guard(), initGameAdmin(), loadWins() (+11 more)

### Community 25 - "app"
Cohesion: 0.12
Nodes (15): container_name, env_file, environment, image, logging, ports, restart, volumes (+7 more)

### Community 26 - "environment"
Cohesion: 0.12
Nodes (15): build, command, environment, image, ports, volumes, ADMIN_SECRET, COOKIE_SECURE (+7 more)

### Community 28 - "setMessage"
Cohesion: 0.14
Nodes (24): initClosures(), load(), render(), isoDay(), key(), STATUS, formatDateTime(), setMessage() (+16 more)

### Community 29 - "dayclose.py"
Cohesion: 0.05
Nodes (35): _by_admin(), claim(), _claim_by_admin(), ClaimIn, cup_me(), faculties(), _play_path(), vote() (+27 more)

### Community 30 - "qrtoken.py"
Cohesion: 0.26
Nodes (7): current(), _minute(), seconds_to_change(), _token(), valid(), test_enter_ignores_legacy_device_fields(), test_cup_code_unknown_and_garbage()

### Community 31 - "api"
Cohesion: 0.23
Nodes (14): showCredentials(), api(), boothText(), getConfig(), storageRemove(), consentOk(), fillBoothList(), init() (+6 more)

### Community 32 - "Dokumentacja techniczna"
Cohesion: 0.07
Nodes (25): Aktualizacja, Dokumentacja techniczna, Dokumenty prawne, Jak powstaje obraz, Jednorazowa konfiguracja GHCR, Konkurs i Token Losu, Limit prób, Migracja z obecnego wdrożenia (+17 more)

### Community 33 - "Polityka prywatności"
Cohesion: 0.18
Nodes (10): 1. Informacje ogólne, 2. Administratorzy danych, 3. Jakie dane przetwarza Serwis, 4. Pliki cookies i pamięć przeglądarki, 5. Dostawcy usług i przekazywanie danych, 6. Konkurs „HLA Match Maker” (Facebook), 7. Prawa osób, których dane dotyczą, 8. Zautomatyzowane decyzje (+2 more)

### Community 34 - "gra/routes/admin.py"
Cohesion: 0.12
Nodes (16): public_url(), check_token(), get_booth_screen(), get_play_link(), list_wins(), normalize_token(), _play_link_view(), reset_all_stats() (+8 more)

### Community 35 - "Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”"
Cohesion: 0.20
Nodes (9): § 1. Postanowienia ogólne, § 2. Cele, § 3. Zasady korzystania z Symulatora, § 4. Konkurs – uczestnicy i zadanie, § 5. Komisja i ocena, § 6. Nagrody i prawa autorskie, § 7. Dane osobowe, § 8. Reklamacje i postanowienia końcowe (+1 more)

### Community 36 - "misc.py"
Cohesion: 0.23
Nodes (5): get_booth_hours(), booth_list(), booths_public(), healthz(), qr_svg()

### Community 38 - "routes/legal.py"
Cohesion: 0.10
Nodes (23): admin_create(), admin_delete(), admin_get(), admin_list(), admin_preview(), admin_update(), admin_version(), _body() (+15 more)

### Community 40 - "now_iso"
Cohesion: 0.20
Nodes (9): now_iso(), seed(), split_title(), _update_untouched(), upgrade_seed_version(), _asset_version(), test_previous_seed_hashes_are_not_the_current_text(), test_seed_update_leaves_manually_edited_document() (+1 more)

### Community 44 - "test_accounts.py"
Cohesion: 0.08
Nodes (19): parse_emails(), admin(), booth(), client(), conn(), other_clients(), login(), setup_list() (+11 more)

### Community 45 - "db.py"
Cohesion: 0.15
Nodes (10): _add_column(), create_booth(), _drop_column(), ensure_lecture_booth(), fresh_genotype(), genotype_taken(), _migrate_cup_contest(), _migrate_v3() (+2 more)

### Community 48 - "auth.py"
Cohesion: 0.08
Nodes (20): _admin_tag(), any_staff(), check_admin_secret(), clear_staff_cookie(), current_staff(), ensure_game_session(), _game_signer(), hash_tag() (+12 more)

### Community 49 - "security_headers"
Cohesion: 0.25
Nodes (3): dev_no_cache(), security_headers(), validation_error()

### Community 58 - "create_booth"
Cohesion: 0.20
Nodes (8): BoothIn, BoothPatch, _check_range(), create_booth(), _iso_date(), patch_booth(), patch_vote(), VoteEditIn

### Community 62 - "accounts.py"
Cohesion: 0.14
Nodes (11): change_password(), ChangePasswordIn, _default_hash(), default_password_state(), DefaultPasswordIn, EmailsIn, _matches(), restore_default() (+3 more)

### Community 63 - "akcja/routes/admin.py"
Cohesion: 0.15
Nodes (18): add_vote(), _check_role(), create_volunteer(), DictionaryIn, Faculty, HoursIn, _password(), PasswordIn (+10 more)

### Community 64 - "volunteer"
Cohesion: 0.16
Nodes (16): test_cup_qr_closed_outside_booth_dates(), test_volunteer_permissions(), volunteer(), add(), count(), test_closure_publishes_only_after_approval(), test_coordinator_role(), test_missing_closure_and_permissions() (+8 more)

### Community 65 - "infopack.py"
Cohesion: 0.22
Nodes (7): admin_preview_infopack(), admin_upload_image(), ImageIn, infopack_dir(), infopack_image(), InfopackIn, sniff()

### Community 66 - "Connection"
Cohesion: 0.20
Nodes (11): _deadline_view(), get_booth_hours(), get_settings(), get_students(), list_booths(), list_volunteers(), list_votes(), _local_minute() (+3 more)

### Community 67 - "get_dictionary"
Cohesion: 0.12
Nodes (13): category_counts(), get_dictionary(), set_dictionary(), get_dictionary(), summary(), admin_stats(), donor_filter(), engagement() (+5 more)

### Community 68 - "login.py"
Cohesion: 0.27
Nodes (7): _booth_view(), BoothIn, choose_booth(), login(), LoginIn, logout(), me()

### Community 69 - "get_setting"
Cohesion: 0.23
Nodes (8): admin_get_infopack(), admin_put_infopack(), get_infopack(), get_setting(), set_setting(), test_legal_upgrade_v3(), test_migration_from_pre_v3(), test_retired_cup_regulations()

### Community 70 - "init_db"
Cohesion: 0.22
Nodes (6): get_students(), bootstrap_booths(), init_db(), _migrate(), _seed(), with_other_last()

### Community 72 - "export_csv"
Cohesion: 0.18
Nodes (6): _csv(), days(), export_csv(), warsaw_date(), game_summary(), test_migration_drops_major()

### Community 73 - "_only_volunteers"
Cohesion: 0.29
Nodes (4): delete_booth(), delete_volunteer(), delete_vote(), _only_volunteers()

### Community 75 - "app/legal.py"
Cohesion: 0.22
Nodes (3): legal_contact(), consent_updated_at(), render_markdown()

### Community 135 - "record_win"
Cohesion: 0.33
Nodes (3): _backfill_wins(), _insert_win(), record_win()

## Knowledge Gaps
- **84 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `$` connect `$` to `cert.js`, `graj.js`, `admin.js`, `h`, `wolontariusz.js`, `login.js`, `statystyki.js`, `gra-admin.js`, `setMessage`, `api`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `game.py` be split into smaller, more focused modules?**
  _Cohesion score 0.050239234449760764 - nodes in this community are weakly interconnected._
- **Why does `new_session()` connect `new_session` to `test_iter4.py`, `vote`, `test_v3.py`, `test_iter7.py`, `test_iter3.py`, `test_api.py`, `test_lecture.py`, `qrtoken.py`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Should `cert.js` be split into smaller, more focused modules?**
  _Cohesion score 0.09291521486643438 - nodes in this community are weakly interconnected._
- **Why does `now_iso()` connect `now_iso` to `game.py`, `gra/routes/admin.py`, `login.py`, `get_setting`, `routes/legal.py`, `record_win`, `fake_registrations`, `test_v3.py`, `test_iter3.py`, `db.py`, `config.py`, `dayclose.py`, `accounts.py`, `akcja/routes/admin.py`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Should `test_iter4.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09982174688057041 - nodes in this community are weakly interconnected._
- **Should `graj.js` be split into smaller, more focused modules?**
  _Cohesion score 0.07373271889400922 - nodes in this community are weakly interconnected._