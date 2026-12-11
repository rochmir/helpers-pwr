# Graph Report - helpers-pwr  (2026-12-11)

## Corpus Check
- 77 files · ~84,546 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 20 file(s) not represented in the graph (top: .woff2 9, .css 6, (none) 4)

## Summary
- 1534 nodes · 3727 edges · 145 communities (58 shown, 87 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 29 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `eac6ce6b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- game.py
- cert.js
- test_iter4.py
- graj.js
- admin.js
- vote
- reels.js
- with
- test_v3.py
- test_iter7.py
- test_iter3.py
- main.py
- partners.py
- wolontariusz.js
- config.py
- test_api.py
- test_gra_export.py
- app/__init__.py
- login.js
- statystyki.js
- $
- gra-admin.js
- app
- environment
- setMessage
- dayclose.py
- now
- gra/routes/test.py
- Dokumentacja techniczna
- Polityka prywatności
- gra/routes/admin.py
- Regulamin symulatora edukacyjnego i konkursu twórczego „HLA Match Maker”
- booths_public
- routes/legal.py
- now_iso
- lokalnie.sh script
- test_accounts.py
- app/db.py
- claim
- auth.py
- security_headers
- Connection
- Throttle
- routes/legal.py
- any_staff
- accounts.py
- akcja/routes/admin.py
- volunteer
- infopack.py
- admin_settings.py
- get_dictionary
- login.py
- today
- pages.py
- export_csv
- test_game_settings.py
- getConfig
- ensure_game_session
- secret_key
- panel-link.js
- _admin_tag
- db_path
- gra/__init__.py
- record_win

## God Nodes (most connected - your core abstractions)
1. `$` - 125 edges
2. `h()` - 67 edges
3. `api()` - 64 edges
4. `new_session()` - 62 edges
5. `volunteer()` - 39 edges
6. `connect()` - 36 edges
7. `setMessage()` - 35 edges
8. `now_iso()` - 35 edges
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
- `test_migration_allows_coordinator_role()` --calls--> `connect()`  [EXTRACTED]
  tests/test_dayclose.py → app/db.py

## Import Cycles
- 2-file cycle: `app/db.py -> app/legal.py -> app/db.py`

## Communities (145 total, 87 thin omitted)

### Community 1 - "game.py"
Cohesion: 0.12
Nodes (17): now_iso(), booth_pool(), booth_state(), _booth_state(), create_session(), enter(), EnterIn, game_state() (+9 more)

### Community 3 - "cert.js"
Cohesion: 0.09
Nodes (29): C, canvasBlob(), DATE_LONG, drawCampaignWordmark(), drawCard(), drawFrame(), drawGenotypeRow(), drawLogoRow() (+21 more)

### Community 4 - "test_iter4.py"
Cohesion: 0.05
Nodes (39): add_points(), always_win(), eng(), exhaust(), put_students(), roll(), test_cup_day_filter_uses_warsaw_day(), test_engagement_day_filter() (+31 more)

### Community 5 - "graj.js"
Cohesion: 0.08
Nodes (49): formatWarsawLong(), storageRemove(), boothId, consentOk(), dailyN(), dots, endDlg, enterPlay() (+41 more)

### Community 6 - "admin.js"
Cohesion: 0.09
Nodes (52): booths, deadlineText(), faculties, fillDeadline(), graphicButton(), graphicMsg(), guard(), initAdmin() (+44 more)

### Community 7 - "vote"
Cohesion: 0.09
Nodes (16): is_armed(), test_arm_not_consumed_when_limit_reached(), test_arm_win_wins_even_after_has_won(), test_reset_my_game(), test_test_tools_off_without_env(), test_volunteer_and_anonymous_forbidden(), test_wipe(), test_dictionary_put() (+8 more)

### Community 8 - "reels.js"
Cohesion: 0.16
Nodes (25): sleep(), renderGenotype(), SHAPE_ICONS, SHAPE_NAMES, shapeEl(), buildReels(), cell(), confetti() (+17 more)

### Community 9 - "with"
Cohesion: 0.06
Nodes (35): jobs, obraz, testy, name, needs, runs-on, steps, on (+27 more)

### Community 10 - "test_v3.py"
Cohesion: 0.12
Nodes (27): claim(), cup_token(), test_vote_invalid_dictionary(), voter(), test_bonus_accumulates_across_vote_and_post(), test_closed_cup_410_gives_no_bonus(), test_cup_vote_without_session_creates_one(), test_rejected_votes_give_no_bonus() (+19 more)

### Community 11 - "test_iter7.py"
Cohesion: 0.07
Nodes (16): always_win(), build_old_db(), cup_token_now(), real_win(), roll(), set_clock(), test_cup_closes_at_deadline_boundary(), test_migration_after_old_version_keeps_cup_votes() (+8 more)

### Community 12 - "test_iter3.py"
Cohesion: 0.10
Nodes (22): enter(), new_session(), test_admin_summary_game_by_day(), test_header_token_ignored(), test_roll_limit_then_daily_reset(), test_roll_requires_session_and_booth(), test_session_and_roll(), test_session_reused_without_captcha() (+14 more)

### Community 13 - "main.py"
Cohesion: 0.11
Nodes (9): booth_by_screen_token(), ekran(), favicon(), old_cup(), old_panels(), _screen_booth(), stoisko(), zajecia() (+1 more)

### Community 14 - "partners.py"
Cohesion: 0.14
Nodes (11): add_partner(), delete_partner(), list_partners(), order_partners(), OrderIn, partner_file(), PartnerIn, partners_dir() (+3 more)

### Community 15 - "wolontariusz.js"
Cohesion: 0.16
Nodes (30): qrUrl(), applyClosed(), applyPostBonus(), CATS, checkClose(), clearSelection(), closeStep(), closeUrl() (+22 more)

### Community 16 - "config.py"
Cohesion: 0.15
Nodes (16): get_config(), _cup_info(), contest_deadline(), cup_closed(), cup_closed_message(), cup_deadline(), _db_setting(), _deadline() (+8 more)

### Community 18 - "test_api.py"
Cohesion: 0.07
Nodes (26): connect(), _first_vote(), seed_regs(), test_admin_add_vote(), test_admin_delete_vote(), test_admin_list_votes(), test_admin_patch_vote(), test_admin_patch_vote_404_and_roles() (+18 more)

### Community 19 - "test_gra_export.py"
Cohesion: 0.07
Nodes (27): game_rows(), hour_of(), _hourly_events(), hours_rows(), _one(), is_win(), make_match(), new_genotype() (+19 more)

### Community 21 - "login.js"
Cohesion: 0.20
Nodes (17): confirmBooth(), COORDINATOR_SECTIONS, enter(), init(), loadBoothChoices(), lsGet(), lsSet(), maybeRedirect() (+9 more)

### Community 22 - "statystyki.js"
Cohesion: 0.26
Nodes (12): barState, CATEGORIES, categorySplit(), countUp(), pollLive(), setCount(), updateBars(), booths() (+4 more)

### Community 23 - "$"
Cohesion: 0.16
Nodes (26): fillBoothSelects(), loadBooths(), $, boothText(), fillGame(), formatDateRange(), labelTable(), MONTHS_GEN (+18 more)

### Community 24 - "gra-admin.js"
Cohesion: 0.10
Nodes (38): api(), allWins, applyGameSettings(), BONUS, boothGameAction(), boothGameMenu(), buildOddsForm(), checkLine() (+30 more)

### Community 25 - "app"
Cohesion: 0.12
Nodes (15): container_name, env_file, environment, image, logging, ports, restart, volumes (+7 more)

### Community 26 - "environment"
Cohesion: 0.12
Nodes (15): build, command, environment, image, ports, volumes, ADMIN_SECRET, COOKIE_SECURE (+7 more)

### Community 28 - "setMessage"
Cohesion: 0.13
Nodes (26): initClosures(), load(), render(), isoDay(), key(), STATUS, formatDateTime(), proby() (+18 more)

### Community 29 - "dayclose.py"
Cohesion: 0.09
Nodes (17): _apply(), approve_closure(), close_day(), close_day_status(), CountIn, delete_closure(), _get(), _key() (+9 more)

### Community 30 - "now"
Cohesion: 0.18
Nodes (15): now(), current(), _minute(), seconds_to_change(), _token(), valid(), set_clock(), test_expired_pass_gives_403_even_when_exhausted() (+7 more)

### Community 31 - "gra/routes/test.py"
Cohesion: 0.16
Nodes (11): attempts_left(), arm_win(), force_win(), ForceWinIn, reset_my_game(), status(), wipe(), WipeIn (+3 more)

### Community 32 - "Dokumentacja techniczna"
Cohesion: 0.07
Nodes (26): Aktualizacja, Dokumentacja techniczna, Dokumenty prawne, Eksport statystyk symulatora (CSV), Jak powstaje obraz, Jednorazowa konfiguracja GHCR, Konkurs i Token Losu, Limit prób (+18 more)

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
Cohesion: 0.23
Nodes (5): get_booth_hours(), booth_list(), booths_public(), healthz(), qr_svg()

### Community 38 - "routes/legal.py"
Cohesion: 0.18
Nodes (12): admin_delete(), admin_get(), admin_list(), admin_version(), document_page(), documents_page(), list_public(), old_privacy() (+4 more)

### Community 40 - "now_iso"
Cohesion: 0.13
Nodes (11): set_setting(), consent_updated_at(), seed(), split_title(), _update_untouched(), upgrade_seed_version(), test_previous_seed_hashes_are_not_the_current_text(), test_seed_update_leaves_manually_edited_document() (+3 more)

### Community 44 - "test_accounts.py"
Cohesion: 0.11
Nodes (11): admin(), booth(), client(), conn(), other_clients(), _zegar_przed_terminem(), _b64(), _ensure_infopack_router() (+3 more)

### Community 45 - "app/db.py"
Cohesion: 0.12
Nodes (18): get_students(), _add_column(), _backfill_wins(), bootstrap_booths(), create_booth(), _drop_column(), ensure_lecture_booth(), fresh_genotype() (+10 more)

### Community 46 - "claim"
Cohesion: 0.18
Nodes (9): _by_admin(), claim(), _claim_by_admin(), ClaimIn, cup_me(), faculties(), _play_path(), vote() (+1 more)

### Community 48 - "auth.py"
Cohesion: 0.17
Nodes (3): require_coordinator(), require_volunteer(), get_db()

### Community 49 - "security_headers"
Cohesion: 0.25
Nodes (3): dev_no_cache(), security_headers(), validation_error()

### Community 51 - "Connection"
Cohesion: 0.16
Nodes (13): days(), delete_booth(), delete_volunteer(), delete_vote(), get_booth_hours(), get_dictionary(), get_settings(), get_students() (+5 more)

### Community 55 - "routes/legal.py"
Cohesion: 0.26
Nodes (8): admin_create(), admin_preview(), admin_update(), _body(), DocumentIn, DocumentPatch, PreviewIn, _title()

### Community 58 - "any_staff"
Cohesion: 0.31
Nodes (4): any_staff(), current_staff(), optional_game_session(), optional_staff()

### Community 62 - "accounts.py"
Cohesion: 0.10
Nodes (19): change_password(), ChangePasswordIn, _default_hash(), default_password_state(), DefaultPasswordIn, EmailsIn, _matches(), parse_emails() (+11 more)

### Community 63 - "akcja/routes/admin.py"
Cohesion: 0.11
Nodes (26): add_vote(), BoothIn, BoothPatch, _check_range(), _check_role(), create_booth(), create_volunteer(), DictionaryIn (+18 more)

### Community 64 - "volunteer"
Cohesion: 0.16
Nodes (16): test_cup_qr_closed_outside_booth_dates(), test_volunteer_permissions(), volunteer(), add(), count(), test_closure_publishes_only_after_approval(), test_coordinator_role(), test_missing_closure_and_permissions() (+8 more)

### Community 65 - "infopack.py"
Cohesion: 0.12
Nodes (13): admin_get_infopack(), admin_preview_infopack(), admin_put_infopack(), admin_upload_image(), get_infopack(), ImageIn, infopack_dir(), infopack_image() (+5 more)

### Community 66 - "admin_settings.py"
Cohesion: 0.24
Nodes (7): contest_deadline_view(), deadline_view(), local_minute(), normalize_deadline(), normalize_facebook_url(), put_settings(), _settings_view()

### Community 67 - "get_dictionary"
Cohesion: 0.13
Nodes (12): category_counts(), get_dictionary(), set_dictionary(), admin_stats(), donor_filter(), engagement(), _faculty_rows(), live() (+4 more)

### Community 68 - "login.py"
Cohesion: 0.25
Nodes (8): _booth_view(), BoothIn, choose_booth(), login(), LoginIn, logout(), me(), clear_staff_cookie()

### Community 69 - "today"
Cohesion: 0.20
Nodes (4): cup_qr(), CupQrIn, today(), booth_open()

### Community 70 - "pages.py"
Cohesion: 0.18
Nodes (4): _page(), handler(), _asset_version(), render()

### Community 72 - "export_csv"
Cohesion: 0.22
Nodes (4): _csv(), export_csv(), warsaw_date(), game_summary()

### Community 74 - "test_game_settings.py"
Cohesion: 0.28
Nodes (10): body(), roll(), test_access(), test_bonus_change_affects_vote_and_post(), test_daily_attempts_limit(), test_history(), test_put_round_trip_and_public_config(), test_settings_put_keeps_fields_not_sent() (+2 more)

### Community 75 - "getConfig"
Cohesion: 0.35
Nodes (12): dateLong(), drawGraphic(), makeCanvas(), prepare(), renderDonorCert(), renderPlayerCert(), renderResultCert(), renderSocial() (+4 more)

### Community 135 - "ensure_game_session"
Cohesion: 0.32
Nodes (5): ensure_game_session(), new_game_token(), set_game_cookie(), set_staff_cookie(), cookie_secure()

### Community 136 - "secret_key"
Cohesion: 0.20
Nodes (5): _game_signer(), read_game_token(), _staff_serializer(), secret_key(), test_old_pin_cookie_session_no_longer_valid()

### Community 138 - "_admin_tag"
Cohesion: 0.25
Nodes (6): _admin_tag(), check_admin_secret(), hash_tag(), verify_login(), admin_secret(), lifespan()

### Community 139 - "db_path"
Cohesion: 0.25
Nodes (8): data_dir(), db_path(), test_migration_allows_coordinator_role(), test_migration_adds_iteration3b_columns(), test_migration_from_iteration_2(), test_migration_adds_columns_to_old_tables(), test_migration_adds_promo_and_bonus_and_restart_keeps_them(), test_migration_from_pre_v3()

## Knowledge Gaps
- **87 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `$` connect `$` to `cert.js`, `graj.js`, `admin.js`, `reels.js`, `getConfig`, `wolontariusz.js`, `login.js`, `statystyki.js`, `gra-admin.js`, `setMessage`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `game.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12310606060606061 - nodes in this community are weakly interconnected._
- **Why does `new_session()` connect `test_iter3.py` to `test_iter4.py`, `vote`, `test_v3.py`, `test_game_settings.py`, `test_iter7.py`, `test_api.py`, `test_gra_export.py`, `now`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `cert.js` be split into smaller, more focused modules?**
  _Cohesion score 0.09274193548387097 - nodes in this community are weakly interconnected._
- **Why does `now_iso()` connect `game.py` to `infopack.py`, `gra/routes/admin.py`, `login.py`, `today`, `now_iso`, `test_v3.py`, `app/db.py`, `claim`, `record_win`, `config.py`, `test_gra_export.py`, `app/__init__.py`, `now`, `routes/legal.py`, `gra/routes/test.py`, `dayclose.py`, `accounts.py`, `akcja/routes/admin.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `test_iter4.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05110809588421529 - nodes in this community are weakly interconnected._
- **Should `graj.js` be split into smaller, more focused modules?**
  _Cohesion score 0.08408163265306122 - nodes in this community are weakly interconnected._