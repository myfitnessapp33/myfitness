# My Fitness: test kit and build tools
Everything a new chat needs, in one place. This branch is never published; the web app is `main`, the Android app is `android`.

    git clone -b test-kit https://github.com/myfitnessapp33/myfitness kit
    git clone https://github.com/myfitnessapp33/myfitness web          # the web app
    cp web/bg.webp kit/app/ && cp -r web/art kit/app/
    cd kit/tools && python3 check_all.py ../app/index.html --pwa ../../web      # 22 runs, about 12 minutes; result also in /tmp/check_all.txt

- `app/index.html`: the test area's page as of the last launch (the live page is the same with the title "My Fitness"). Check the artifact's version id first: he may have edited it.
- `tools/`: all tests (`nav_test.py` bar and menu, `update_test.py OLD NEW`: two web app folders without .git) and `make_index.py` (artifact page -> web app page).
- `mock/`: stand-ins for the database and Firebase.
- Android: check out `android`, then `python3 android-app/tools/www_test.py <this folder>`.
- `phones/`: virtual Android phones on GitHub (`emu.yml`, `run.sh`, `js.mjs`, `push.sh`; `nav_run.sh`, `ocr_run.sh` and `raw_run.sh` are test scripts for it) and Safari's engine (`safari.yml`). The paths in `push.sh` are from the old workspace.
- `label/`: `build_reader.py` + `worker.src.js` make `ocr/reader/` of the web app; `gen*.py` draw label photos, `offscore.js`, `rows.js` and `score.py` judge them (paths from the old workspace).
- `patches/`: how the last changes were made.
Launch = update this branch too.
- `foods/`: how the standard foods were chosen: `load.py` reads DTU's FCDB_6.1_Dataset.xlsx (he has it; not in the repo) into all.json, `picks.txt` = the foods (DTU id | Danish | English | search words | cooked/raw weight), `pick.py` makes `foods.json`. Launched 29 Dec: from now on change `STDF` / `STDG` in the page (or run pick.py and replace the two lines).
- `patches/patch_foods.py` and `patches/patch_card.py` (warm-up sets, notes) are used up: `app/index.html` has both.
- Android web test: build www with `GITHUB_RUN_NUMBER=77`, or its two version checks fail.
