set -e
python3 build_v2.py template.md najfm_v2.md
pandoc najfm_v2.md -o tmp.docx --reference-doc=ref2.docx
python3 post.py tmp.docx tmp2.docx
python3 set_alt.py tmp2.docx Stein-2026-salmon-survival-NAJFM-preprint-v2.0-draft.docx
cp Stein-2026-salmon-survival-NAJFM-preprint-v2.0-draft.docx /mnt/user-data/outputs/
grep -c "Alt text" najfm_v2.md || true
