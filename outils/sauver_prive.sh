#!/bin/bash
# Enregistre les données privées (prive/) dans le dépôt lmf-prive. Échoue bruyamment : un envoi non noté repartirait en double.
[ -d prive/.git ] || { echo "Dépôt privé absent : rien à enregistrer."; exit 0; }
cd prive
git config user.name "lmf-bot"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -A
git diff --cached --quiet && exit 0
git commit -q -m "${1:-Suivi mis à jour}"
for i in 1 2 3 4 5; do
  # deux robots en même temps : on fusionne, notre version gagne sur les lignes communes, et le JSON doit rester lisible
  if git pull --rebase -q -X theirs && python3 -c "import json; json.load(open('prospection.json', encoding='utf-8'))"; then
    git push -q && exit 0
  fi
  git rebase --abort 2>/dev/null
  sleep 5
done
echo "Impossible d'enregistrer le suivi privé."
exit 1
