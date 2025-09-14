semgrep --config ./my_rules2 \
        --disable-version-check \
        --severity WARNING \
	--severity ERROR \
	--severity INFO \
        --json \
        -o semgrep-report-all.json \
        --metrics=off \
         ~/notebooks/user_input_file/PCR-1629924/slozhno-sosredotochitsya-fd-main/styles/style.css


cat semgrep-report-all.json
