---
type: decision
tags: [tests, ci, flaky-tests, desktop]
tldr: "A purge of the test suite removed 34 of 839 Python tests and 5 of 116 desktop tests, about 4%, not the half that was expected: most tests earn their place. The slowness was waiting, not the number of tests. An independent review found at least six checks cut by mistake; they are back."
---

# Test purge

The suite felt slow, flaky and full of junk. Each claim was measured first.

## What was found

- **Slow: yes, but from waiting.** Three installer tests slept 25 s and one Mac test waited 35 s
  on a reverse-DNS lookup. Both are fixed in #34 and #32 ([[2026-12-25-faster-ci]]), not here.
  The deleted Python tests took under 2 s together.
- **Flaky: not the Python suite.** Ten full runs on a busy machine: 10 of 10 passed. CI from
  20 October to 5 December: 93 runs, no random failure. Four failed: one caught a real bug, three
  were mistakes in new tests. One more was cancelled after 15 minutes waiting for a Mac runner.
- **Flaky: the desktop tests, yes.** `old-launcher.test.js` failed 10 of 240 runs under load
  because it looked for its stand-in tray too early. It now waits until the stand-in's script
  runs: 0 of 480. CI does not run the desktop tests, so nobody had seen it.
- **Junk: some.** Nearly all of it duplicates: tests where another test fails for the same
  mistake. A few restated a constant, could not fail, or checked that something retired was gone.

## How each cut was checked

1. Failures in CI logs and in saved agent sessions were searched back to 21 October. (The 30 days
   before the purge held two commits and no failures to learn from.) Tests that had caught a
   mistake, or had failed when the code was broken on purpose, were not put up for deletion.
2. Small agents judged the rest. A second agent argued against each proposed cut.
3. The product code was broken 1,370 ways on lines the cut Python tests touched. The old tests
   noticed 582 of those breaks, and so does the remaining suite.
4. Independent reviewers then wrote about 50 breaks of their own and found what step 3 cannot see:
   constants, the text of `install.sh`, and a break that affects only one input. At least six
   checks had been the only ones of their kind and came back, among them: the app never posts to another program's
   server while starting, the installer's Homebrew warning, Tailscale signed out, and the
   low-memory rule for every language. Other dropped cases that had saved no time came back too,
   unless another test covers them.

## Rules worth keeping

- A deleted test needs a break written for what that test was for. A general break generator
  misses rules about one input, and a break that is too broad hides the gap.
- Do not drop a parameter case to save time unless it takes time.
- A web route test that only checks for status 200, or for HTML, cannot fail: unknown paths return
  `index.html` with 200.
- Do not wait a fixed time for another process. Have it say it is ready.
- `desktop/` tests need ports 8470 and 8471 free, so two runs on one machine collide.

## Good tests

Caught a real mistake in the product:

- `test_tray.py::test_alias_tray_is_recognised_and_keeps_its_login_item_job`: Linux cut the
  tray's command line at 80 columns, so it was not recognised (CI, 22 October).
- `test_local_cli.py::test_setup_already_set_up_is_noop`: a refactor rewrote the config when
  nothing had changed (19 November).
- `test_web_local.py::test_status_carries_setup_progress_when_reported` and
  `test_status_merges_queue_download_progress`: the status page crashed on a missing field
  (19 November).
- `test_providers.py::TestElevenLabs::test_spacing_tokens_do_not_pad_or_shorten_segments`:
  reproduced the tripled spaces users saw (13 November).

Seen failing without the code they protect (written before the fix, or the code broken on
purpose), 180 tests. A record as of 26 December 2026; names will drift:

