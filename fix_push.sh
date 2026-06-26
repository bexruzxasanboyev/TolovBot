#!/bin/bash
set -e
cd /root/TolovBot
NEW_REMOTE="git@github.com:bexruzxasanboyev/TolovBot.git"

echo "== gitignore: zip/junk fayllarni qo'shish =="
for p in "tolovbot.zip" "*.zip" "index.js.save" "*.bak_*" "__pycache__/" "*.pyc"; do
  grep -qxF "$p" .gitignore 2>/dev/null || echo "$p" >> .gitignore
done

echo "== Orphan toza branch =="
git checkout --orphan tmpclean2
# kalitni snapshotdan tozalash
sed -i -E 's#AsyncOpenAI\(api_key=.*#AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))#' ai_func.py
# zip va junkni indexdan olib tashlash (agar bo'lsa)
git rm -r --cached --ignore-unmatch -q tolovbot.zip index.js.save 2>/dev/null || true
git ls-files -z | grep -zE '\.bak_' | xargs -0 -r git rm --cached -q 2>/dev/null || true

echo "== Tekshiruv: maxfiyat / zip qolmaganini =="
if git grep -nE 'sk-proj-[A-Za-z0-9]' -- . 2>/dev/null | grep -q sk-proj; then
  echo "!! kalit qoldi"; git checkout -f master; git branch -D tmpclean2; exit 1
fi
git add -A
if git ls-files | grep -qE '\.zip$|\.bak_|index\.js\.save'; then
  echo "!! junk fayl qoldi:"; git ls-files | grep -E '\.zip$|\.bak_|index\.js\.save'
  git checkout -f master; git branch -D tmpclean2; exit 1
fi
echo "   -> toza. Yuboriladigan fayllar soni: $(git ls-files | wc -l)"

git -c user.name="bexruzxasanboyev" -c user.email="bexruzxasanboyev@users.noreply.github.com" \
    commit -m "Clean snapshot: tariff flow + Click/Payme payments (no secrets, no zip)" \
    -m "Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>" >/dev/null
echo "== FORCE PUSH (eski iflos commitni almashtirish) =="
git push --force "$NEW_REMOTE" tmpclean2:main 2>&1

git checkout -f master
git branch -D tmpclean2
echo "== DONE =="
echo "Repodagi fayllar (tasdiq):"
git ls-files --with-tree=HEAD 2>/dev/null | head -1 >/dev/null || true
