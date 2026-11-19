# Public submission and output capture

The procedures below are for the reviewer. On 2026-11-19, the dossier audit used read-only GETs of each public landing page, application assets and `/api/versions`. It checked the deployed selector catalog and labels for consent, upload, summary and download. The [hosted results](HOSTED_RESULTS.md) record execution and output availability for the subsequent paired campaign.

| Target | Browser entry | Existing CLI instance | Live frontend build |
|---|---|---|---|
| PDBj production | [PDBj](https://bmrb-extract.pdbj.org/) | `pdbj_hosted` | `main-GXKRNXYL.js` |
| BMRB production | [BMRB](https://extract.bmrb.io/) | `bmrb_production` | `main-U7BTVBU7.js` |

Both served the same selector bundle `chunk-5P6FHKY4.js` with SHA-256 `d28ffbf8d0fb5cd3b51a1551f1f5340a0c94cfabf281b4f469c350d423380d84`. The reported software versions matched, MAXIT 11.400 and utils_nmr 5.4.7, with PDBx dictionary 5.419, coordinate/NMR CCD 2026-11-14, and shift statistics 2026-11-18. Verify versions at the time of each run. [PDBj version response](https://bmrb-extract.pdbj.org/api/versions) · [BMRB version response](https://extract.bmrb.io/api/versions)

## PDBj production

Open the [PDBj landing page](https://bmrb-extract.pdbj.org/) in a fresh session. Read and accept the terms when ready, then select **Proceed to file upload**. Follow the upload and capture steps below. Place results in the case's `outputs/pdbj/<attempt>/`.

## BMRB production

Open the [BMRB production landing page](https://extract.bmrb.io/) in a fresh session. Read and accept the terms when ready, then select **Proceed to file upload**. Follow the same upload and capture steps. Place results in the case's `outputs/bmrb/<attempt>/`. The legacy `bmrb_hosted` instance points to the development host.

## Upload and download

1. On **Upload files**, choose **OneDep** new deposition. Conventional separated and combined single are two input arrangements within that option. Keep the OneDep replacement and BMRB-only options out of these comparisons.
2. Use the staged files, with archive import disabled. If asked about previously deposited NMR data, use **No** to bypass import or **My own file(s)** if the archive-versus-file prompt appears. This keeps the supplied shift file as the sole shift source.
3. Click **Choose files** and choose the exact files in the displayed case table. Confirm the file-type dropdown against the exact labels in `submission.md`. Check the selection next to each file, including any auxiliary topology. The plan lists coordinates first, followed by the shift or unified file, auxiliary files, restraints and peak lists as applicable. Select all in one session. A combined case has only coordinates and the unified file.
4. Click **Process selected files**. Record the mapping, conversion ID, processing messages and visible failures. Use **Proceed to upload summary** to inspect the results. If successful, inspect all validation findings and reports. Acknowledge findings only after review and in accordance with the site's terms. Save any available raw report or artifact and record blocked or unavailable retrieval explicitly.
5. Use **Proceed to download** and the **Download** page's ZIP button once available. Retain the original ZIP and its filename. Capture the original individual files and reports under the same attempt. Hash artifacts and record their sizes and media types. Keep private session links and tokens out of shared files. Download may lock the session against further upload. [Historical approval and download implementation](../docs/HTTP_PROTOCOL_PARITY.md#approval-and-official-download-contract-2026-11-05)

## Existing CLI

The repository's `bmrb-evaluate` supports explicit typed files, OneDep mode, separate case output roots and the two public instance flags. Generate and inspect the exact command for a ready case. This generator only prints commands. With no instance it prints an offline CLI dry-run. For 2L9R, use the following from the repository root.

```sh
uv run --offline python scientific-review/tools/commands.py cns-2l9r
uv run --offline python scientific-review/tools/commands.py cns-2l9r --instance pdbj_hosted --out /absolute/private/pdbj-cns-attempt
uv run --offline python scientific-review/tools/commands.py cns-2l9r --instance bmrb_production --out /absolute/private/bmrb-cns-attempt
```

Change the case ID to `star-6r28` or `nef-1pqx` to generate the corresponding manifest-bound file mapping. Run a hosted command only when authorized for that target and case. The CLI records private attempt evidence and can encounter an approval-required result. Use the browser's summary and download workflow to review and collect when required. [Existing CLI and protocol evidence](../docs/HTTP_PROTOCOL_PARITY.md)
