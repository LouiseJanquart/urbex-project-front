# Décor et icône en papier découpé

`gen.py` dessine les plans (fond lumineux, ruines, explorateur, lampe, feuillages) et produit :

- `icon.svg` : la nouvelle icône d'app, 1024 × 1024, pleine page (le système arrondit les coins), un aplat de couleur par plan ;
- `src/components/papercut/scene.js` : les mêmes plans pour le décor des écrans de connexion et d'inscription.

```
python3 design/papercut/gen.py design/papercut/icon.svg src/components/papercut/scene.js
```

Les PNG de `public/icons/` ne sont pas encore remplacés : l'icône attend validation.
