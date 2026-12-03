# Graph Report - helpers-pwr  (2026-12-03)

## Corpus Check
- 56 files · ~69,809 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: .woff2 9, (none) 4, .css 3)

## Summary
- 1220 nodes · 3096 edges · 46 communities (42 shown, 4 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 18 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `cc7da630`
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
- test_api.py
- app/game.py
- volunteer.py
- login.js
- cup.py
- claim
- reels.js
- app
- environment
- auth.py
- potwierdz.js
- misc.py
- db.py
- booth_by_screen_token
- helpersi-pwr
- Polityka prywatności
- published
- Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”
- infopack.js
- test_infopack.py
- now_iso
- lokalnie.sh script
- enter
- conftest.py
- get
- security_headers

## God Nodes (most connected - your core abstractions)
1. `$` - 113 edges
2. `connect()` - 53 edges
3. `new_session()` - 53 edges
4. `api()` - 49 edges
5. `h()` - 45 edges
6. `tx()` - 40 edges
7. `volunteer()` - 33 edges
8. `claim()` - 28 edges
9. `now_iso()` - 28 edges
10. `vote()` - 26 edges

## Surprising Connections (you probably didn't know these)
- `test_admin_ignores_time_limits()` --calls--> `now()`  [EXTRACTED]
  tests/test_accounts.py → app/config.py
- `test_force_win()` --calls--> `connect()`  [EXTRACTED]
  tests/test_admin_test.py → app/db.py
- `test_migration_on_fresh_db_and_seed_never_overwrites_edits()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter7.py → app/db.py
- `test_settings_and_facebook_in_config()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter4.py → app/db.py
- `test_parse_excel_paste()` --calls--> `parse_emails()`  [EXTRACTED]
  tests/test_accounts.py → app/routes/accounts.py

## Import Cycles
- 2-file cycle: `app/db.py -> app/legal.py -> app/db.py`

## Communities (46 total, 4 thin omitted)

### Community 0 - "admin.py"
Cohesion: 0.06
Nodes (55): warsaw_date(), tx(), BoothIn, BoothPatch, _check_range(), _check_role(), check_token(), create_booth() (+47 more)

### Community 1 - "routes/game.py"
Cohesion: 0.07
Nodes (30): now_iso(), arm_win(), fake_registrations(), FakeIn, force_win(), ForceWinIn, reset_my_game(), status() (+22 more)

### Community 2 - "app/__init__.py"
Cohesion: 0.10
Nodes (19): change_password(), ChangePasswordIn, _default_hash(), default_password_state(), DefaultPasswordIn, EmailsIn, _matches(), parse_emails() (+11 more)

### Community 3 - "cert.js"
Cohesion: 0.09
Nodes (40): C, canvasBlob(), DATE_LONG, dateLong(), drawCampaignWordmark(), drawCard(), drawFrame(), drawGenotypeRow() (+32 more)

### Community 4 - "test_iter4.py"
Cohesion: 0.05
Nodes (40): add_points(), always_win(), eng(), exhaust(), put_students(), roll(), test_cup_day_filter_uses_warsaw_day(), test_engagement_day_filter() (+32 more)

### Community 5 - "graj.js"
Cohesion: 0.09
Nodes (46): showCredentials(), boothText(), formatWarsawLong(), getConfig(), storageGet(), storageRemove(), boothId, consentOk() (+38 more)

### Community 6 - "admin.js"
Cohesion: 0.09
Nodes (57): allWins, booths, checkLine(), deadlineText(), faculties, fillBoothSelects(), fillDeadline(), genotypeCell() (+49 more)

### Community 7 - "test_api.py"
Cohesion: 0.10
Nodes (17): is_armed(), test_arm_not_consumed_when_limit_reached(), test_arm_win_wins_even_after_has_won(), test_force_win(), test_reset_my_game(), test_test_tools_off_without_env(), test_volunteer_and_anonymous_forbidden(), test_wipe() (+9 more)

### Community 8 - "main.py"
Cohesion: 0.11
Nodes (8): ekran(), favicon(), lifespan(), old_cup(), old_panels(), _screen_booth(), stoisko(), _asset_version()

### Community 9 - "with"
Cohesion: 0.06
Nodes (35): jobs, obraz, testy, name, needs, runs-on, steps, on (+27 more)

### Community 10 - "test_v3.py"
Cohesion: 0.11
Nodes (30): cup_token(), test_cup_qr_closed_outside_booth_dates(), test_volunteer_permissions(), volunteer(), voter(), test_delete_volunteer_invalidates_session(), test_reset_password_invalidates_session(), test_volunteer_account_lifecycle() (+22 more)

### Community 11 - "test_iter7.py"
Cohesion: 0.08
Nodes (15): always_win(), build_old_db(), cup_token_now(), real_win(), roll(), set_clock(), test_cup_closes_at_deadline_boundary(), test_migration_on_fresh_db_and_seed_never_overwrites_edits() (+7 more)

### Community 12 - "test_iter3.py"
Cohesion: 0.13
Nodes (16): enter(), force_matches(), roll(), test_best_today(), test_best_today_win_is_ten_and_resets_next_day(), test_bonus_is_spent_after_the_daily_pool_then_429(), test_booth_state_play_path_only_for_staff(), test_enter_requires_session() (+8 more)

### Community 13 - "$"
Cohesion: 0.13
Nodes (29): $, barState, CATEGORIES, countUp(), formatDateRange(), labelTable(), MONTHS_GEN, parseIsoDate() (+21 more)

### Community 14 - "partners.py"
Cohesion: 0.07
Nodes (22): data_dir(), admin_get_infopack(), admin_preview_infopack(), admin_put_infopack(), admin_upload_image(), get_infopack(), ImageIn, infopack_dir() (+14 more)

### Community 15 - "wolontariusz.js"
Cohesion: 0.23
Nodes (19): CATS, clearSelection(), ctx, FINAL, hideQr(), initVolunteer(), meUrl(), msg (+11 more)

### Community 16 - "config.py"
Cohesion: 0.18
Nodes (12): contest_deadline(), cup_closed(), cup_closed_message(), cup_deadline(), _db_setting(), _deadline(), env_deadline(), format_pl() (+4 more)

### Community 17 - "routes/legal.py"
Cohesion: 0.17
Nodes (15): admin_create(), admin_delete(), admin_get(), admin_list(), admin_preview(), admin_update(), admin_version(), _body() (+7 more)

### Community 18 - "test_api.py"
Cohesion: 0.10
Nodes (12): today(), seed_regs(), test_admin_summary_day_vs_all(), test_admin_summary_game_by_day(), test_booth_admin_crud(), test_booth_reset_stats(), test_bootstrap_booths(), test_csv_export() (+4 more)

### Community 19 - "app/game.py"
Cohesion: 0.19
Nodes (12): is_win(), make_match(), new_genotype(), pick_matches(), random_genotype(), roll(), count_matches(), test_make_match_exact_positions() (+4 more)

### Community 20 - "volunteer.py"
Cohesion: 0.14
Nodes (6): resolve_booth(), code_status(), cup_qr(), cup_qr_status(), CupQrIn, me()

### Community 21 - "login.js"
Cohesion: 0.22
Nodes (16): confirmBooth(), enter(), init(), loadBoothChoices(), lsGet(), lsSet(), maybeRedirect(), msg (+8 more)

### Community 22 - "cup.py"
Cohesion: 0.18
Nodes (9): _by_admin(), claim(), _claim_by_admin(), ClaimIn, cup_me(), faculties(), _play_path(), vote() (+1 more)

### Community 23 - "claim"
Cohesion: 0.11
Nodes (18): claim(), test_admin_delete_vote(), test_dictionary_put(), test_donors_stats_privacy(), test_vote_flow(), test_vote_invalid_dictionary(), vote(), test_actual_vote_gives_twenty() (+10 more)

### Community 24 - "reels.js"
Cohesion: 0.32
Nodes (13): SHAPE_ICONS, SHAPE_NAMES, sleep(), buildReels(), cell(), fadeIn(), fill(), landMotion() (+5 more)

### Community 25 - "app"
Cohesion: 0.12
Nodes (15): container_name, env_file, environment, image, logging, ports, restart, volumes (+7 more)

### Community 26 - "environment"
Cohesion: 0.12
Nodes (15): build, command, environment, image, ports, volumes, ADMIN_SECRET, COOKIE_SECURE (+7 more)

### Community 27 - "auth.py"
Cohesion: 0.05
Nodes (30): _admin_tag(), any_staff(), check_admin_secret(), clear_staff_cookie(), current_staff(), ensure_game_session(), _game_signer(), hash_tag() (+22 more)

### Community 28 - "potwierdz.js"
Cohesion: 0.21
Nodes (17): setMessage(), buildFaculties(), buildYears(), choose(), form, ICONS, init(), LABELS (+9 more)

### Community 29 - "misc.py"
Cohesion: 0.24
Nodes (6): public_url(), booth_list(), booths_public(), get_config(), healthz(), qr_svg()

### Community 30 - "db.py"
Cohesion: 0.05
Nodes (52): day_bounds(), db_path(), _add_column(), _backfill_wins(), bootstrap_booths(), category_counts(), connect(), create_booth() (+44 more)

### Community 31 - "booth_by_screen_token"
Cohesion: 0.33
Nodes (3): booth_by_screen_token(), zajecia(), test_empty_or_missing_token_never_matches()

### Community 32 - "helpersi-pwr"
Cohesion: 0.12
Nodes (15): Aktualizacja, Dokumenty prawne, helpersi-pwr, Jak powstaje obraz, Jednorazowa konfiguracja GHCR, Konkurs i Token Losu, Limit prób, Migracja z obecnego wdrożenia (+7 more)

### Community 33 - "Polityka prywatności"
Cohesion: 0.18
Nodes (10): 1. Informacje ogólne, 2. Administratorzy danych, 3. Jakie dane przetwarza Serwis, 4. Pliki cookies i pamięć przeglądarki, 5. Dostawcy usług i przekazywanie danych, 6. Konkurs „HLA Match Maker” (Facebook), 7. Prawa osób, których dane dotyczą, 8. Zautomatyzowane decyzje (+2 more)

### Community 35 - "Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”"
Cohesion: 0.20
Nodes (9): § 1. Postanowienia ogólne, § 2. Cele, § 3. Zasady korzystania z Symulatora, § 4. Konkurs – uczestnicy i zadanie, § 5. Komisja i ocena, § 6. Nagrody i prawa autorskie, § 7. Dane osobowe, § 8. Reklamacje i postanowienia końcowe (+1 more)

### Community 37 - "infopack.js"
Cohesion: 0.36
Nodes (11): formatWarsaw(), storageSet(), guard(), initInfopack(), insertAtCursor(), loadAdmin(), loadViewer(), readBase64() (+3 more)

### Community 39 - "test_infopack.py"
Cohesion: 0.24
Nodes (6): iso(), noon_iso(), _b64(), test_image_upload_validation_and_fetch(), test_permissions_anonymous_and_volunteer(), test_save_render_escaping_and_updated_at()

### Community 40 - "now_iso"
Cohesion: 0.15
Nodes (9): consent_updated_at(), seed(), split_title(), _update_untouched(), upgrade_seed_version(), test_previous_seed_hashes_are_not_the_current_text(), test_seed_update_leaves_manually_edited_document(), test_seed_update_replaces_untouched_v1_only_once() (+1 more)

### Community 43 - "enter"
Cohesion: 0.20
Nodes (14): now(), current(), _minute(), seconds_to_change(), _token(), valid(), set_clock(), test_expired_pass_gives_403_even_when_exhausted() (+6 more)

### Community 44 - "conftest.py"
Cohesion: 0.16
Nodes (6): admin(), booth(), client(), conn(), other_clients(), _ensure_infopack_router()

### Community 46 - "get"
Cohesion: 0.18
Nodes (8): legal_contact(), format_updated(), render_markdown(), _page(), handler(), render(), document_page(), documents_page()

### Community 49 - "security_headers"
Cohesion: 0.25
Nodes (3): dev_no_cache(), security_headers(), validation_error()

## Knowledge Gaps
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tx()` connect `admin.py` to `routes/game.py`, `app/__init__.py`, `now_iso`, `partners.py`, `routes/legal.py`, `volunteer.py`, `cup.py`, `db.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `admin.py` be split into smaller, more focused modules?**
  _Cohesion score 0.056022408963585436 - nodes in this community are weakly interconnected._
- **Why does `connect()` connect `db.py` to `test_iter4.py`, `test_api.py`, `main.py`, `now_iso`, `test_v3.py`, `conftest.py`, `test_iter3.py`, `test_api.py`, `volunteer.py`, `claim`, `booth_by_screen_token`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `routes/game.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07080200501253132 - nodes in this community are weakly interconnected._
- **Why does `now_iso()` connect `routes/game.py` to `admin.py`, `app/__init__.py`, `test_infopack.py`, `now_iso`, `test_v3.py`, `enter`, `partners.py`, `config.py`, `routes/legal.py`, `volunteer.py`, `cup.py`, `auth.py`, `db.py`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `app/__init__.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10158730158730159 - nodes in this community are weakly interconnected._
- **Should `cert.js` be split into smaller, more focused modules?**
  _Cohesion score 0.09080841638981174 - nodes in this community are weakly interconnected._