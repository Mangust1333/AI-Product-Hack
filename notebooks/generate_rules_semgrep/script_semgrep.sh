semgrep --config ./my_rules12 \
        --config ~/notebooks/user_input_file/semgrep-rules/html/ \
        --config ~/notebooks/user_input_file/semgrep-rules/javascript/ \
        --disable-version-check \
        --severity WARNING \
	--severity ERROR \
	--severity INFO \
        --json \
        -o semgrep-report-all.json \
        --metrics=off \
         ~/notebooks/user_input_file/PCR-1629924/slozhno-sosredotochitsya-fd-main


cat semgrep-report-all.json