- `test_app_mode.py` (3): `test_onboarding_in_the_app_leaves_the_skill_uninstalled`, `test_agent_onboarding_in_the_app_leaves_the_skill_uninstalled`, `test_interactive_onboarding_in_the_app_leaves_the_skill_uninstalled`
- `test_autostart_route.py` (1): `test_autostart_enable_uses_dashboard_port`
- `test_config_concurrency.py` (4): `test_tailnet_failure_with_no_config_leaves_no_config`, `test_choose_answers_after_the_worker_already_finished`, `test_choose_answers_when_a_second_choose_finished_first`, `test_a_choose_made_during_setup_wins_over_the_setup`
- `test_desktop.py` (24): `test_install_macos_lets_launchd_start_the_tray`, `test_install_macos_reloads_existing_login_item_without_manifest`, `test_install_stops_running_tray_without_manifest`, `test_open_refuses_foreign_listener`, `test_open_signals_live_tray_to_restart_server`, `test_open_other_port_refuses_even_with_no_tray`, `test_open_other_port_refuses_even_when_that_port_is_healthy`, `test_open_without_port_uses_the_login_item_port`, `test_open_uses_launchctl_kickstart_on_macos_with_login_item`, `test_open_waits_for_winning_tray_when_duplicate_exits_zero`, `test_open_prints_url_when_no_browser`, `test_health_is_anyscribe`, `test_spawn_detached_sets_full_path`, `test_status_without_tray_is_healthy_and_says_why`, `test_cli_install_says_when_the_tray_is_not_running`, `test_status_installed_but_not_running_is_not_healthy`, `test_uninstall_leaves_tray_lock_in_place`, `test_status_without_manifest_reports_the_login_item_port`, `test_uninstall_without_install_leaves_hand_started_server`, `test_cli_install_json_stays_clean_without_browser`, `test_status_partly_installed_without_manifest`, `test_uninstall_does_not_claim_stop_for_foreign_listener`, `test_cli_os_errors_fail_cleanly`, `test_cli_open_foreign_port_exit_1`
- `test_engine_process.py` (5): `test_another_website_cannot_stop_it_or_read_jobs`, `test_closing_stdin_stops_the_engine`, `test_slow_tailnet_cleanup_cannot_delay_the_hard_exit`, `test_a_failing_print_cannot_skip_the_hard_exit`, `test_the_engine_never_outlives_its_watch_by_any_route`
- `test_errors.py` (6): `test_429_returns_rate_limit`, `test_openai_insufficient_quota_is_not_retried_and_says_no_credit`, `test_plain_429_is_still_rate_limited_and_retried`, `test_openrouter_402_says_no_credit_without_the_openai_billing_link`, `test_groq_insufficient_quota_uses_its_display_name`, `test_only_openai_and_openrouter_are_called_prepaid`
- `test_fileutil.py` (3): `test_the_temp_file_is_never_wider_than_a_private_target`, `test_an_existing_group_writable_file_keeps_its_bits`, `test_a_new_file_is_private_by_default`
- `test_install_sh.py` (9): `test_node_banner_cases`, `test_home_deno_banner_cases`, `test_dry_run_installs_desktop_by_default`, `test_no_desktop_flag_skips_it`, `test_git_method_skips_desktop_and_says_why`, `test_headless_linux_skips_desktop_and_says_why`, `test_ps1_has_nodesktop_switch_and_desktop_step`, `test_failed_desktop_install_does_not_claim_desktop_mode`, `test_pipx_hint_shows_after_default_desktop_run`
- `test_js_runtime.py` (5): `test_falls_back_to_node_with_explicit_flag`, `test_skips_old_deno_and_old_node_and_impostors`, `test_youtube_command_carries_runtime_flag`, `test_node_impostors_and_warning_lines_are_not_versions`, `test_video_download_flags_youtube_only`
- `test_launcher.py` (4): `test_renders_quote_paths_with_space_and_apostrophe`, `test_desktop_quote_escapes_reserved_and_percent`, `test_install_launcher_macos_writes_app_tree`, `test_install_launcher_windows_calls_create_shortcut`
- `test_local_choose.py` (7): `test_choosing_a_not_ready_model_keeps_the_default_until_it_can_run`, `test_weights_done_but_helper_failed_keeps_the_old_default`, `test_a_pull_that_returns_without_making_it_runnable_does_not_switch`, `test_a_later_choice_replaces_the_earlier_one`, `test_setup_queues_the_extras_itself`, `test_set_value_refuses_a_model_that_cannot_run_and_names_the_command`, `test_headless_local_onboarding_switches_only_after_setup`
- `test_local_cli.py` (1): `test_model_info_repo_matches_model_repos`
- `test_local_guard.py` (19): `test_auto_english_runs_parakeet_with_real_segment_times`, `test_auto_hindi_runs_turbo_not_parakeet`, `test_no_whisper_cached_fails_with_the_download_command`, `test_whisper_auto_detected_english_gets_the_prompt`, `test_whisper_auto_detected_hindi_is_not_forced`, `test_english_start_then_hindi_routes_to_whisper`, `test_only_the_end_window_outside_still_routes_to_whisper`, `test_unsure_uses_a_ready_whisper_without_forcing_a_language`, `test_unsure_without_whisper_runs_parakeet_and_says_so`, `test_no_speech_counts_as_unsure`, `test_speech_windows_skip_leading_silence_and_spread_out`, `test_switch_note_reaches_result_and_markdown`, `test_parakeet_run_records_model_and_timestamps`, `test_guard_error_writes_nothing`, `test_cached_rerun_keeps_the_switch_note`, `test_a_weak_uncovered_guess_takes_the_unsure_path_not_a_forced_language`, `test_a_weak_uncovered_guess_without_whisper_runs_parakeet_unsure`, `test_a_weak_uncovered_window_beside_sure_english_is_still_doubt`, `test_doubt_without_whisper_takes_the_language_from_covered_windows_only`
- `test_local_hint.py` (5): `test_following_the_hint_makes_the_next_run_local`, `test_the_preflight_key_error_offers_local_when_no_key_is_set`, `test_cli_transcribe_says_the_hint_once`, `test_local_setup_ends_with_how_to_use_it_when_not_local`, `test_cli_batch_says_the_hint_once`
- `test_local_install.py` (3): `test_downgrading_a_loaded_pyav_says_restart`, `test_adding_a_package_not_yet_loaded_needs_no_restart`, `test_fresh_install_in_a_clean_process_needs_no_restart`
- `test_local_ready.py` (8): `test_missing_weights_is_partial_not_ready`, `test_incomplete_blob_is_partial_even_with_every_file_linked`, `test_a_stale_incomplete_left_by_a_killed_download_is_ignored`, `test_fallback_skips_a_half_downloaded_turbo_for_a_complete_small`, `test_helpers_ready_needs_both_tiny_and_the_vad`, `test_pull_of_a_ready_model_still_calls_the_downloader`, `test_runnable_parakeet_needs_tiny_and_the_vad_on_disk`, `test_making_parakeet_the_default_is_refused_until_it_can_run`
- `test_local_recommend.py` (3): `test_low_disk_steps_down_and_reasons_describe_the_final_pick`, `test_low_disk_mix_keeps_a_multilingual_model_instead_of_parakeet_alone`, `test_nothing_fits_says_not_enough_space_and_how_much`
- `test_local_tip.py` (1): `test_no_tip_while_the_chosen_model_downloads_or_after_its_switch_failed`
- `test_onboard_agent_cli.py` (1): `test_openai_key_prompt_says_openai_is_prepaid`
- `test_orchestrator.py` (4): `test_a_running_job_behind_50_finished_ones_is_still_listed`, `test_every_active_job_is_listed_even_past_50`, `test_finished_jobs_expire_after_an_hour_except_in_the_app`, `test_the_memory_cap_evicts_the_oldest_finished_jobs_never_an_active_one`
- `test_provider_key_check.py` (6): `test_groq_fake_key_is_refused_by_a_real_call`, `test_groq_good_key_is_accepted`, `test_openrouter_fake_key_is_refused_by_the_key_endpoint`, `test_sarvam_is_not_checked_and_says_so`, `test_unreachable_provider_lets_them_continue`, `test_key_with_a_character_no_header_can_carry_is_refused`
- `test_tailnet.py` (16): `test_the_left_in_place_note_shows_even_when_tailscale_was_down_at_switch_off`, `test_a_failed_repeat_on_does_not_orphan_our_rule`, `test_a_failed_save_applies_nothing`, `test_a_share_removed_outside_anyscribe_reads_as_failed`, `test_a_live_share_whose_tailscale_is_down_reads_as_failed`, `test_a_refresh_result_read_before_a_change_is_dropped`, `test_get_with_sharing_off_never_calls_tailscale`, `test_another_websites_origin_gets_403_and_the_server_keeps_running`, `test_an_origin_port_must_be_a_real_port`, `test_another_websites_origin_cannot_open_the_progress_websocket`, `test_two_origin_headers_are_refused_in_either_order`, `test_the_tailnet_origin_is_answered_only_while_the_share_is_held`, `test_the_gate_answers_a_non_local_name_only_while_a_share_is_held`, `test_one_bad_tailscale_read_never_costs_the_remote_device_its_share`, `test_access_is_revoked_first_even_when_cleanup_fails`, `test_switch_off_with_a_broken_config_still_revokes`
- `test_tray.py` (39): `test_pid_alive_never_calls_os_kill_on_windows`, `test_service_path_appends_known_dirs_once`, `test_render_plist_carries_path_log_keepalive_and_port`, `test_plist_has_throttle_interval`, `test_plist_process_type_interactive`, `test_uninstall_leaves_running_tray_alone`, `test_launchctl_failure_prints_one_plain_line`, `test_launchctl_success_prints_nothing`, `test_install_service_refused_without_tray`, `test_tray_exits_zero_when_already_running`, `test_signal_watch_is_skipped_on_windows`, `test_child_kwargs_per_platform`, `test_stop_tray_shuts_down_and_kills`, `test_stop_tray_without_tray_signals_nothing`, `test_stop_tray_removes_pidfile_when_kill_raises_oserror`, `test_stop_tray_waits_for_port_to_free`, `test_stop_tray_kills_when_pid_outlives_timeout`, `test_remove_pidfile_leaves_another_trays_file`, `test_instance_lock_excludes_second_process`, `test_health_identity_requires_app_field`, `test_health_identity_accepts_pre_0_18_shape`, `test_health_identity_explicit_foreign_app_wins`, `test_health_identity_legacy_shape_is_typed`, `test_post_shutdown_leaves_foreign_server_alone`, `test_command_line_identity`, `test_path_containing_anyscribe_is_not_a_tray_and_survives_stop_tray`, `test_transcription_is_not_a_tray`, `test_linux_reads_the_untruncated_proc_cmdline`, `test_stale_pidfile_with_reused_pid_is_not_signalled`, `test_stop_tray_stops_recorded_server`, `test_tray_does_not_attach_to_foreign_server`, `test_tray_records_server_pid`, `test_ensure_streams_replaces_none`, `test_uvicorn_config_with_no_stdout`, `test_tray_restart_lock_is_idempotent`, `test_tray_restart_leaves_a_starting_server_alone`, `test_teardown_stops_a_server_a_concurrent_restart_is_starting`, `test_restart_waiting_on_the_lock_spawns_nothing_after_quit`, `test_sigusr1_restarts_and_sigterm_still_stops`
- `test_ui_port.py` (1): `test_in_the_mac_app_a_busy_port_is_an_error_not_a_move`
- `test_vault_writer.py` (2): `test_a_short_write_never_reaches_the_final_path`, `test_a_transcript_gets_the_same_permissions_as_write_text`
