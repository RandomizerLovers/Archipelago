# Vendored `sj_rando` library

Copy of https://github.com/akerasi/SJ-rando (`sj_rando` package, branch
`modernize`), vendored so this world stays self-contained and can ship as an
`.apworld`.

Sync rule: copy every module from `sj_rando/` **except** `cli.py`,
`__main__.py` (CLI-only; the AP world drives the library directly). `infos.py`
(NES RAM map) is kept for the upcoming BizHawk client.

Do not edit these files here; fix them upstream in SJ-rando and re-sync.
