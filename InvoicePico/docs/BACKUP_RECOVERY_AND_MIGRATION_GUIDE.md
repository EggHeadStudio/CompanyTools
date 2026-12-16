# Backup, recovery and moving InvoicePico data

## Create and keep a backup

1. Finish your edits and save any open customer, settings or template form. Let the local save indicator finish. Resolve any failed save or conflicting tab first.
2. Open **Settings → Data & Storage → Export an encrypted backup**, or open **Backups** from navigation.
3. Enter and confirm a long, unique passphrase. Use **Download .ipbackup** or the browser's supported file picker.
4. Retain the encrypted file in a location you control. A separate device or storage service you choose can protect against losing the original device.
5. Protect the passphrase separately from the file. InvoicePico cannot recover a lost passphrase.

“Encrypted file prepared” or a requested download does not prove that the file was kept permanently. The browser's local preparation timestamp is not external backup proof. Check the actual downloaded file and perform the verification/recovery steps below.

## Verify a selected file without importing

1. Open **Backups**, choose the `.ipbackup` file and enter its original passphrase.
2. Select **Verify backup file**. The file is authenticated, decrypted and checked locally.
3. Review its version, counts, compatibility warnings and diagnostics. Verification alone does not create a workspace, change the active workspace, edit financial events or write workspace settings.
4. Stop here or cancel if you only wanted a file check.

A wrong passphrase and damaged authenticated ciphertext can produce the same error. Check both the password and the file; do not assume the message proves which one is wrong. Unsupported versions, excessive size and invalid record relationships have separate explanations. Keep the original file unchanged when investigating a problem.

Successful file verification means the implemented checks passed. It does not prove that the file includes every record that ever existed, that someone paid an invoice, that records are legally/accountingly correct, or that the file will remain available indefinitely.

## Restore after review

1. Verify the file as above. Read the **Restore preview** and **Destination: New workspace** notice.
2. Review and acknowledge any legacy or session-recovery warnings.
3. Select **Confirm restore**. Import validates again and adds one isolated workspace atomically. Replacement and partial financial merging are not offered.
4. The new workspace opens after commit and reread. Use **Documents** to inspect invoices and histories, and **Verify restored records** to run the supported checks again.
5. Check expected invoice numbers, dates, totals, currencies, payment/credit histories, reminders, recurring templates, document languages, logos and signatures. Generate representative PDFs, then reload and check again. Test an offline restart on the device where you intend to use the restored workspace.

Existing workspaces and the original file are retained. Repeating the same in-progress restore operation does not create a second workspace. Selecting an already restored file is blocked until you deliberately confirm another copy. This does not merge financial records between copies. If a browser interruption made completion unclear, reopen the workspace list and inspect what was actually committed before requesting another copy.

**Cancel** can stop preparation/verification and abort a restore before its transaction commits. A completed transaction cannot be undone by closing a progress view. Do not treat closing the browser as a reliable cancellation or save mechanism.

## Move to another computer or phone

1. On the old device, finish saving and export an encrypted file.
2. Verify the actual file you will transfer.
3. Copy that encrypted file using a method you control, such as a removable drive or a storage provider you choose. This is a manual transfer, not automatic synchronization.
4. Open InvoicePico on the new device. Choose the file, verify, review and restore it as a new workspace.
5. Check the restored records, generate PDFs and reload/offline-test before relying on that copy.
6. Keep the old device's workspace and the backup until you have checked the new copy. Keep an additional independent backup if the records matter to your business.

## Move from GitHub Pages to a future custom domain

The development address is `https://eggheadstudio.github.io/CompanyTools/InvoicePico/`. The future production hostname is not finalized. Do not assume that a custom Cloudflare domain or authentication system already exists.

Browser databases belong to the current website origin and browser profile. A different hostname, scheme or port has different storage. Redirects and publishing the repository do not move your local records.

Use the same explicit workflow: save/export/verify at the old address, retain the file and passphrase, then open the intended new InvoicePico address and verify/review/restore there. The new address cannot directly read the old address's IndexedDB. InvoicePico does not use a hidden iframe, transfer server or cross-origin document channel to bypass that boundary. Leave the old data intact until the new workspace is checked.

## Failed saves and session recovery

Keep the current page open after a failed save. Review C.1's local-storage guidance and retry. Normal backup preparation refuses unresolved saves or unsaved forms rather than silently exporting an older database record.

The failure notice can offer **Export session recovery file**. This separately labelled encrypted file may contain uncommitted workspace edits already in memory. Arbitrary unsubmitted form fields are excluded; if a dirty form is open, the app explicitly warns before proceeding. The form remains open. This is not a verified committed-database backup. A recovery file must pass validation and be reviewed before restoration; invalid financial relationships are not silently repaired.

## File check versus recovery test

| Level | What it establishes |
|---|---|
| File verification | This selected file authenticates/decrypts and passes supported format, structure and relationship checks, without import |
| Restored-record check | A new workspace committed, was reread and passed the supported record checks |
| Practical recovery test | You additionally inspect records, create representative PDFs, reload and test offline on the target device |

The app does not label a file-only check as a complete recovery test. None of these levels guarantees survival after device destruction, site-data deletion, browser-profile loss, malware or loss of the external backup itself.
