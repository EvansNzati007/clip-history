# 📋 Clip History

Historique du presse-papiers pour Ubuntu — ce qui manque nativement
(contrairement à `Win+V` sous Windows). Fonctionne sous X11 et Wayland,
auto-détecté.

**Auteur :** Evans Nzati — [GitHub](https://github.com/EvansNzati007) · [LinkedIn](https://www.linkedin.com/in/evans-nzati)

---

## 📸 Aperçu

<!-- Remplace par tes captures une fois ajoutées dans /screenshots -->

| Historique (recherche + épingle) |
|---|
| ![Clip picker](screenshots/clip-picker.png) |

---

## ✨ Fonctionnalités

- 🔄 Capture automatique de chaque copie (`Ctrl+C`) en arrière-plan, sans action manuelle
- 🔍 Fenêtre de sélection avec **recherche instantanée**, déclenchée par un raccourci clavier personnalisé
- 📌 Épingle les entrées importantes pour qu'elles ne soient jamais purgées
- 🗑️ Suppression individuelle ou vidage complet de l'historique
- 🐧 Compatible **X11 et Wayland**, détecté automatiquement
- 💾 Stockage local en SQLite, aucune donnée envoyée où que ce soit

---

## 🚀 Installation

```bash
git clone https://github.com/EvansNzati007/clip-history.git
cd clip-history
chmod +x install.sh
./install.sh
```

Le script installe `xclip`, `wl-clipboard`, `python3-gi` et
`gir1.2-gtk-3.0`, copie les scripts dans
`~/.local/share/clip-history-app/`, et configure le démon pour se
lancer automatiquement à la connexion.

Ensuite :

1. Démarre le démon pour cette session (il se relancera seul aux prochaines connexions) :
   ```bash
   nohup python3 ~/.local/share/clip-history-app/clipd.py >/dev/null 2>&1 &
   ```
2. Va dans **Paramètres > Clavier > Raccourcis personnalisés** et ajoute :
   - Commande : `python3 ~/.local/share/clip-history-app/clip_picker.py`
   - Raccourci : `Super+V` (ou celui de ton choix)

---

## 🧠 Utilisation

- Copie normalement — chaque copie est enregistrée automatiquement.
- Ton raccourci ouvre la fenêtre d'historique.
- Tape pour filtrer, `Entrée` recopie le premier résultat.
- 📌 épingle une entrée (jamais supprimée automatiquement).
- 🗑 supprime une entrée précise. *Vider l'historique* efface tout sauf les épinglées.

---

## 🗂️ Structure du projet

```
clip-history/
├── clipd.py         # démon de capture (X11 polling / Wayland watch)
├── clip_picker.py    # fenêtre de sélection GTK
├── install.sh        # installation des dépendances + autostart
├── LICENSE
└── README.md
```

---

## ⚠️ Limites connues

- Ne capture que le **texte** (pas les images ni les fichiers copiés).
- Le contenu est stocké **en clair** dans la base SQLite locale
  (`~/.local/share/clip-history/history.db`) : évite d'y laisser
  traîner des mots de passe, ou pense à vider l'historique après usage.
- Sous X11, la capture se fait par sondage toutes les 0,5s (négligeable
  en CPU, mais pas un événement instantané au sens strict).

---

## 🛣️ Pistes d'amélioration futures

- [ ] Support des images copiées
- [ ] Chiffrement local de la base (ou exclusion automatique des motifs ressemblant à des mots de passe)
- [ ] Icône dans la barre système avec accès rapide
- [ ] Paquet `.deb` ou empaquetage Flatpak pour une installation en un clic

---

## 🧹 Désinstallation

```bash
pkill -f clipd.py
rm -rf ~/.local/share/clip-history-app ~/.local/share/clip-history
rm ~/.config/autostart/clip-history-daemon.desktop
```

---

## 📄 Licence

Ce projet est sous licence [MIT](LICENSE).
