# ChatGPT work on project-f-0

Updated 9 December 2026 (IST).

## What I checked

- Compared stock options activity before and after 23 November using the AWS paper ledger and order log. The stock trader continued to run. It filled one ENRIN Fade put on 26 November and two ENRIN Arm A calls from one signal on 27 November.
- Independently checked NSE filings and calculated ENRIN's earnings growth, stock return and sector comparison. ENRIN passed the Fade and Arm A stock signals. Its sector failed Arm B. The NSE integrated filing query for 18 November to 7 December returned original results for 17 distinct companies, one on the project's F&O list. That count covers the queried NSE archive.
- Compared new entries in the 17 November to 7 December window across the saved backtests and an older Arm A/B replay. Fade and Arm A had entries in 2024 and 2025. Arm B had none in the comparable records. These are earnings strategies, so activity can be sparse between reporting periods.
- Read the [2 December workflow log](https://github.com/sherwingm/project-f-0/actions/runs/46884168732/job/143470797354). The job requested the NSE derivatives file around 18:22 IST and received HTTP 404. The publish guard stopped the incomplete scan. The file was later available and the next two scheduled runs succeeded.
- Read the AWS log for the 7 December HTTP 500 from `/api/index/status`. The published index status contained `Infinity` and `NaN` in India VIX comparison statistics. The AWS trading service was active at the time checked.

## Fixes merged and deployed

- The daily workflow now checks for the expected session's NSE derivatives file before building trade signals. It retries a 404 up to three times at five-minute intervals and keeps the existing publication guard.
- The India VIX comparison excludes invalid prices from its statistics and marks comparisons containing invalid matched rows as failed. Unavailable statistics are written as JSON `null`.
- The index API can also read existing status files that contain non-finite values by converting those values to `null`.
- Both fixes were merged into `main` at `ae04d8e40`. The AWS paper service restarted on that revision at 00:26 IST on 9 December. The index status endpoint returned HTTP 200 and valid JSON. The index page and paper endpoints checked also returned HTTP 200. Paper mode was enabled, the backed-up ledger counts matched the live counts, and the post-restart journal contained zero tracebacks at verification time.

## What remains

1. Observe the first scheduled daily scan on the new workflow. The previous successful run used the prior revision.
2. Inspect the stored India VIX prices behind the failed comparison before treating those diagnostics as healthy.

These changes were prepared in a separate checkout. The AWS service and live paper account were read during diagnosis.
