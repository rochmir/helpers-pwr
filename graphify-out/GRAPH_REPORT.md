# Graph Report - helpers-pwr  (2026-11-29)

## Corpus Check
- 51 files · ~63,793 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: .woff2 7, (none) 4, .css 3)

## Summary
- 1129 nodes · 2825 edges · 51 communities (46 shown, 5 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 17 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1844c64a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- admin.py
- admin_test.py
- db.py
- cert.js
- test_iter4.py
- graj.js
- admin.js
- test_api.py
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
- connect
- test_lecture.py
- me
- engagement
- cup.py
- auth.py
- reels.js
- app
- environment
- app/game.py
- potwierdz.js
- misc.py
- Connection
- api
- helpersi-pwr
- Polityka prywatności
- routes/game.py
- Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”
- now
- test_admin_test.py
- get_setting
- now_iso
- app/legal.py
- lokalnie.sh script
- enter
- conftest.py
- h
- render
- Throttle
- pages.py
- create_booth
- published

## God Nodes (most connected - your core abstractions)
1. `$` - 102 edges
2. `connect()` - 53 edges
3. `new_session()` - 53 edges
4. `h()` - 44 edges
5. `api()` - 43 edges
6. `tx()` - 36 edges
7. `volunteer()` - 31 edges
8. `claim()` - 28 edges
9. `vote()` - 26 edges
10. `now_iso()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `test_force_win()` --calls--> `connect()`  [EXTRACTED]
  tests/test_admin_test.py → app/db.py
- `test_password_hash_not_plaintext()` --calls--> `connect()`  [EXTRACTED]
  tests/test_iter3.py → app/db.py
- `test_settings_and_facebook_in_config()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter4.py → app/db.py
- `test_migration_on_fresh_db_and_seed_never_overwrites_edits()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter7.py → app/db.py
- `test_partner_file_route_blocks_traversal_and_foreign_names()` --calls--> `partners_dir()`  [EXTRACTED]
  tests/test_iter4.py → app/routes/partners.py

## Import Cycles
- 2-file cycle: `app/db.py -> app/legal.py -> app/db.py`

## Communities (51 total, 5 thin omitted)

### Community 0 - "admin.py"
Cohesion: 0.06
Nodes (54): warsaw_date(), tx(), BoothIn, BoothPatch, _check_range(), _check_role(), check_token(), create_booth() (+46 more)

### Community 1 - "admin_test.py"
Cohesion: 0.14
Nodes (14): noon_iso(), arm_win(), fake_registrations(), FakeIn, force_win(), ForceWinIn, reset_my_game(), status() (+6 more)

### Community 2 - "db.py"
Cohesion: 0.19
Nodes (7): get_booth_hours(), get_db(), get_dictionary(), get_students(), _seed(), set_dictionary(), with_other_last()

### Community 3 - "cert.js"
Cohesion: 0.09
Nodes (40): C, canvasBlob(), DATE_LONG, dateLong(), drawFooterBand(), drawFrame(), drawGenotypeRow(), drawGraphic() (+32 more)

### Community 4 - "test_iter4.py"
Cohesion: 0.08
Nodes (34): add_points(), always_win(), eng(), exhaust(), put_students(), roll(), test_cup_day_filter_uses_warsaw_day(), test_engagement_day_filter() (+26 more)

### Community 5 - "graj.js"
Cohesion: 0.10
Nodes (37): formatWarsawLong(), storageGet(), storageRemove(), storageSet(), boothId, consentOk(), endDlg, enterPlay() (+29 more)

### Community 6 - "admin.js"
Cohesion: 0.09
Nodes (45): allWins, booths, checkLine(), deadlineText(), faculties, fillBoothSelects(), fillDeadline(), genotypeCell() (+37 more)

### Community 7 - "test_api.py"
Cohesion: 0.08
Nodes (19): new_session(), seed_regs(), test_admin_summary_day_vs_all(), test_admin_summary_game_by_day(), test_csv_export(), test_csv_export_zestawienie(), test_dictionary_put(), test_donors_stats_privacy() (+11 more)

### Community 8 - "main.py"
Cohesion: 0.06
Nodes (21): dev_no_cache(), booth_by_screen_token(), ekran(), favicon(), old_cup(), old_panels(), _page(), handler() (+13 more)

### Community 9 - "with"
Cohesion: 0.06
Nodes (35): jobs, obraz, testy, name, needs, runs-on, steps, on (+27 more)

### Community 10 - "test_v3.py"
Cohesion: 0.10
Nodes (30): cup_token(), test_admin_delete_vote(), test_cup_qr_closed_outside_booth_dates(), test_volunteer_permissions(), volunteer(), voter(), test_delete_volunteer_invalidates_session(), test_reset_password_invalidates_session() (+22 more)

### Community 11 - "test_iter7.py"
Cohesion: 0.08
Nodes (13): always_win(), build_old_db(), cup_token_now(), real_win(), roll(), test_cup_closes_at_deadline_boundary(), test_migration_on_fresh_db_and_seed_never_overwrites_edits(), test_test_token_is_treated_as_nonexistent() (+5 more)

### Community 12 - "test_iter3.py"
Cohesion: 0.10
Nodes (24): claim(), test_vote_flow(), vote(), force_matches(), roll(), test_actual_vote_gives_twenty(), test_best_today(), test_best_today_win_is_ten_and_resets_next_day() (+16 more)

### Community 13 - "$"
Cohesion: 0.23
Nodes (15): $, barState, boothText(), CATEGORIES, countUp(), formatDateRange(), labelTable(), MONTHS_GEN (+7 more)

### Community 14 - "partners.py"
Cohesion: 0.14
Nodes (10): add_partner(), delete_partner(), list_partners(), order_partners(), OrderIn, partner_file(), PartnerIn, partners_dir() (+2 more)

### Community 15 - "wolontariusz.js"
Cohesion: 0.23
Nodes (21): applyClosed(), CATS, clearSelection(), ctx, FINAL, hideQr(), initVolunteer(), meUrl() (+13 more)

### Community 16 - "config.py"
Cohesion: 0.15
Nodes (10): contest_deadline(), data_dir(), _db_setting(), _deadline(), env_deadline(), format_pl(), parse_deadline(), public_url() (+2 more)

### Community 17 - "routes/legal.py"
Cohesion: 0.17
Nodes (15): admin_create(), admin_delete(), admin_get(), admin_list(), admin_preview(), admin_update(), admin_version(), _body() (+7 more)

### Community 18 - "connect"
Cohesion: 0.28
Nodes (14): db_path(), connect(), init_db(), test_migration_drops_major(), test_migration_adds_iteration3b_columns(), test_migration_from_iteration_2(), test_migration_adds_columns_to_old_tables(), test_migration_backfills_wins_and_drops_raffle() (+6 more)

### Community 19 - "test_lecture.py"
Cohesion: 0.14
Nodes (8): screen_token(), test_booth_screen_rotation_invalidates_old_link(), test_lecture_booth_ignores_booth_dates(), test_lecture_code_is_memorable_on_rotation(), test_lecture_code_opens_screen_without_login(), test_lecture_rotation_keeps_old_code_working(), test_screen_with_bad_token_is_404_and_hides_play_path(), test_screen_with_good_token_works_without_login()

### Community 20 - "me"
Cohesion: 0.22
Nodes (4): resolve_booth(), code_status(), cup_qr_status(), me()

### Community 21 - "engagement"
Cohesion: 0.22
Nodes (5): category_counts(), engagement(), _faculty_rows(), live(), _wz()

### Community 22 - "cup.py"
Cohesion: 0.16
Nodes (13): cup_closed(), cup_closed_message(), cup_deadline(), claim(), ClaimIn, cup_me(), faculties(), _play_path() (+5 more)

### Community 23 - "auth.py"
Cohesion: 0.08
Nodes (19): _admin_tag(), check_admin_secret(), clear_staff_cookie(), current_staff(), ensure_game_session(), _game_signer(), hash_tag(), new_game_token() (+11 more)

### Community 24 - "reels.js"
Cohesion: 0.17
Nodes (25): qrUrl(), renderGenotype(), SHAPE_ICONS, SHAPE_NAMES, sleep(), buildReels(), cell(), confetti() (+17 more)

### Community 25 - "app"
Cohesion: 0.12
Nodes (15): container_name, env_file, environment, image, logging, ports, restart, volumes (+7 more)

### Community 26 - "environment"
Cohesion: 0.12
Nodes (15): build, command, environment, image, ports, volumes, ADMIN_SECRET, COOKIE_SECURE (+7 more)

### Community 27 - "app/game.py"
Cohesion: 0.22
Nodes (11): make_match(), new_genotype(), pick_matches(), random_genotype(), roll(), count_matches(), test_make_match_exact_positions(), test_new_genotype_retries_when_taken() (+3 more)

### Community 28 - "potwierdz.js"
Cohesion: 0.21
Nodes (17): setMessage(), buildFaculties(), buildYears(), choose(), form, ICONS, init(), LABELS (+9 more)

### Community 29 - "misc.py"
Cohesion: 0.26
Nodes (4): booth_list(), booths_public(), healthz(), qr_svg()

### Community 30 - "Connection"
Cohesion: 0.16
Nodes (11): _add_column(), _backfill_wins(), _drop_column(), fresh_genotype(), genotype_taken(), _insert_win(), _migrate(), _migrate_cup_contest() (+3 more)

### Community 31 - "api"
Cohesion: 0.17
Nodes (21): api(), fillBoothList(), init(), openEndDialog(), proceed(), showBoothList(), showLecture(), startFlow() (+13 more)

### Community 32 - "helpersi-pwr"
Cohesion: 0.12
Nodes (15): Aktualizacja, Dokumenty prawne, helpersi-pwr, Jak powstaje obraz, Jednorazowa konfiguracja GHCR, Konkurs i Token Losu, Limit prób, Migracja z obecnego wdrożenia (+7 more)

### Community 33 - "Polityka prywatności"
Cohesion: 0.18
Nodes (10): 1. Informacje ogólne, 2. Administratorzy danych, 3. Jakie dane przetwarza Serwis, 4. Pliki cookies i pamięć przeglądarki, 5. Dostawcy usług i przekazywanie danych, 6. Konkurs „HLA Match Maker” (Facebook), 7. Prawa osób, których dane dotyczą, 8. Zautomatyzowane decyzje (+2 more)

### Community 34 - "routes/game.py"
Cohesion: 0.09
Nodes (10): booth_open(), booth_state(), _booth_state(), EnterIn, _LimitReached, RollIn, screen_state(), SessionIn (+2 more)

### Community 35 - "Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”"
Cohesion: 0.20
Nodes (9): § 1. Postanowienia ogólne, § 2. Cele, § 3. Zasady korzystania z Symulatora, § 4. Konkurs – uczestnicy i zadanie, § 5. Komisja i ocena, § 6. Nagrody i prawa autorskie, § 7. Dane osobowe, § 8. Reklamacje i postanowienia końcowe (+1 more)

### Community 36 - "now"
Cohesion: 0.15
Nodes (15): now(), seconds_to_change(), test_booth_admin_crud(), test_booth_reset_stats(), vote_new(), set_clock(), test_expired_pass_gives_403_even_when_exhausted(), test_pass_is_per_booth_and_expires() (+7 more)

### Community 37 - "test_admin_test.py"
Cohesion: 0.15
Nodes (9): is_armed(), test_arm_not_consumed_when_limit_reached(), test_arm_win_wins_even_after_has_won(), test_fake_registrations(), test_force_win(), test_reset_my_game(), test_test_tools_off_without_env(), test_volunteer_and_anonymous_forbidden() (+1 more)

### Community 38 - "get_setting"
Cohesion: 0.20
Nodes (8): ensure_lecture_booth(), get_setting(), new_lecture_screen_code(), set_setting(), upgrade_seed_version(), test_no_salt_or_rotation_setting(), test_ensure_lecture_booth_copies_old_settings_token(), test_retired_cup_regulations()

### Community 39 - "now_iso"
Cohesion: 0.14
Nodes (13): day_bounds(), iso(), now_iso(), today(), is_win(), booth_pool(), create_session(), enter() (+5 more)

### Community 40 - "app/legal.py"
Cohesion: 0.16
Nodes (8): consent_updated_at(), seed(), split_title(), _update_untouched(), test_previous_seed_hashes_are_not_the_current_text(), test_seed_update_leaves_manually_edited_document(), test_seed_update_replaces_untouched_v1_only_once(), test_legal_upgrade_v3()

### Community 43 - "enter"
Cohesion: 0.18
Nodes (12): current(), _minute(), _token(), valid(), enter(), test_booth_state_play_path_only_for_staff(), test_enter_requires_session(), test_expired_qr_token_rejected_at_enter() (+4 more)

### Community 44 - "conftest.py"
Cohesion: 0.17
Nodes (5): admin(), booth(), client(), conn(), other_clients()

### Community 45 - "h"
Cohesion: 0.35
Nodes (12): loadDictionary(), loadStudents(), categorySplit(), facultyLabel(), h(), pollLive(), updateBars(), booths() (+4 more)

### Community 46 - "render"
Cohesion: 0.22
Nodes (6): legal_contact(), format_updated(), render_markdown(), render(), document_page(), documents_page()

### Community 49 - "create_booth"
Cohesion: 0.40
Nodes (3): bootstrap_booths(), create_booth(), test_bootstrap_booths()

## Knowledge Gaps
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tx()` connect `admin.py` to `admin_test.py`, `db.py`, `routes/game.py`, `get_setting`, `now_iso`, `app/legal.py`, `partners.py`, `create_booth`, `routes/legal.py`, `cup.py`, `Connection`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Should `admin.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05877167205406994 - nodes in this community are weakly interconnected._
- **Why does `$` connect `$` to `cert.js`, `graj.js`, `admin.js`, `h`, `wolontariusz.js`, `reels.js`, `potwierdz.js`, `api`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Should `admin_test.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13666666666666666 - nodes in this community are weakly interconnected._
- **Why does `connect()` connect `connect` to `db.py`, `routes/game.py`, `now`, `test_admin_test.py`, `test_iter4.py`, `test_api.py`, `main.py`, `now_iso`, `test_v3.py`, `enter`, `conftest.py`, `test_iter3.py`, `get_setting`, `app/legal.py`, `create_booth`, `Connection`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `cert.js` be split into smaller, more focused modules?**
  _Cohesion score 0.09407665505226481 - nodes in this community are weakly interconnected._
- **Should `test_iter4.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07624113475177305 - nodes in this community are weakly interconnected._