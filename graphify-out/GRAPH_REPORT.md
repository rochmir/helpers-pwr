# Graph Report - helpers-pwr  (2026-12-09)

## Corpus Check
- 60 files · ~76,319 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: .woff2 9, (none) 4, .css 4)

## Summary
- 1329 nodes · 3412 edges · 59 communities (48 shown, 11 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 24 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `40700085`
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
- volunteer
- login.js
- dayclose.py
- vote
- reels.js
- app
- environment
- login.py
- setMessage
- misc.py
- create_booth
- admin_test.py
- helpersi-pwr
- Polityka prywatności
- infopack.js
- Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”
- connect
- infopack.py
- main.py
- now_iso
- lokalnie.sh script
- conftest.py
- db.py
- auth.py
- security_headers
- Throttle
- tx
- BaseModel
- Connection
- post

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
- `test_password_hash_not_plaintext()` --calls--> `connect()`  [EXTRACTED]
  tests/test_iter3.py → app/db.py
- `test_settings_and_facebook_in_config()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter4.py → app/db.py
- `test_migration_on_fresh_db_and_seed_never_overwrites_edits()` --calls--> `init_db()`  [EXTRACTED]
  tests/test_iter7.py → app/db.py
- `test_admin_ignores_time_limits()` --calls--> `now()`  [EXTRACTED]
  tests/test_accounts.py → app/config.py

## Import Cycles
- 2-file cycle: `app/db.py -> app/legal.py -> app/db.py`

## Communities (59 total, 11 thin omitted)

### Community 0 - "admin.py"
Cohesion: 0.09
Nodes (25): public_url(), get_dictionary(), check_token(), _csv(), days(), DictionaryIn, export_csv(), get_booth_hours() (+17 more)

### Community 1 - "routes/game.py"
Cohesion: 0.06
Nodes (22): booth_by_screen_token(), ekran(), favicon(), old_cup(), old_panels(), _screen_booth(), zajecia(), seconds_to_change() (+14 more)

### Community 2 - "app/__init__.py"
Cohesion: 0.09
Nodes (19): change_password(), ChangePasswordIn, _default_hash(), default_password_state(), DefaultPasswordIn, EmailsIn, _matches(), parse_emails() (+11 more)

### Community 3 - "cert.js"
Cohesion: 0.07
Nodes (52): C, canvasBlob(), DATE_LONG, dateLong(), drawCampaignWordmark(), drawCard(), drawFrame(), drawGenotypeRow() (+44 more)

### Community 4 - "test_iter4.py"
Cohesion: 0.05
Nodes (43): add_points(), always_win(), eng(), exhaust(), put_students(), roll(), test_cup_day_filter_uses_warsaw_day(), test_engagement_day_filter() (+35 more)

### Community 5 - "graj.js"
Cohesion: 0.09
Nodes (50): api(), formatWarsawLong(), storageGet(), storageRemove(), boothId, consentOk(), dots, endDlg (+42 more)

### Community 6 - "admin.js"
Cohesion: 0.10
Nodes (37): allWins, booths, checkLine(), deadlineText(), faculties, fillDeadline(), genotypeCell(), graphicButton() (+29 more)

### Community 7 - "new_session"
Cohesion: 0.08
Nodes (20): is_armed(), test_arm_not_consumed_when_limit_reached(), test_arm_win_wins_even_after_has_won(), test_force_win(), test_reset_my_game(), test_test_tools_off_without_env(), test_volunteer_and_anonymous_forbidden(), test_wipe() (+12 more)

### Community 8 - "h"
Cohesion: 0.18
Nodes (25): renderScreenLink(), toggleEditRow(), toggleGameRow(), toggleRowBox(), toggleScreenRow(), toggleVoteEdit(), h(), icon() (+17 more)

### Community 9 - "with"
Cohesion: 0.06
Nodes (35): jobs, obraz, testy, name, needs, runs-on, steps, on (+27 more)

### Community 10 - "test_v3.py"
Cohesion: 0.15
Nodes (25): claim(), cup_token(), voter(), set_clock(), add_partner(), issue(), status(), test_claim_window_message_after_11_min() (+17 more)

### Community 11 - "test_iter7.py"
Cohesion: 0.08
Nodes (12): always_win(), build_old_db(), cup_token_now(), real_win(), roll(), test_cup_closes_at_deadline_boundary(), test_migration_on_fresh_db_and_seed_never_overwrites_edits(), test_test_token_is_treated_as_nonexistent() (+4 more)

### Community 12 - "test_iter3.py"
Cohesion: 0.09
Nodes (27): now(), current(), enter(), force_matches(), roll(), test_best_today(), test_best_today_win_is_ten_and_resets_next_day(), test_bonus_is_spent_before_the_daily_pool_then_429() (+19 more)

### Community 13 - "$"
Cohesion: 0.13
Nodes (29): fillBoothSelects(), loadBooths(), loadDictionary(), loadStudents(), updateTestLinks(), $, barState, boothText() (+21 more)

### Community 14 - "partners.py"
Cohesion: 0.14
Nodes (10): add_partner(), delete_partner(), list_partners(), order_partners(), OrderIn, partner_file(), PartnerIn, partners_dir() (+2 more)

### Community 15 - "wolontariusz.js"
Cohesion: 0.17
Nodes (28): applyClosed(), CATS, checkClose(), clearSelection(), closeStep(), closeUrl(), ctx, FINAL (+20 more)

### Community 16 - "config.py"
Cohesion: 0.11
Nodes (13): contest_deadline(), data_dir(), _db_setting(), _deadline(), env_deadline(), format_pl(), iso(), legal_contact() (+5 more)

### Community 17 - "routes/legal.py"
Cohesion: 0.10
Nodes (24): format_updated(), published(), render_markdown(), _page(), handler(), render(), admin_create(), admin_delete() (+16 more)

### Community 18 - "test_api.py"
Cohesion: 0.09
Nodes (16): _first_vote(), seed_regs(), test_admin_list_votes(), test_admin_patch_vote(), test_admin_patch_vote_404_and_roles(), test_admin_patch_vote_invalid(), test_admin_summary_day_vs_all(), test_admin_summary_new_counts() (+8 more)

### Community 19 - "app/game.py"
Cohesion: 0.17
Nodes (12): is_win(), make_match(), new_genotype(), pick_matches(), random_genotype(), roll(), count_matches(), test_make_match_exact_positions() (+4 more)

### Community 20 - "volunteer"
Cohesion: 0.13
Nodes (19): test_admin_add_vote(), test_cup_qr_closed_outside_booth_dates(), test_volunteer_permissions(), volunteer(), add(), count(), test_closure_publishes_only_after_approval(), test_coordinator_role() (+11 more)

### Community 21 - "login.js"
Cohesion: 0.21
Nodes (16): confirmBooth(), COORDINATOR_SECTIONS, enter(), init(), loadBoothChoices(), lsGet(), lsSet(), maybeRedirect() (+8 more)

### Community 22 - "dayclose.py"
Cohesion: 0.05
Nodes (35): resolve_booth(), cup_closed(), cup_closed_message(), cup_deadline(), today(), _by_admin(), claim(), _claim_by_admin() (+27 more)

### Community 23 - "vote"
Cohesion: 0.14
Nodes (12): test_admin_delete_vote(), test_dictionary_put(), test_donors_stats_privacy(), test_vote_flow(), vote(), test_actual_vote_gives_twenty(), test_bonus_accumulates_across_vote_and_post(), test_cup_vote_gives_bonus_to_existing_session() (+4 more)

### Community 24 - "reels.js"
Cohesion: 0.16
Nodes (25): qrUrl(), renderGenotype(), SHAPE_ICONS, SHAPE_NAMES, sleep(), buildReels(), cell(), confetti() (+17 more)

### Community 25 - "app"
Cohesion: 0.12
Nodes (15): container_name, env_file, environment, image, logging, ports, restart, volumes (+7 more)

### Community 26 - "environment"
Cohesion: 0.12
Nodes (15): build, command, environment, image, ports, volumes, ADMIN_SECRET, COOKIE_SECURE (+7 more)

### Community 27 - "login.py"
Cohesion: 0.27
Nodes (7): _booth_view(), BoothIn, choose_booth(), login(), LoginIn, logout(), me()

### Community 28 - "setMessage"
Cohesion: 0.26
Nodes (13): initClosures(), load(), render(), isoDay(), key(), STATUS, formatDateTime(), setMessage() (+5 more)

### Community 29 - "misc.py"
Cohesion: 0.21
Nodes (6): consent_updated_at(), booth_list(), booths_public(), get_config(), healthz(), qr_svg()

### Community 30 - "create_booth"
Cohesion: 0.40
Nodes (3): create_booth(), fresh_genotype(), reset_genotype()

### Community 31 - "admin_test.py"
Cohesion: 0.13
Nodes (13): record_win(), arm_win(), fake_registrations(), FakeIn, force_win(), ForceWinIn, reset_my_game(), wipe() (+5 more)

### Community 32 - "helpersi-pwr"
Cohesion: 0.12
Nodes (15): Aktualizacja, Dokumenty prawne, helpersi-pwr, Jak powstaje obraz, Jednorazowa konfiguracja GHCR, Konkurs i Token Losu, Limit prób, Migracja z obecnego wdrożenia (+7 more)

### Community 33 - "Polityka prywatności"
Cohesion: 0.18
Nodes (10): 1. Informacje ogólne, 2. Administratorzy danych, 3. Jakie dane przetwarza Serwis, 4. Pliki cookies i pamięć przeglądarki, 5. Dostawcy usług i przekazywanie danych, 6. Konkurs „HLA Match Maker” (Facebook), 7. Prawa osób, których dane dotyczą, 8. Zautomatyzowane decyzje (+2 more)

### Community 34 - "infopack.js"
Cohesion: 0.40
Nodes (10): storageSet(), guard(), initInfopack(), insertAtCursor(), loadAdmin(), loadViewer(), readBase64(), setExternalLinks() (+2 more)

### Community 35 - "Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”"
Cohesion: 0.20
Nodes (9): § 1. Postanowienia ogólne, § 2. Cele, § 3. Zasady korzystania z Symulatora, § 4. Konkurs – uczestnicy i zadanie, § 5. Komisja i ocena, § 6. Nagrody i prawa autorskie, § 7. Dane osobowe, § 8. Reklamacje i postanowienia końcowe (+1 more)

### Community 36 - "connect"
Cohesion: 0.07
Nodes (37): day_bounds(), db_path(), warsaw_date(), bootstrap_booths(), category_counts(), connect(), ensure_lecture_booth(), get_setting() (+29 more)

### Community 37 - "infopack.py"
Cohesion: 0.16
Nodes (10): _minute(), _token(), valid(), admin_preview_infopack(), admin_upload_image(), ImageIn, infopack_dir(), infopack_image() (+2 more)

### Community 38 - "main.py"
Cohesion: 0.10
Nodes (6): lifespan(), stoisko(), status(), attempts_left(), booth_open(), _LimitReached

### Community 40 - "now_iso"
Cohesion: 0.20
Nodes (9): now_iso(), seed(), split_title(), _update_untouched(), upgrade_seed_version(), _asset_version(), test_previous_seed_hashes_are_not_the_current_text(), test_seed_update_leaves_manually_edited_document() (+1 more)

### Community 44 - "conftest.py"
Cohesion: 0.11
Nodes (10): admin(), booth(), client(), conn(), other_clients(), _b64(), _ensure_infopack_router(), test_image_upload_validation_and_fetch() (+2 more)

### Community 45 - "db.py"
Cohesion: 0.12
Nodes (15): _add_column(), _backfill_wins(), _drop_column(), genotype_taken(), get_booth_hours(), get_db(), get_students(), _insert_win() (+7 more)

### Community 48 - "auth.py"
Cohesion: 0.08
Nodes (20): _admin_tag(), any_staff(), check_admin_secret(), clear_staff_cookie(), current_staff(), ensure_game_session(), _game_signer(), hash_tag() (+12 more)

### Community 49 - "security_headers"
Cohesion: 0.25
Nodes (3): dev_no_cache(), security_headers(), validation_error()

### Community 54 - "tx"
Cohesion: 0.19
Nodes (8): tx(), delete_booth(), delete_volunteer(), delete_vote(), _only_volunteers(), PasswordIn, reset_volunteer_password(), admin_put_infopack()

### Community 58 - "BaseModel"
Cohesion: 0.13
Nodes (15): BoothIn, BoothPatch, _check_range(), _check_role(), create_booth(), create_volunteer(), Faculty, _iso_date() (+7 more)

### Community 59 - "Connection"
Cohesion: 0.17
Nodes (9): _deadline_view(), get_settings(), _local_minute(), _normalize_deadline(), put_settings(), _settings_view(), submit_token(), unsubmit_token() (+1 more)

### Community 61 - "post"
Cohesion: 0.20
Nodes (5): add_vote(), reset_all_stats(), reset_stats(), rotate_booth_screen(), VoteAddIn

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tx()` connect `tx` to `admin.py`, `app/__init__.py`, `connect`, `now_iso`, `db.py`, `partners.py`, `routes/legal.py`, `dayclose.py`, `BaseModel`, `Connection`, `post`, `create_booth`, `admin_test.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Should `admin.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08636977058029689 - nodes in this community are weakly interconnected._
- **Why does `$` connect `$` to `infopack.js`, `cert.js`, `graj.js`, `admin.js`, `h`, `wolontariusz.js`, `login.js`, `reels.js`, `setMessage`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `routes/game.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0627177700348432 - nodes in this community are weakly interconnected._
- **Why does `connect()` connect `connect` to `routes/game.py`, `test_iter4.py`, `main.py`, `new_session`, `now_iso`, `test_v3.py`, `conftest.py`, `db.py`, `test_iter3.py`, `test_api.py`, `volunteer`, `vote`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `app/__init__.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0946969696969697 - nodes in this community are weakly interconnected._
- **Should `cert.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06558441558441558 - nodes in this community are weakly interconnected._