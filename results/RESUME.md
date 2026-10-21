# Recovery for 102d only

Named session: b10-102d. Its internal working path deliberately remains /content/exp102c so the copied worker is byte-identical. This is NOT the old b9-102c session. Never access b9-102c.

1. source /workspace/tools/setup.sh
2. colab sessions; colab usage
3. From /workspace/work/tig/102d-fullft-vs-lora-3seeds: /workspace/tools/mlenv/bin/python scripts/manage_102d.py collect
4. Read results/job102d.json and results/colab102d_run102d.log. If detached worker is alive, do not launch another. Resume local collection with /workspace/tools/mlenv/bin/python -u scripts/monitor_102d.py in a live execution cell.
5. The detached worker and independent VM-side snapshot/watchdog continue through sandbox restarts. Collector safely stops b10-102d once all seven DONE files are local. results/compute102d.json records stop and allocation estimate.
6. After completion: python scripts/validate.py; python scripts/analyze.py; python scripts/truncation_sensitivity.py; python scripts/publish_102d.py; python scripts/blog_102d.py; python scripts/release_check_102d.py. Inspect PNGs, refresh timing if necessary, git add -A and commit locally. Never push.
7. If VM vanished, preserve partial predictions and allocation cost; read only named-session history, account for lost time, and obey the 6-CU cumulative cap and daily floor before replacement. Do not combine regenerated seed-33 predictions with different reconstructed weights without a replay audit; regenerating both seed-33 evals is safer if there is no exact checkpoint.

The README registration commit is c1f1e7b; original #102c registration audit is saved in results/registration_audit.json. Source scientific scripts and inherited data are hashed in results/provenance. Both seed-33 arms are new here; earlier full seed 33 is archived only in provenance.

Recovery update: the first b10-102d VM terminated at 19:53:29 UTC. A replacement of that same named session is running only reconstructed LoRA seed 33. results/allocation_first102d.json records 1.576701 prior CU. The active allocation_102d.json uses an effective cumulative start so existing watchdog/collector enforce the total cap, excluding unallocated downtime. scripts/monitor_102d.py is collecting. Archived partial LoRA is in results/recovery_archive; active predictions must all come from reconstructed weights. After completion run scripts/audit_recovery_102d.py, then validate/analyze/truncation_sensitivity/publish_102d/blog_102d/plot_sensitivity_102d/release_check_102d. Combine archived + replacement logs in figures/colab_run.txt, inspect PNGs, update timing and commit. Never run old session orchestration.

A detached replacement-VM backup process scripts/backup_lora102d_remote.py copies the exact completed LoRA checkpoint to /content/exp102c/lora_s33_final.pt before worker cleanup. Download to ignored results/checkpoint_backups/lora_s33_final.pt during evaluation. If needed, restore to /content/exp102c/checkpoints/lora_s33/state.pt and retain predictions from that exact checkpoint. The scientific worker remains unchanged.
