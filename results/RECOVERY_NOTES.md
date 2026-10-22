# Recovery notes for the three-seed run

The three-seed run used a named GPU session, `fullft-lora-recovery`. Its working path on the VM stays `/content/fullft_lora` so the copied worker needed no changes. It is a different session from the two-seed run's `fullft-lora`; the older orchestration scripts target that earlier session and were not run here.

How the run was driven:

1. `python scripts/manage_three_seed.py collect` downloads the VM-side snapshot (job state in `results/job102d.json`, log in `results/colab102d_run102d.log`). If the detached worker is still alive, do not launch another.
2. `python -u scripts/monitor_three_seed.py` keeps collecting. The detached worker and the VM-side snapshot/watchdog continue through local restarts. The collector stops the session once all seven DONE files are local, and `results/compute102d.json` records the stop time and allocation estimate.
3. After completion: `scripts/validate.py`, `scripts/analyze.py`, `scripts/truncation_sensitivity.py`, `scripts/publish_three_seed.py`, `scripts/blog_three_seed.py`, `scripts/release_check_three_seed.py`.
4. If the VM vanishes: keep partial predictions and the allocation cost, read only that session's history, account for the lost time, and respect the 6-CU cumulative cap before allocating a replacement. Do not mix regenerated seed-33 predictions with different reconstructed weights without a replay audit; regenerating both seed-33 evaluations is safer when there is no exact checkpoint.

The README registration commit was c1f1e7b; the two-seed run's registration audit is saved in `results/registration_audit.json`. Source scientific scripts and inherited data are hashed in `results/provenance`. Both seed-33 arms are new in this run; the earlier full seed 33 is archived only in provenance.

Recovery: the first VM terminated at 19:53:29 UTC. A replacement of the same named session ran only the reconstructed LoRA seed 33. `results/allocation_first102d.json` records 1.576701 prior CU. The active `allocation_102d.json` uses an effective cumulative start so the watchdog and collector enforce the total cap, excluding unallocated downtime. The archived partial LoRA run is in `results/recovery_archive`; all active LoRA seed-33 predictions come from the reconstructed weights. After completion, run `scripts/audit_recovery_three_seed.py`, then validate / analyze / truncation_sensitivity / publish_three_seed / blog_three_seed / plot_sensitivity_three_seed / release_check_three_seed. The archived and replacement logs are combined in `figures/colab_run.txt`.

A detached backup process (`scripts/backup_lora_remote.py`) copies the exact completed LoRA checkpoint to `/content/fullft_lora/lora_s33_final.pt` before worker cleanup; it was downloaded to the git-ignored `results/checkpoint_backups/lora_s33_final.pt` during evaluation. If needed, restore it to `/content/fullft_lora/checkpoints/lora_s33/state.pt` and keep predictions from that exact checkpoint. The scientific worker is unchanged.
