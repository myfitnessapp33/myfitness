set -e
cd /home/claude/emu; git checkout -q -B emu-test android-build; git rm -q .github/workflows/android.yml; mkdir -p .github/workflows emu
cp /tmp/keep2/emu/js.mjs emu/; sed -n '1,/^pill()/p' /tmp/keep2/emu/run.sh > emu/run.sh; cat $1 >> emu/run.sh; cp /tmp/keep2/emu.yml .github/workflows/
if [ -n "$2" ]; then mkdir -p emu/img; cp $2/* emu/img/; sed -i 's#npm run sync \&\& chmod#npm run sync \&\& cp -r ../emu/img android/app/src/main/assets/public/img \&\& chmod#' .github/workflows/emu.yml; grep -c "public/img" .github/workflows/emu.yml; fi
git add -A; git commit -qm "Temporary: emulator test" --author "Claude <noreply@anthropic.com>"; git push -f origin HEAD:emu-test 2>&1 | grep -v proxy | tail -1
